# Emergency Interlock — Writeup
**Category:** Reversing
**Flag:** `BYPASS_CTF{0n3_m0r3_h34r78347}`

Files next to this document:

| Path | What |
|---|---|
| `scripts/decode.py`, `scripts/step.py` | VCD decoder + sealed-note unsealer/summariser |
| `scripts/s1.py` ... `s20.py`, `s2.cpp`, `s5a.py` | one solver per puzzle note (+ one exploratory script) |

---

## 1. Initial Insight

`Emergency_Interlock.vcd` (472 KB, 16 821 lines, 2 401 timestamps) looks like a logic-analyzer dump of a recorder with signals `clk, valid, reset, cal, module[4], line`. It is not a puzzle about the waveform *shape*; the file documents its own rules in two `$comment` blocks in the header:

* `$comment CONTROL4 {...}` is plain JSON and states the sampling protocol:
  * 10 modules (`%` = 4-bit module id), each with its own `sampling_edge` (rising/falling), `training_bytes` `[150,59,208]` and `data_words: 9`.
  * `reset=1` opens a new word and sets the line to its start level; `valid=1 & reset=0` captures one bit on the module's sampling edge; `cal=1` marks the 3 training words, `cal=0` the 9 data words; all other edges are to be ignored.
  * Each word = 8 data bits + 1 even-parity bit, sent **differentially** (the line toggles iff the logical bit equals an unknown constant 0 or 1), each module with an unknown LSB-first/MSB-first order. "Infer order and transition convention from known training words."
  * `token`: concatenate the data bytes by module and word order, lowercase hex.
* `$comment NOTES4 <base64>` decodes to a JSON "sealed field notes" object: `salt` = `bfcc0e709d001a029210717338ca660e`, a `rule` string and 21 `pages` (each `{number, sha256, body}`), i.e. a chain of encrypted notes.

So the structure of the challenge is: **waveform -> 90-byte token -> unseals note 1 -> note 1 is a puzzle whose canonical answer string unseals note 2 -> ... -> note 21 is the literal flag.** The layers are: 10 modules x 9 words = 90 bytes of token, then 20 puzzles, then the flag page.

The verbatim sealing rule from the file:

> For record n (1-based), key=SHA256(UTF-8 previous_answer || salt bytes). HMAC-SHA256(key, uint16be(n) || uint32be(counter)) beginning counter 0, concatenate and XOR base64-decoded body; zlib inflate, check SHA256. First previous_answer is the recovered native token; later previous_answer is exact canonical answer string from preceding note, no trailing newline. Last plaintext is literal flag.

Because every page carries the SHA-256 of its plaintext, **every step is self-verifying**: a wrong answer produces garbage and either `zlib` fails ("incorrect header check") or the hash mismatches. That is what let the whole chain be solved without guessing.

## 2. Mathematical/Technical Approach

### 2.1 Decoding the waveform (token)

1. Parse the VCD value changes into per-timestamp snapshots of `(clk, valid, reset, cal, module, line)`.
2. Detect clock edges (`clk` changed vs the previous snapshot) and keep only edges equal to that module's `sampling_edge`.
3. On a kept edge: `reset=1` starts a new word `[cal, [line]]` (the start-level bit is the first element); `valid=1` appends `line`. Every word ends up with 10 line samples (start level + 9 transmitted bits) — `{10}` in the log for all modules; 3 training and 9 data words per module.
4. Differential decoding: logical bit i = `(line[i] != line[i+1]) == t` for the unknown convention `t in {0,1}`; take the first 8 as data and the 9th as parity; order is MSB-first or LSB-first (reverse). Brute-force the 4 combinations `(t, order)` per module and keep the one for which the three training words decode to exactly `[150,59,208]` with all parities even. Each module has **exactly one** consistent combination:

| module | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| (t, order) | 1,msb | 1,lsb | 0,msb | 0,lsb | 1,msb | 0,lsb | 1,lsb | 1,msb | 0,msb | 1,msb |

5. Concatenating the 9 data bytes of modules 0..9 gives the 90-byte token (hex):
`8a86e5f0e8dbc68f67321a9c75e0a7d636cbba9e551f7ba983b4bedbac2432f2e079937f7bf5bc6a5446e27e2cd2c9b243fa22a819703a5b2b3ac7739504d7552f9927711cbebc9e7acd6c032737199ee082a07f9d525275b068`
   The token (as a lowercase hex *string*, UTF-8) is `previous_answer` for note 1; the SHA-256 of the unsealed note 1 matched `076051c5...ee39`.

### 2.2 The sealing scheme (what `unseal()` does)

`key = SHA256(prev_answer_utf8 || bytes.fromhex(salt))`; keystream = `HMAC-SHA256(key, be16(n) || be32(i))` for `i = 0,1,2,...` concatenated; plaintext = `zlib.decompress(base64(body) XOR keystream)`; check `SHA256(plaintext) == pages[n-1].sha256`. Each unsealed plaintext (notes 1-20) is a JSON `{note, description, evidence:[{name, json|base64}, ...]}`; the description states the puzzle and the **exact canonical answer format** (the string that is hashed into the next key, so a single wrong character/ordering fails).

### 2.3 The 20 puzzle notes

Common theme: a "fictional" instrument/VM/code with **hidden parameters, injected faults, and a trusted checksum or SHA** to confirm. Recurring technique = robust model fitting (RANSAC-style random minimal subsets with exact arithmetic), brute force over small discrete choices, and Gaussian elimination over GF(2)/GF(p).

| # | Puzzle (from the note's text) | Approach used |
|---|---|---|
| 1 | Two sensors share an affine integer model (8 features, 9 coeffs in [-27,27]); A exact but >half its rows come from a coherent *decoy* model; B has an unknown feature permutation, gain/bias with floor-quantisation (quantum 11), plus decoy rows; 3 bad calibration pairs and 5 bad gain readings. Output coefficients, permutation, gain,bias and all rejected row IDs. | Permutation = majority vote over the 16 feature pairs (3 faulty pairs tolerated). Gain/bias: exhaustive scan `g in {2..5}`, `b in [-65,65]`, keep the pair with *exactly* 5 faulty calibration readings -> `(3,-10)`. Model: pick 9 random rows, solve the 9x9 integer system with numpy, round, accept integer solutions with `|c|<=27`, count inliers. Two candidate models appear (25 and 23 inliers); the **majority** one (25 inliers) is the decoy. The genuine one is the model whose reject count equals A's `bad_count` (48-23=25), and it is confirmed because it also rejects exactly B's `bad_count` (37) rows. |
| 2 | Grid labyrinth: keys a-c, doors A-C, 4 toggle switches, gates `!`,`%`,`?` (time mod 5), `~` costs 3, wait allowed; min time, ties lexicographic over D,L,R,U,W. | Exact search over state `(position, 10-bit mask: 3 keys, 3 doors, 4 switch bits, t mod 5)` with time buckets (Dijkstra by bucket queue), written in C++ (`s2.cpp`). After the optimum is found, a backward pass marks states lying on some optimal path, then a forward walk picks the lexicographically smallest move at each step. Answer `124|UUULLULUURRD...` (0.03 s). |
| 3 | Canonical Huffman code with 4 unknown code lengths (multiset {4,5,6,8} known); bits interleaved in 4 lanes; two burst errors (length 2/3/4) in given windows; plaintext length + CRC32 known. | Enumerate the distinct permutations of the missing lengths (build canonical code: sort by (length, char), shift/increment), enumerate all burst placements in both windows, undo flips, de-interleave, decode; accept when decode consumes all bits, has the right length and `crc32` matches. Unique solution: bursts `54:2` and `261:4`, lengths `4:4,R:6,T:8,Y:5`. |
| 4 | 20-register byte VM; 7 numeric opcodes are an unknown bijection onto {XOR, ADD, ROL, SWAP, MIX, MUL, XORMIX}; terminal state is exported through an unknown register permutation; recover the initial state. | Try all 7! opcode assignments; reject those that violate operand constraints; run each calibration trace forward and require that the multiset of bytes equals the exported one, intersecting for every export slot the set of register positions that could match across all traces. Exactly one assignment survives with every slot's candidate set of size 1 -> permutation. Then run the 2600-instruction main program **backwards** (inverse ops: ADD -> subtract, ROL -> rotate right, MUL -> multiply by modular inverse of `b|1` mod 256, MIX -> subtract) from the de-permuted terminal state. |
| 5 | Hidden Mealy machine (11 states, inputs ABCD) known only from compound traces; some second emitted bytes are wrong; recover the input string and give SHA-256 of the transition table. | First outputs are trusted, so `(state,input)->output` is read straight from the first symbol of each trace (44 pairs, no conflicts). The next state of `(s,i)` is found by voting: for each trace the second output must equal `O[s', next_input]`, so each candidate `s'` gets a vote. Result is consistent with all trace end-states (0 inconsistent), 176 trace second-outputs were wrong (hence "faults"). Decode the 220-byte recording by choosing for each byte the input whose output matches; terminal state and CRC32 both check out. |
| 6 | 9-tap FIR filter with unknown bias (coefficients in [-3,3], bias in [-50,50], newest coeff = 1), 9 corrupted calibration readings; the capture is a circularly *rotated* recording of the outputs for an ASCII message. | RANSAC: solve the 8 unknown taps + bias from 9 random calibration rows, keep integer solutions, require exactly 9 faulty rows -> `(1,3,3,-1,1,-1,3,-2,1,-36)`. For each of the 96 rotations, deconvolve sequentially with the known 8-sample history; the right rotation (25) gives all values in [0,128) and matches `crc32` of the message. |
| 7 | Reversible 1-D cellular automaton on two 47-bit rows `(A,B)->(B, A xor F(B))`, unknown radius-1 rule and unknown common rotation of exported rows. | Brute force the 256 rules x 47 rotations against the calibration experiments (forward simulation), intersecting the set of rotation candidates per rule. Unique: rule 176. Rewind the main process by running the inverse step `(a,b)->(b xor F(a), a)` 3612 times. The rotation direction is ambiguous (integer rotate-left 22 vs list rotate-left 25); both were generated and only `176,22,...` unsealed note 8. |
| 8 | Packed VM: each 3-byte instruction = the 3 logical fields (opcode,a,b) in unknown order, each XORed with a per-slot mask; 4 damaged assembler fixtures; 16-register machine with export bus. | Field order and masks: for each of the 6 field orderings and each byte slot, take the most common `logical[f] XOR packed[slot]` over the 32 fixtures; the winner `(1,0,2)` with masks `(85,176,82)` explains 28/32 fixtures (4 damaged = the stated fault count). Then reuse the note-4 machinery (opcode bijection + export permutation + backwards execution). |
| 9 | 6x6 grid with cells 0..3, trusted row/column totals, 60 signed-mask dot-product readings of which 7 are wrong; find the grid and damaged IDs. | CP-SAT (OR-tools): 36 integer vars, exact row/column sums, one Boolean per measurement (`OnlyEnforceIf`) and `sum(ok) >= 60-7`. Solved instantly; a second solve with a "different solution" clause is INFEASIBLE, proving uniqueness. Damaged: `H10,H24,H27,H30,H35,H41,H45`. |
| 10 | 13x13 binary image, 63 unknown cells, 104 XOR parity observations (106 known cells), CRC32. | Linear algebra over GF(2): bitmask Gaussian elimination on the known-cell and parity equations (bit n of each row is the RHS). Rank is full ("free 0"), so the image is unique; CRC32 matches. |
| 11 | An 8-bit permutation whose 8 output bits are Boolean functions of degree <= 2; some samples have one wrong output bit; decrypt a message with the inverse. | ANF with 1+8+28 = 37 monomials per output bit. Per bit, repeat randomised Gaussian elimination on a random ordering of the samples (3000 tries max) and keep the coefficient vector with the fewest sample errors (only 1-8 errors for 195 samples). The 256-entry table is a permutation; invert it on the ciphertext; CRC32 matches. |
| 12 | Rational function N/D over F65537 (deg N 5, deg D 4, monic), 12 corrupted outputs; give coefficients and corrupted x values. | Linearise `N(x) - y*D_low(x) = y*x^4`, unknowns = 6+4 = 10, solve mod p from 10 random points; accept when at most 12 points violate `N(x) = y*D(x)`. Found on iteration 66. |
| 13 | Letters act as `cell[i] += a*cell[j] + b` (mod 65537) with per-letter unknown `(i,j,a,b)`; 10 false probes; recover initial cells; `answer_sha256` given. | For each letter, each `(i,j)`, and each pair of probes, solve `a,b` from the two observed deltas, score by how many probes of that letter it reproduces; the best score per letter (10-12 of 12) fixes the operation. The 10 misses = the faulty probes. Invert the program letter by letter from the terminal state; SHA-256 of the answer string matches. |
| 14 | Each output bit = a distinct input bit XOR a *common* unknown linear parity of the input XOR a fixed bit; 17 false probes; target words little-endian ASCII. | For each output bit k compare with bit 0 over all probes: `Y_k xor Y_0` must equal `X_a xor X_b` for the right pair of input bits, found by the strongest majority (|count-n/2| maximal); the shared member over all k pins down `pi` and the constants `cc[k]`. Probes with inconsistent bits are dropped (17 = faults), then the common 32-bit parity mask `L` and constant `e` come from GF(2) elimination (rank 33). Invert the targets and check against the stated SHA-256 -> `V7DJ54ME...`. |
| 15 | 4-byte packed instructions (fields reordered + per-slot XOR masks), ops `a^=b^c`, `a+=b-c`, `rol a, cell[b]&7`, swap; 7 bad assembler rows; give initial registers. | Same majority-vote trick as note 8 for order/masks (all 4 slots); then 4! assignments of the 4 semantic ops to the 4 numeric opcodes, accepted when more than half of the 60 traces reproduce (all 60 do); run the 1700-instruction program backwards; SHA-256 of the hex string matches. |
| 16 | Quadratic polynomial over F257 in 7 variables (1 + 7 + 21 = 29 coefficients, 8 nonzero cross terms), 18 false observations. | RANSAC: random 29-subset, Gauss-Jordan mod 257 (numpy), accept when at most 18 of the 100 observations disagree; found at iteration 73. Output coefficients: constant, 7 linear, 21 pairwise; SHA-256 matches. |
| 17 | 6-channel encoder over GF(31): export bus permutes channels (3 bad labels), shared invertible affine map (9 bad samples), block chaining (add previous canonical output, then map). | Permutation by majority vote over the labels; affine map `y = xM + b` solved from 7 random samples (augmented 7x7 Gauss-Jordan mod 31) with at most 9 inconsistent samples (found at iteration 8); then decode each block by solving the linear system, subtracting the feedback, mapping through the alphabet; CRC32 matches. |
| 18 | Linear recurrence of order 11 mod 65537 observed in 70 traces with exactly one altered value per trace; forecast 32 further terms. | The first post-seed value of each trace depends only on exact seeds, so rows `[seed(newest first), first_value]` give linear equations for the 11 coefficients; solve from 11 random rows (RANSAC), accept when more than 16 rows are consistent (56/70 here). Confirmed by simulating every trace: exactly one mismatch per trace (70/70). Roll the recurrence 32 steps from the terminal seed. |
| 19 | Dual-tone terminal: 32 symbols <-> unordered pairs of 26 nominal frequencies; common sample-clock factor; training WAV in alphabet order; main WAV has alternating short/long symbol durations with unknown delta, start offset and a CRC (7 base-32 digits). | Clock factor from the training length (`624/640 = 0.975`, confirmed by maximising spectral concentration over a scan 0.94-1.06). Per training symbol, take the two strongest of the 26 Goertzel/DFT bins (margin >= 6x against the third) to build the 32-entry codebook (all distinct). For the main recording use a cumulative-sum demodulator so any window's tone energy is O(1); scan the duration deltas {52,65,78,91}, base durations and start offsets (step 20), keep candidates that start with sync `Z6XUGR` (303 of them), and select the one whose 7-digit tail equals `crc32(message)` in base 32. Correct: start 460, durations (624, 702), delta 78. |
| 20 | Each letter is an unknown affine bijection over F65537; operations applied in order to an unknown initial cell; give the initial cell. | Per letter, every pair of probes defines a line `(a,b)`; the pair agreeing with all 7 probes is the map. Invert the 80-letter program from the terminal value: `c = (c-b)*a^-1 mod p`; answer `34039`, SHA-256 matches. |
| 21 | the flag page | `BYPASS_CTF{0n3_m0r3_h34r78347}` |

"One more heartbeat" in leetspeak.

## 3. Implementation (actual code, in code blocks, with filenames)

All code below is the solving code (patches noted). `step.py N ANSWERFILE` unseals note N with the previous answer, verifies its SHA-256, saves `noteN.json`, prints the description, answer-format line and a summary of the evidence.

### 3.1 Decoder — `scripts/decode.py` (VCD -> token + `unseal()`)

Two patches were applied by `sed -i` during the solve: (a) the regex `r'NOTES4 (\S+)'` was changed to `r'\$comment NOTES4 (\S+)'` (it first matched prose inside CONTROL4, see section 5); (b) the `__main__` block's `pt=unseal(1,token)...` line was replaced with `pass` so `step.py` can import the module quietly. Both are already applied below. The only extra change made for this writeup: the VCD path can be overridden with the `VCD` environment variable.

```python
import re,json,base64,hashlib,hmac,struct,zlib
import os
L=open(os.environ.get('VCD','Emergency_Interlock.vcd')).read()
ctl=json.loads(re.search(r'CONTROL4 (\{.*?\}) \$end',L,re.S)[1])
notes=json.loads(base64.b64decode(re.search(r'\$comment NOTES4 (\S+)',L)[1]))
body=L.split('$enddefinitions $end')[1]
body=re.sub(r'\$comment.*?\$end','',body,flags=re.S)
S={};samples=[];prev=None
def snap():
    if S: samples.append(dict(S))
for ln in body.splitlines():
    ln=ln.strip()
    if not ln or ln[0]=='$': continue
    if ln[0]=='#': snap(); continue
    if ln[0]=='b': v,i=ln[1:].split(); S[i]=int(v,2)
    else: S[ln[1:]]=ln[0]
snap()
edges={m['module']:m for m in ctl['modules']}
words={m:[] for m in edges}
p=None
for s in samples:
    if p and p['!']!=s['!']:
        m=s['%']; e='rising' if s['!']=='1' else 'falling'
        if e==edges[m]['sampling_edge']:
            if s['#']=='1': words[m].append([s['$'],[int(s['&'])]])
            elif s['"']=='1': words[m][-1][1].append(int(s['&']))
    p=s
tok=b''
for m,ws in words.items():
    tr=[w for c,w in ws if c=='1']; da=[w for c,w in ws if c=='0']
    ok=[]
    for t in (0,1):
        for o in('msb','lsb'):
            def dec(w):
                b=[int((w[i]!=w[i+1])==bool(t)) for i in range(len(w)-1)]
                d=b[:8] if o=='msb' else b[:8][::-1]
                return int(''.join(map(str,d)),2),sum(b)%2
            r=[dec(w) for w in tr]
            if [x[0] for x in r]==edges[m]['training_bytes'] and not any(x[1] for x in r): ok.append((t,o,[dec(w) for w in da]))
    print(m,{len(w) for c,w in ws},len(tr),len(da),[(a,b,'parity bad:',sum(x[1] for x in d)) for a,b,d in ok])
    if len(ok)==1: tok+=bytes(x[0] for x in ok[0][2])
token=tok.hex(); print('token',len(tok),token)
print('salt/rule',notes['salt'],notes['rule']); print({k:(v if k not in('pages','rule') else '...') for k,v in notes.items()})
print([(q['number'],{k:v for k,v in q.items() if k!='body'},len(q['body'])) for q in notes['pages']])
def unseal(n,ans):
    pg=notes['pages'][n-1]; key=hashlib.sha256(ans.encode()+bytes.fromhex(notes['salt'])).digest()
    c=base64.b64decode(pg['body']); ks=b''; i=0
    while len(ks)<len(c): ks+=hmac.new(key,struct.pack('>HI',n,i),hashlib.sha256).digest(); i+=1
    return zlib.decompress(bytes(a^b for a,b in zip(c,ks)))
if __name__=='__main__':
    pass
```

### 3.2 Note stepper — `scripts/step.py`

(One line changed from the original: `sys.path.insert` now uses the script's directory instead of the old scratchpad path.)

```python
# usage: step.py N ANSWERFILE  -> unseal note N with previous answer, save + summarise
import sys,json,io,contextlib,hashlib
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    import decode as D
n=int(sys.argv[1]); ans=open(sys.argv[2]).read().rstrip('\n') if len(sys.argv)>2 else D.token
try: pt=D.unseal(n,ans)
except Exception as e: print('WRONG ANSWER',e); sys.exit(1)
assert hashlib.sha256(pt).hexdigest()==D.notes['pages'][n-1]['sha256']; print('SHA OK',len(pt))
open(f'note{n}.json','wb').write(pt)
try: j=json.loads(pt)
except Exception: print(pt.decode()); sys.exit()
def summ(x,d=0):
    if isinstance(x,dict):
        return {k:summ(v,d+1) for k,v in x.items()}
    if isinstance(x,list): 
        return [summ(v,d+1) for v in x[:3]]+([f'...{len(x)} items'] if len(x)>3 else []) if not all(isinstance(v,(int,float)) for v in x) or len(x)>40 else x
    if isinstance(x,str) and len(x)>600: return x[:300]+f'...[{len(x)} chars]'
    return x
print(j.pop('description',''));print({k:v for k,v in j.items() if k!='evidence'})
for e in j.get('evidence',[]): print('##',json.dumps(summ(e)))
```

### 3.3 Per-note solvers

#### Note 1 — robust integer fit with a decoy model

`scripts/s1.py`

```python
import json,numpy as np,itertools,random
from collections import Counter
E={e['name']:e['json'] for e in json.load(open('note1.json'))['evidence']}
c=E['calibration.json'];A=E['instrument-a.json'];B=E['instrument-b.json']
perm=[Counter(i for p in c['feature_pairs'] for i in range(8) if p['canonical'][i]==p['sensor_b'][k]).most_common(1)[0][0] for k in range(8)]
bad=sum([p['canonical'][i] for i in perm]!=p['sensor_b'] for p in c['feature_pairs']); print(perm,bad)
q=c['quantum'];gb=[(g,b) for g in c['gain_options'] for b in range(c['bias_bounds'][0],c['bias_bounds'][1]+1) if sum((g*r['level']+b)//q*q!=r['reading'] for r in c['gain_calibration'])==c['gain_faults']]
print(gb)
X=np.array([[1]+r['features'] for r in A['rows']]);y=np.array([r['reading'] for r in A['rows']])
found={};random.seed(1)
for _ in range(60000):
    s=random.sample(range(len(y)),9)
    try: w=np.linalg.solve(X[s].astype(float),y[s])
    except Exception: continue
    r=np.rint(w).astype(int)
    if abs(r).max()>27 or abs(w-r).max()>1e-4: continue
    n=int((X@r==y).sum())
    if n>=12: found[tuple(map(int,r))]=n
print(found)
for w,n in found.items():
    if len(y)-n!=A['bad_count']: continue
    for g,b in gb:
        rej=[]
        for r in B['rows']:
            f=[0]*8
            for k,i in enumerate(perm): f[i]=r['features'][k]
            m=w[0]+sum(a*x for a,x in zip(w[1:],f))
            if (g*m+b)//q*q!=r['reading']: rej.append(r['id'])
        print(w,g,b,len(rej),B['bad_count'])
        if len(rej)==B['bad_count']:
            ra=[r['id'] for r,ok in zip(A['rows'],X@np.array(w)==y) if not ok]
            open('a1.txt','w').write(','.join(map(str,w))+'|'+','.join(map(str,perm))+f'|{g},{b}|'+','.join(sorted(ra+rej)))
```

#### Note 2 — labyrinth search (C++)

`scripts/s2.cpp`

```cpp
#include <bits/stdc++.h>
using namespace std;
int main(){int R;cin>>R;vector<string>g(R);for(auto&s:g)cin>>s;int C=g[0].size();
 int N=R*C*1024*5;vector<int>d(N,1e9);
 auto id=[&](int p,int m,int t){return (p*1024+m)*5+t%5;};
 int S=0,X=0;for(int i=0;i<R;i++)for(int j=0;j<C;j++){if(g[i][j]=='S')S=i*C+j;if(g[i][j]=='X')X=i*C+j;}
 const char*mv="DLRUW";int dr[]={1,0,0,-1,0},dc[]={0,-1,1,0,0};
 // mask: bits0-2 keys, 3-5 doors, 6-9 switches
 auto step=[&](int s,int t,int k,int&ns,int&nt){int p=s/5/1024,m=s/5%1024;
  if(k==4){nt=t+1;ns=id(p,m,nt);return true;}
  int r=p/C+dr[k],c=p%C+dc[k];if(r<0||c<0||r>=R||c>=C)return false;char h=g[r][c];if(h=='#')return false;
  nt=t+(h=='~'?3:1);int sw=m>>6;
  if(h>='a'&&h<='c')m|=1<<(h-'a');
  if(h>='A'&&h<='C'){int b=h-'A';if(!(m>>(3+b)&1)){if(!(m>>b&1))return false;m|=1<<(3+b);}}
  if(h>='1'&&h<='4')m^=1<<(6+h-'1');
  if(h=='!'&&sw!=15)return false; if(h=='%'&&(sw&5)!=5)return false; if(h=='?'&&nt%5>1)return false;
  if(h=='X'&&m!=1023)return false;
  ns=id(r*C+c,m,nt);return true;};
 vector<vector<int>>q(2000);int s0=id(S,0,0);d[s0]=0;q[0].push_back(s0);int best=-1;
 for(int t=0;t<1990&&best<0;t++)for(size_t i=0;i<q[t].size();i++){int s=q[t][i];if(d[s]!=t)continue;if(s/5/1024==X){best=t;break;}
  for(int k=0;k<5;k++){int ns,nt;if(step(s,t,k,ns,nt)&&nt<d[ns]){d[ns]=nt;q[nt].push_back(ns);}}}
 if(best<0){puts("none");return 1;}
 vector<char>good(N,0);
 for(int t=best;t>=0;t--)for(int s:q[t]){if(d[s]!=t)continue;if(s/5/1024==X){good[s]=t==best;continue;}
  for(int k=0;k<5;k++){int ns,nt;if(step(s,t,k,ns,nt)&&nt<=best&&d[ns]==nt&&good[ns]){good[s]=1;break;}}}
 string o;int s=s0,t=0;while(s/5/1024!=X){bool f=false;for(int k=0;k<5&&!f;k++){int ns,nt;if(step(s,t,k,ns,nt)&&nt<=best&&d[ns]==nt&&good[ns]){o+=mv[k];s=ns;t=nt;f=true;}}if(!f){puts("stuck");return 1;}}
 printf("%d|%s",best,o.c_str());}
```

#### Note 3 — canonical Huffman + burst repair

`scripts/s3.py`

```python
import json,itertools,zlib
t=json.load(open('note3.json'))['evidence'][0]['json']
tx=[int(c) for c in t['transmitted_bits']];n=len(tx);L=t['lanes']
order=[i for l in range(L) for i in range(l,n,L)]  # order[k]=raw position of tx k
miss=sorted(k for k,v in t['partial_lengths'].items() if v is None)
books=[]
for p in sorted(set(itertools.permutations(t['erased_length_multiset']))):
    ln=dict(t['partial_lengths']);ln.update(zip(miss,p))
    code=0;prev=0;cb={}
    for l,c in sorted((l,c) for c,l in ln.items()):
        code<<=l-prev;prev=l;cb[(l,code)]=c;code+=1
    books.append((p,cb))
def bursts(w): return [(s,l) for l in t['burst_lengths'] for s in range(w[0],w[1]-l+1)]
sol=[]
for b1 in bursts(t['burst_windows'][0]):
  for b2 in bursts(t['burst_windows'][1]):
    x=tx[:]
    for s,l in(b1,b2):
        for i in range(s,s+l):x[i]^=1
    raw=[0]*n
    for k,i in enumerate(order):raw[i]=x[k]
    for p,cb in books:
        o=[];v=l=0
        for b in raw:
            v=v*2+b;l+=1
            c=cb.get((l,v))
            if c is not None:o.append(c);v=l=0
            elif l>9:break
        if l==0 and len(o)==t['plaintext_length'] and zlib.crc32(''.join(o).encode())==t['crc32']:
            sol.append(''.join(o)+f'|{b1[0]}:{b1[1]},{b2[0]}:{b2[1]}|'+','.join(f'{c}:{q}' for c,q in zip(miss,p)))
print(sol);open('a3.txt','w').write(sol[0])
```

#### Note 4 — reversible VM + export permutation

`scripts/s4.py`

```python
import json,itertools
E={e['name']:e['json'] for e in json.load(open('note4.json'))['evidence']}
T=[(bytes.fromhex(t['before']),t['instructions'],bytes.fromhex(t['exported_after'])) for t in E['calibration.json']['compound_traces']]
P=E['program.json'];N=E['calibration.json']['registers']
ops=sorted({i[0] for t in T for i in t[1]}|{i[0] for i in P['instructions']});print(ops)
names=['XOR','ADD','ROL','SWAP','MIX','MUL','XORMIX']
rol=lambda x,k:((x<<k)|(x>>(8-k)))&255 if k else x
def run(r,ins,m,inv=False):
    r=list(r)
    for o,a,b in (reversed(ins) if inv else ins):
        n=m[o]
        if n=='XOR':r[a]^=b
        elif n=='ADD':r[a]=(r[a]+(-b if inv else b))&255
        elif n=='ROL':r[a]=rol(r[a],(-b if inv else b)%8)
        elif n=='SWAP':r[a],r[b]=r[b],r[a]
        elif n=='MIX':r[a]=(r[a]+(-r[b] if inv else r[b]))&255
        elif n=='MUL':r[a]=r[a]*(pow(b|1,-1,256) if inv else b|1)&255
        else:r[a]^=r[b]
    return r
T.sort(key=lambda t:len(t[1]))
sols=[]
for p in itertools.permutations(names):
    m=dict(zip(ops,p))
    if any(m[o] in('SWAP','MIX','XORMIX') and (b>=N or a==b) for t in T for o,a,b in t[1]):continue
    cand=[set(range(N)) for _ in range(N)];ok=True
    for b,ins,x in T:
        s=run(b,ins,m)
        if sorted(s)!=sorted(x):ok=False;break
        for k in range(N):cand[k]={c for c in cand[k] if s[c]==x[k]}
        if not all(cand):ok=False;break
    if ok:sols.append((m,cand))
print(len(sols),[(m,[len(c) for c in cs]) for m,cs in sols])
m,c=sols[0];perm=[next(iter(x)) for x in c];assert sorted(perm)==list(range(N))
x=bytes.fromhex(P['exported_terminal']);r=[0]*N
for k,i in enumerate(perm):r[i]=x[k]
init=run(r,P['instructions'],m,True);assert run(init,P['instructions'],m)==r
open('a4.txt','w').write(bytes(init).hex()+'|'+','.join(map(str,perm))+'|'+','.join(f'{o}:{m[o]}' for o in ops))
```

#### Note 5 — Mealy machine reconstruction (s5a.py exploration first, then s5.py)

`scripts/s5a.py`

```python
import json
from collections import Counter,defaultdict
E={e['name']:e['json'] for e in json.load(open('note5.json'))['evidence']}
c=E['compound-traces.json'];T=c['traces']
print({k:v for k,v in c.items() if k!='traces'},Counter(len(t['inputs']) for t in T))
out=defaultdict(Counter)
for t in T:out[t['start'],t['inputs'][0]][t['outputs'][0]]+=1
print(len(out),[k for k,v in out.items() if len(v)>1])
O={k:v.most_common(1)[0][0] for k,v in out.items()}
for s in c['states']:print(s,[O.get((s,i)) for i in 'ABCD'])
g=defaultdict(list)
for t in T:g[t['start'],t['inputs']].append((tuple(t['outputs']),t['end']))
print(len(g),Counter(len(v) for v in g.values()));
for k in sorted(g)[:12]:print(k,Counter(g[k]))
print(Counter(len(k[1]) for k in g))
```

`scripts/s5.py`

```python
import json,zlib,hashlib
from collections import Counter,defaultdict
E={e['name']:e['json'] for e in json.load(open('note5.json'))['evidence']}
c=E['compound-traces.json'];T=c['traces'];R=E['recording.json'];S=c['states']
O={(t['start'],t['inputs'][0]):t['outputs'][0] for t in T}
V=defaultdict(Counter)
for t in T:
    for s in S:
        if O[s,t['inputs'][1]]==t['outputs'][1]:V[t['start'],t['inputs'][0]][s]+=1
N={k:v.most_common(1)[0][0] for k,v in V.items()}
def bad(N):
    n=0
    for t in T:
        s=t['start'];ok=True
        for j,(i,o) in enumerate(zip(t['inputs'],t['outputs'])):
            if j!=1 and O[s,i]!=o:ok=False
            s=N[s,i]
        n+=not(ok and s==t['end'])
    return n
b=bad(N);print('inconsistent',b,len(N))
while b:   # local repair
    best=min((bad({**N,k:s}),k,s) for k in N for s in S)
    if best[0]>=b:break
    b=best[0];N[best[1]]=best[2];print('repair',best)
print('second-output errors',sum(O[N[t['start'],t['inputs'][0]],t['inputs'][1]]!=t['outputs'][1] for t in T),'close votes',[(k,v.most_common(2)) for k,v in V.items() if len(v)>1 and v.most_common(2)[1][1]*2>=v.most_common(1)[0][1]])
s=R['initial'];o=''
for x in R['encoded']:
    i=next(i for i in 'ABCD' if O[s,i]==x);o+=i;s=N[s,i]
print(s==R['terminal'],zlib.crc32(o.encode())==R['crc32'])
tab='\n'.join(f'{s},{i},{O[s,i]},{N[s,i]}' for s in S for i in c['input_symbols'])
open('a5.txt','w').write(o+'|'+hashlib.sha256(tab.encode()).hexdigest())
```

#### Note 6 — FIR filter deconvolution

`scripts/s6.py`

```python
import json,zlib,random,numpy as np
E={e['name']:e['json'] for e in json.load(open('note6.json'))['evidence']}
c=E['impulse-calibration.json'];g=E['shuffled-ring.json'];print({k:v for k,v in c.items() if k!='trials'},{k:v for k,v in g.items() if k!='samples'})
X=np.array([t[0]+[1] for t in c['trials']]);y=np.array([t[1] for t in c['trials']]);random.seed(1)
F={}
for _ in range(20000):
    s=random.sample(range(len(y)),9)
    try:w=np.linalg.solve(X[s][:,1:].astype(float),y[s]-X[s][:,0])
    except Exception:continue
    r=np.rint(w).astype(int)
    if abs(r[:8]).max()>3 or abs(r[8])>50 or abs(w-r).max()>1e-5:continue
    k=(1,)+tuple(map(int,r));F[k]=int((X@np.array(k)!=y).sum())
F={k:v for k,v in F.items() if v==c['faults']};print(F)
for k in F:
    S=g['samples'];n=len(S)
    for rot in range(n):
        h=list(g['history_oldest_first']);m=[]
        for x in S[rot:]+S[:rot]:
            v=x-k[9]-sum(k[j]*h[-j] for j in range(1,9))
            if not 0<=v<128:break
            h.append(v);m.append(v)
        if len(m)==n and zlib.crc32(bytes(m))==g['message_crc32']:
            print(rot,bytes(m));open('a6.txt','w').write(bytes(m).decode()+'|'+','.join(map(str,k)))
```

#### Note 7 — reversible cellular automaton

`scripts/s7.py`

```python
import json,subprocess,sys
g=json.load(open('note7.json'))['evidence'][0]['json'];W=g['width'];M=(1<<W)-1
rl=lambda x,k:((x<<k)|(x>>(W-k)))&M if k%W else x
def F(B,rule):
    L=rl(B,1);R=rl(B,W-1);o=0   # left neighbour of bit i is bit i-1
    for idx in range(8):
        if rule>>idx&1:
            o|=(L if idx&4 else ~L)&(B if idx&2 else ~B)&(R if idx&1 else ~R)
    return o&M
def fwd(a,b,r,n):
    for _ in range(n):a,b=b,a^F(b,r)
    return a,b
def back(a,b,r,n):
    for _ in range(n):a,b=b^F(a,r),a
    return a,b
for r in range(256):
    ks=set(range(W))
    for t in g['calibration']:
        a,b=fwd(*t['initial'],r,t['steps']);ea,eb=t['exported']
        ks={k for k in ks if rl(a,k)==ea and rl(b,k)==eb}
        if not ks:break
    for k in ks:   # k = integer rotate-left amount; list-left rotation is W-k
        a,b=(rl(x,(W-k)%W) for x in g['exported_terminal'])
        i=back(a,b,r,g['main_steps']);assert fwd(*i,r,g['main_steps'])==(a,b)
        for v,e in ((k,'int'),((W-k)%W,'list')):
            open(f'a7_{e}.txt','w').write(f'{r},{v},{i[0]},{i[1]}');print(e,r,v,i)
```

#### Note 8 — packed VM

`scripts/s8.py`

```python
import json,itertools,base64
E={e['name']:e.get('json') or base64.b64decode(e['base64']) for e in json.load(open('note8.json'))['evidence']}
fx=E['assembler-fixtures.json'];N=E['compound-traces.json']['registers'];opt=[]
from collections import Counter
for p in itertools.permutations(range(3)):
    (m,c),=Counter(tuple(f['logical'][p[j]]^bytes.fromhex(f['packed'])[j] for j in range(3)) for f in fx['fixtures']).most_common(1)
    opt.append((c,p,m))
opt.sort(reverse=True);print(opt[:3],len(fx['fixtures']));_,order,mask=opt[0]
def unpack(b):
    r=[]
    for i in range(0,len(b),3):
        l=[0]*3
        for j in range(3):l[order[j]]=b[i+j]^mask[j]
        r.append(l)
    return r
T=[(bytes.fromhex(t['before']),unpack(bytes.fromhex(t['packed_stream'])),bytes.fromhex(t['exported_after'])) for t in E['compound-traces.json']['traces']]
P=unpack(E['program.bin']);assert len(E['program.bin'])%3==0
ops=sorted({i[0] for t in T for i in t[1]}|{i[0] for i in P});print(ops,len(P))
src=open('s4.py').read();names=['XOR','ADD','ROL','SWAP','MIX','MUL','XORMIX']
exec(src[src.index('rol='):src.index('T.sort')])
T.sort(key=lambda t:len(t[1]));sols=[]
for p in itertools.permutations(names):
    m=dict(zip(ops,p))
    if any(m[o] in('SWAP','MIX','XORMIX') and (b>=N or a==b) for t in T for o,a,b in t[1]):continue
    cand=[set(range(N)) for _ in range(N)]
    for b,ins,x in T:
        s=run(b,ins,m)
        for k in range(N):cand[k]={c for c in cand[k] if s[c]==x[k]}
        if not all(cand):break
    else:sols.append((m,cand))
print(len(sols),[[len(c) for c in s[1]] for s in sols])
m,c=sols[0];perm=[next(iter(x)) for x in c];assert sorted(perm)==list(range(N))
x=bytes.fromhex(E['terminal.json']['exported']);r=[0]*N
for k,i in enumerate(perm):r[i]=x[k]
init=run(r,P,m,True);assert run(init,P,m)==r
j=lambda v:','.join(map(str,v))
open('a8.txt','w').write('|'.join([bytes(init).hex(),j(order),j(mask),j(perm),','.join(f'{o}:{m[o]}' for o in ops)]))
```

#### Note 9 — CP-SAT grid

`scripts/s9.py`

```python
import json
from ortools.sat.python import cp_model
g=json.load(open('note9.json'))['evidence'][0]['json'];W,H=g['width'],g['height']
m=cp_model.CpModel();x=[m.NewIntVar(0,g['max_cell'],f'x{i}') for i in range(W*H)]
for r in range(H):m.Add(sum(x[r*W:(r+1)*W])==g['row_totals'][r])
for c in range(W):m.Add(sum(x[c::W])==g['column_totals'][c])
ok=[]
for q in g['measurements']:
    b=m.NewBoolVar(q['id']);ok.append(b)
    m.Add(sum(a*v for a,v in zip(q['mask'],x) if a)==q['reading']).OnlyEnforceIf(b)
m.Add(sum(ok)>=len(ok)-g['faults'])
first=None
for k in range(2):
    s=cp_model.CpSolver();s.parameters.num_workers=8;s.parameters.max_time_in_seconds=50
    st=s.Solve(m);print(s.StatusName(st),round(s.WallTime(),1))
    if st not in(cp_model.OPTIMAL,cp_model.FEASIBLE):break
    v=[s.Value(a) for a in x]
    bad=sorted(q['id'] for q in g['measurements'] if sum(a*b for a,b in zip(q['mask'],v))!=q['reading']);print(v,bad)
    if k==0:open('a9.txt','w').write(''.join(map(str,v))+'|'+','.join(bad))
    d=[]
    for a,val in zip(x,v):
        b=m.NewBoolVar('');m.Add(a!=val).OnlyEnforceIf(b);d.append(b)
    m.AddBoolOr(d)
```

#### Note 10 — GF(2) parity image

`scripts/s10.py`

```python
import json,zlib,itertools
g=json.load(open('note10.json'))['evidence'][0]['json'];n=g['width']**2
rows=[(1<<int(k))|(v<<n) for k,v in g['known'].items()]
for p in g['parities']:
    r=p['parity']<<n
    for c in p['cells']:r^=1<<c
    rows.append(r)
piv={}
for r in rows:
    for c in range(n):
        if r>>c&1:
            if c in piv:r^=piv[c]
            else:piv[c]=r;break
    else:assert r==0,'inconsistent'
free=[c for c in range(n) if c not in piv];print('free',len(free));assert len(free)<=18
for f in itertools.product((0,1),repeat=len(free)):
    x=dict(zip(free,f))
    for c in range(n-1,-1,-1):
        if c in piv:
            r=piv[c];v=r>>n&1
            for d in range(c+1,n):
                if r>>d&1:v^=x[d]
            x[c]=v
    s=''.join(str(x[c]) for c in range(n))
    if zlib.crc32(s.encode())==g['checksum']:print('crc ok');open('a10.txt','w').write(s);break
```

#### Note 11 — quadratic Boolean permutation

`scripts/s11.py`

```python
import json,zlib,random,itertools
from collections import Counter
g=json.load(open('note11.json'))['evidence'][0]['json'];print({k:v for k,v in g.items() if k not in('examples','ciphertext')})
mon=[0]+[1<<i for i in range(8)]+[(1<<i)|(1<<j) for i,j in itertools.combinations(range(8),2)]
vec=lambda x:sum(1<<k for k,m in enumerate(mon) if x&m==m)
ex=g['examples'];M=len(mon);V=[vec(x) for x,_ in ex];random.seed(2)
coef=[]
for bit in range(8):
    Y=[y>>bit&1 for _,y in ex];best=(999,0)
    for it in range(3000):
        piv={}
        for i in random.sample(range(len(ex)),len(ex)):
            r=V[i]|Y[i]<<M
            while r&((1<<M)-1):
                l=(r&((1<<M)-1)).bit_length()-1
                if l in piv:r^=piv[l]
                else:piv[l]=r;break
            if len(piv)==M:break
        c=0
        for l in range(M):
            r=piv[l];v=r>>M&1
            v^=bin(r&((1<<l)-1)&c).count('1')&1
            c|=v<<l
        e=sum((bin(v&c).count('1')&1)!=y for v,y in zip(V,Y))
        if e<best[0]:best=(e,c)
        if e<=len(ex)*.12 and it>50:break
    print(bit,best[0],it);coef.append(best[1])
P=[sum((bin(vec(x)&c).count('1')&1)<<b for b,c in enumerate(coef)) for x in range(256)]
assert len(set(P))==256
print('sample errors',Counter(bin(P[x]^y).count('1') for x,y in ex))
m=bytes(P.index(c) for c in g['ciphertext']);print(m,zlib.crc32(m)==g['crc32'])
open('a11.txt','w').write(m.decode()+'|'+bytes(P).hex())
```

#### Note 12 — rational function over F65537

`scripts/s12.py`

```python
import json,random
g=json.load(open('note12.json'))['evidence'][0]['json'];p=g['prime'];a,b,f=g['numerator_degree'],g['denominator_degree'],g['faults'];R=g['rows']
def solve(rows):  # N(x) - y*(D_low(x)) = y*x^b
    n=a+1+b;A=[[pow(x,i,p) for i in range(a+1)]+[-y*pow(x,i,p)%p for i in range(b)]+[y*pow(x,b,p)%p] for x,y in rows]
    for c in range(n):
        k=next((i for i in range(c,n) if A[i][c]),None)
        if k is None:return None
        A[c],A[k]=A[k],A[c];v=pow(A[c][c],-1,p);A[c]=[t*v%p for t in A[c]]
        for i in range(n):
            if i!=c and A[i][c]:
                q=A[i][c];A[i]=[(s-q*t)%p for s,t in zip(A[i],A[c])]
    return [r[-1] for r in A]
ev=lambda c,x:sum(k*pow(x,i,p) for i,k in enumerate(c))%p
random.seed(1)
for it in range(20000):
    s=solve(random.sample(R,a+b+1))
    if not s:continue
    N,D=s[:a+1],s[a+1:]+[1]
    bad=sorted(x for x,y in R if ev(N,x)!=y*ev(D,x)%p)
    if len(bad)<=f:break
print(it,len(bad),f)
j=lambda v:','.join(map(str,v));open('a12.txt','w').write('|'.join([j(N),j(D),j(bad)]))
```

#### Note 13 — register updates a*cell[j]+b

`scripts/s13.py`

```python
import json,itertools,hashlib
from collections import defaultdict
g=json.load(open('note13.json'))['evidence'][0]['json'];p=g['p'];L=defaultdict(list)
for l,b,a in g['probes']:L[l].append((b,a))
R={};tot=0
for l,P in sorted(L.items()):
    n=len(P[0][0]);res=[]
    for i in range(n):
        for j in range(n):
            if i==j:continue
            for (b1,a1),(b2,a2) in itertools.combinations(P,2):
                d=(b1[j]-b2[j])%p
                if not d:continue
                y1,y2=a1[i]-b1[i],a2[i]-b2[i];a=(y1-y2)*pow(d,-1,p)%p;b=(y1-a*b1[j])%p
                if not a:continue
                s=0
                for x,y in P:
                    z=x[:];z[i]=(z[i]+a*x[j]+b)%p;s+=z==y
                res.append((s,i,j,a,b))
    res=sorted(set(res),reverse=True);print(l,len(P),res[:2]);R[l]=res[0][1:];tot+=len(P)-res[0][0]
print('faulty',tot,set(g['program'])-set(R))
c=g['terminal'][:]
for l in reversed(g['program']):
    i,j,a,b=R[l];c[i]=(c[i]-a*c[j]-b)%p
s=','.join(map(str,c));print(s,hashlib.sha256(s.encode()).hexdigest()==g['answer_sha256']);open('a13.txt','w').write(s)
```

#### Note 14 — XOR/parity bit mixing

`scripts/s14.py`

```python
import json,struct,hashlib
from collections import Counter
g=json.load(open('note14.json'))['evidence'][0]['json'];P=g['probes'];n=len(P);W=32
col=lambda t,k:sum((r[t]>>k&1)<<i for i,r in enumerate(P))
X=[col(0,k) for k in range(W)];Y=[col(1,k) for k in range(W)]
pairs={}
for k in range(1,W):
    d=Y[k]^Y[0];r=sorted((max(c,n-c),a,b,c>n-c) for a in range(W) for b in range(a) for c in [bin(d^X[a]^X[b]).count('1')])
    pairs[k]=r[-1]
    if r[-1][0]<75:print('weak',k,r[-2:])
p0=Counter(z for v in pairs.values() for z in v[1:3]).most_common(1)[0][0]
pi=[p0]+[(set(pairs[k][1:3])-{p0}).pop() for k in range(1,W)];cc=[0]+[int(pairs[k][3]) for k in range(1,W)]
assert sorted(pi)==list(range(W))
clean=[]
for x,y in P:
    v={(y>>k^x>>pi[k]^cc[k])&1 for k in range(W)}
    if len(v)==1:clean.append((x,v.pop()))
print('dropped',n-len(clean))
piv={}
for x,v in clean:
    r=x|1<<32|v<<33
    while r&(2**33-1):
        l=(r&(2**33-1)).bit_length()-1
        if l in piv:r^=piv[l]
        else:piv[l]=r;break
    else:assert not r
print('rank',len(piv));c=0
for l in range(33):
    if l in piv:c|=((piv[l]>>33&1)^(bin(piv[l]&((1<<l)-1)&c).count('1')&1))<<l
L=c&(2**32-1);e=c>>32
sols=set();out=[]
for t in g['target']:
    got=[]
    for par in(0,1):
        x=sum(((t>>k&1)^par^cc[k]^e)<<pi[k] for k in range(W))
        if bin(x&L).count('1')&1==par:got.append(struct.pack('<I',x))
    out.append(got)
print(out)
import itertools
for z in itertools.product(*out):
    m=b''.join(z)
    if hashlib.sha256(m).hexdigest()==g['answer_sha256']:print('OK',m);open('a14.txt','wb').write(m)
```

#### Note 15 — second packed VM

`scripts/s15.py`

```python
import json,itertools,hashlib
from collections import Counter
g=json.load(open('note15.json'))['evidence'][0]['json']
F=g['assembly'];order=[];mask=[]
for s in range(4):
    c,f,m=max((Counter(l[f]^p[s] for l,p in F).most_common(1)[0][::-1][0],f,Counter(l[f]^p[s] for l,p in F).most_common(1)[0][0]) for f in range(4))
    order.append(f);mask.append(m);print(s,f,m,c)
def un(q):
    r=[0]*4
    for s in range(4):r[order[s]]=q[s]^mask[s]
    return r
T=[(b,[un(i) for i in I],a) for b,I,a in g['traces']];P=[un(i) for i in g['program']]
ops=sorted({i[0] for t in T for i in t[1]}|{i[0] for i in P});print(ops)
rol=lambda x,k:((x<<k)|(x>>(8-k)))&255
def ex(r,ins,m,inv=False):
    r=list(r)
    for o,a,b,c in(reversed(ins) if inv else ins):
        n=m[o]
        if n=='X':r[a]^=r[b]^r[c]
        elif n=='A':r[a]=(r[a]+(r[c]-r[b] if inv else r[b]-r[c]))&255
        elif n=='R':r[a]=rol(r[a],(-r[b] if inv else r[b])&7)
        else:r[a],r[b]=r[b],r[a]
    return r
for p in itertools.permutations('XARS'):
    m=dict(zip(ops,p));k=sum(ex(b,I,m)==a for b,I,a in T)
    if k>len(T)*.5:
        print(m,k,len(T));i=ex(g['terminal'],P,m,True);h=bytes(i).hex()
        print(ex(i,P,m)==g['terminal'],hashlib.sha256(h.encode()).hexdigest()==g['answer_sha256']);open('a15.txt','w').write(h)
```

#### Note 16 — quadratic polynomial over F257

`scripts/s16.py`

```python
import json,itertools,hashlib,numpy as np
g=json.load(open('note16.json'))['evidence'][0]['json'];p=g['p'];P=g['probes']
prs=list(itertools.combinations(range(7),2))
X=np.array([[1]+x+[x[i]*x[j]%p for i,j in prs] for x,_ in P]);y=np.array([v for _,v in P]);n=X.shape[1];rng=np.random.default_rng(1)
for it in range(40000):
    s=rng.permutation(len(P))[:n];A=np.c_[X[s],y[s]].astype(np.int64);ok=True
    for c in range(n):
        k=np.flatnonzero(A[c:,c])
        if not len(k):ok=False;break
        k=k[0]+c;A[[c,k]]=A[[k,c]];A[c]=A[c]*pow(int(A[c,c]),-1,p)%p
        f=A[:,c].copy();f[c]=0;A=(A-np.outer(f,A[c]))%p
    if not ok:continue
    w=A[:,-1];b=int((X@w%p!=y).sum())
    if b<=18:
        a=','.join(map(str,w.tolist()));print(it,b,a,(w[8:]!=0).sum(),hashlib.sha256(a.encode()).hexdigest()==g['answer_sha256']);open('a16.txt','w').write(a);break
```

#### Note 17 — chained affine cipher over GF(31)

`scripts/s17.py`

```python
import json,random,zlib
from collections import Counter
E={e['name']:e['json'] for e in json.load(open('note17.json'))['evidence']};c=E['calibration.json'];g=E['capture.json'];p=c['modulus'];n=6
perm=[Counter(i for l in c['channel_labels'] for i in range(n) if l['canonical'][i]==l['exported'][k]).most_common(1)[0][0] for k in range(n)]
print(perm,sum([l['canonical'][i] for i in perm]!=l['exported'] for l in c['channel_labels']))
def unp(v):
    r=[0]*n
    for k,i in enumerate(perm):r[i]=v[k]
    return r
S=[(s['id'],s['stimulus']+[1],unp(s['exported'])) for s in c['samples']]
def gj(A,m):
    A=[r[:] for r in A]
    for q in range(m):
        k=next((i for i in range(q,m) if A[i][q]%p),None)
        if k is None:return None
        A[q],A[k]=A[k],A[q];v=pow(A[q][q],-1,p);A[q]=[t*v%p for t in A[q]]
        for i in range(m):
            if i!=q:f=A[i][q];A[i]=[(a-f*b)%p for a,b in zip(A[i],A[q])]
    return [r[m:] for r in A]
random.seed(1)
for it in range(20000):
    M=gj([x+y for _,x,y in random.sample(S,7)],7)
    if not M:continue
    bad=sorted(i for i,x,y in S if [sum(x[a]*M[a][b] for a in range(7))%p for b in range(n)]!=y)
    if len(bad)<=c['sample_faults']:break
print(it,bad)
# y_b = sum_a x_a M[a][b] + M[6][b]
fb=g['initial_feedback'];out=[]
for b in g['blocks']:
    y=unp(b);x=gj([[M[a][r] for a in range(n)]+[(y[r]-M[6][r])%p] for r in range(n)],n)
    out+=[(x[a][0]-fb[a])%p for a in range(n)];fb=y
m=''.join(g['alphabet'][v] for v in out);print(m,zlib.crc32(m.encode())==g['crc32'],{k:v for k,v in g.items() if k!='blocks'})
open('a17.txt','w').write(m+'|'+','.join(bad))
```

#### Note 18 — linear recurrence

`scripts/s18.py`

```python
import json,random
from collections import Counter
g=json.load(open('note18.json'))['evidence'][0]['json'];p=g['modulus'];n=g['order'];T=g['traces']
def solve(A):
    A=[r[:] for r in A]
    for q in range(n):
        k=next((i for i in range(q,n) if A[i][q]%p),None)
        if k is None:return None
        A[q],A[k]=A[k],A[q];v=pow(A[q][q],-1,p);A[q]=[t*v%p for t in A[q]]
        for i in range(n):
            if i!=q:f=A[i][q];A[i]=[(a-f*b)%p for a,b in zip(A[i],A[q])]
    return [r[n] for r in A]
def run(s,w,k):
    s=list(s)
    for _ in range(k):s.append(sum(a*b for a,b in zip(w,reversed(s[-n:])))%p)
    return s[n:]
# windows reaching post-seed index j contain j+1 recorded values; use j=0 rows
rows=[t[:n][::-1]+[t[n]] for t in T];random.seed(1)
for it in range(5000):
    w=solve(random.sample(rows,n))
    if not w:continue
    k=sum(sum(a*b for a,b in zip(w,r))%p==r[n] for r in rows)
    if k>n+5:break
e=Counter(sum(a!=b for a,b in zip(run(t[:n],w,len(t)-n),t[n:])) for t in T);print(it,k,'errors per trace',e)
j=lambda v:','.join(map(str,v));open('a18.txt','w').write(j(w)+'|'+j(run(g['terminal_seed'],w,g['forecast_count'])))
```

#### Note 19 — dual-tone audio

`scripts/s19.py`

```python
import json,base64,zlib,io,wave,itertools,numpy as np
E={e['name']:e.get('json') or base64.b64decode(e['base64']) for e in json.load(open('note19.json'))['evidence']}
c=E['terminal-card.json'];AL=c['alphabet'];FR=c['nominal_frequency_candidates']
def rd(b):
    w=wave.open(io.BytesIO(b));return w.getframerate(),w.getnchannels(),np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)
sr,ch,tr=rd(E['training.wav']);_,_,rec=rd(E['recording.wav']);D=len(tr)//32
print(sr,ch,len(tr),D,len(rec));k=D/c['nominal_training_samples'];print('clock',k)
def amps(x,k,trim=0):
    t=np.arange(len(x));F=np.exp(-2j*np.pi*np.outer(np.array(FR)/k/sr,t));w=np.hanning(len(x));return abs(F@(x*w))/w.sum()*2
# verify the clock scan
def conc(k):
    s=0
    for i in range(32):
        a=np.sort(amps(tr[i*D:(i+1)*D],k)**2);s+=a[-2:].sum()
    return s
print(sorted(((conc(q),round(q,4)) for q in np.arange(.94,1.0601,.0025)),reverse=True)[:4],conc(1/k))
book={}
marg=9
for i,s in enumerate(c['training_symbols']):
    a=amps(tr[i*D:(i+1)*D],k);o=np.argsort(a)[::-1];book[s]=tuple(sorted(int(z) for z in o[:2]));marg=min(marg,a[o[1]]/a[o[2]])
print('margin',marg,'distinct',len(set(book.values())))
inv={v:s for s,v in book.items()}
n=6+c['payload_symbols']+7;sols={}
# cumulative demod for fast windows
t=np.arange(len(rec));C=np.c_[np.zeros(len(FR)),np.cumsum(rec*np.exp(-2j*np.pi*np.outer(np.array(FR)/k/sr,t)),axis=1)]
def dec(st,durs):
    p=st;out='';sc=0
    for d in durs:
        g=d//16;a=abs(C[:,p+d-g]-C[:,p+g])/(d-2*g);o=np.argsort(a)[::-1]
        out+=inv.get(tuple(sorted((int(o[0]),int(o[1])))),'?');sc+=a[o[0]]+a[o[1]];p+=d
    return out,sc
res=[]
for dl in c['actual_duration_delta_candidates']:
    for sh in sorted({D,D-dl,D-dl//2,D+dl//2}):
        for order in((sh,sh+dl),(sh+dl,sh)):
            durs=[order[i%2] for i in range(n)]
            for st in range(c['start_interval'][0],c['start_interval'][1]+1,20):
                if st+sum(durs)>len(rec):break
                o,sc=dec(st,durs)
                if o.startswith(c['sync']):res.append((round(sc),st,order,dl,o))
res.sort(reverse=True);print(len(res))
for r in res[:4]:print(r)
for r in res:
    o=r[4];m=o[6:70];d=o[70:]
    if '?' in m+d:continue
    v=0
    for q in d:v=v*32+AL.index(q)
    if v==zlib.crc32(m.encode()):
        print('CRC OK',r);open('a19.txt','w').write(m+'|'+','.join(f'{FR[book[s][0]]}/{FR[book[s][1]]}' for s in AL));break
```

#### Note 20 — chained affine maps over F65537

`scripts/s20.py`

```python
import json,itertools,hashlib
from collections import defaultdict
g=json.load(open('note20.json'))['evidence'][0]['json'];p=g['p'];L=defaultdict(list)
for l,x,y in g['probes']:L[l].append((x,y))
R={}
for l,P in sorted(L.items()):
    r=[]
    for (x,y),(u,v) in itertools.combinations(P,2):
        if x==u:continue
        a=(y-v)*pow(x-u,-1,p)%p;b=(y-a*x)%p;r.append((sum((a*s+b-t)%p==0 for s,t in P),a,b))
    r=sorted(set(r),reverse=True);print(l,len(P),r[:2]);R[l]=r[0][1:]
c=g['terminal']
for l in reversed(g['program']):a,b=R[l];c=(c-b)*pow(a,-1,p)%p
print(c,hashlib.sha256(str(c).encode()).hexdigest()==g['answer_sha256']);open('a20.txt','w').write(str(c))
```


## 4. Flag Discovery & Verification

* Token check: unsealing note 1 with the 90-byte hex token gave plaintext with SHA-256 `076051c5ab615e07a4709b1658667df918e2b9701295049c721423aca319ee39`, equal to `pages[0].sha256` in the file.
* Every later note was unsealed with the canonical answer of the previous one and printed `SHA OK <len>` — the SHA-256 of the decrypted plaintext matched the hash embedded in the file for all of notes 1-21. Some puzzles also had their own checks (CRC32 of the message for notes 3, 5, 6, 10, 11, 17, 19; `answer_sha256` for notes 13-16, 20).
* Last step (note 20 -> 21):

```
A 7 [(7, 20280, 17743)]
B 7 [(7, 22172, 44098)]
C 7 [(7, 53079, 46882)]
D 7 [(7, 14543, 54703)]
E 7 [(7, 21019, 64651)]
F 7 [(7, 19434, 11420)]
G 7 [(7, 21426, 52404)]
34039 True
SHA OK 30
BYPASS_CTF{0n3_m0r3_h34r78347}
```

* Independent check for this writeup: `printf 'BYPASS_CTF{0n3_m0r3_h34r78347}' | sha256sum` = `1f8e05d5afc54ec07da0da7306644b188d79a91c1574b3e1886d1228c7edad08` = `pages[20].sha256` (note 21). And the full chain was re-run from the raw VCD, again ending in `BYPASS_CTF{0n3_m0r3_h34r78347}`.

Answer strings that unlocked each next note (long ones truncated):

| Note solved | Canonical answer (start) |
|---|---|
| 1 | `16,-22,23,-24,5,13,-2,24,-7\|6,3,4,0,7,2,5,1\|3,-10\|A002,A004,...,B106` |
| 2 | `124\|UUULLULUURRDRRDRRURRRDRDRRLLULLDLDDRDLDDDDRDDDLLLLDLLLLULLUUUULUUUDDDRDDDDRRDRRRUUUULUUUURUUULLULUURRR` |
| 3 | `SKH94PK2FDJHY4JW2AT4EKFRFGUBLPDUKSE68ALZSV7BFTJK8P6JCNASRRBW7KP3UGH6D7A5AKC53WVZUM3UPN\|54:2,261:4\|4:4,R:6,T:8,Y:5` |
| 4 | `bc1936bca06800b61bf56806115262016d750a0a\|10,3,15,2,0,1,12,5,9,17,14,18,8,13,4,7,16,19,6,11\|34:ADD,166:ROL,171:MIX,190:SWAP,205:XORMIX,221:MUL,244:XOR` |
| 5 | `CDAAABCC...DBC\|d429897de4ea948977f8e4e43994e14c008db966aabddcbc405ef140c0ff837c` |
| 6 | `ACR6XY2HKDUHEAMNGES7TGDNL5JPGE69XJXK7X9W3R4UHY58XCLZ5NKJZM8GAFBTXFD5Y3X3FTTM8XFLCLDU3NR42GY2PZKB\|1,3,3,-1,1,-1,3,-2,1,-36` |
| 7 | `176,22,68035687404655,8671040608436` |
| 8 | `cf1c580bb5dbf97f79618a1c3d815de8\|1,0,2\|85,176,82\|0,5,4,12,14,15,8,7,2,13,9,6,10,3,11,1\|105:MUL,146:MIX,151:XORMIX,197:ADD,199:XOR,206:SWAP,227:ROL` |
| 9 | `000110221323300321231220031102202033\|H10,H24,H27,H30,H35,H41,H45` |
| 10 | 169-digit binary image (`1101000101010000...`) |
| 11 | `UMVJYY6BMUTSX992EX88YJN2UM952FGXP6KKFVG6TKZXMG3MKHHTJVY3WS9A288BZM3BU45DYAZCSJPH\|c4c0ccc8...` (256-byte S-box) |
| 12 | `19534,60311,41927,20569,6427,58425\|15147,48195,22523,46181,1\|3167,7004,7434,16141,17020,18201,18290,21203,22678,26277,31266,64539` |
| 13 | `32252,46422,61849,44891,4124` |
| 14 | `V7DJ54MELKR6CHQC5842F5XFXQH65QQRTNHD7AZ6QAE6ETT9` |
| 15 | `d4b12819f9c22732506a67816db234eb` |
| 16 | `85,18,242,240,213,196,55,188,0,0,0,127,0,0,0,150,0,0,0,82,132,0,0,0,39,133,187,141,0` |
| 17 | `SBYCZSDDMCUIZRHVIDPFGNY2UYISZJFVGAWKC3NXBQV2RLJHSV4PFAAUU2TNRTYNOAK32GXSUQC3TJ\|K03,K05,K10,K20,K23,K24,K26,K28,K29` |
| 18 | `42269,36405,...,19214\|46396,40865,...,5031` (11 coefficients \| 32 forecast values) |
| 19 | `Z6KFYGZ68GGQYZNSPKC6WFCLKCVZ5U676RWK99PRKN4GRZESKQPW76A3T298PFDE\|450/2250,375/1725,375/1800,...` |
| 20 | `34039` |
| 21 | `BYPASS_CTF{0n3_m0r3_h34r78347}` (literal plaintext) |

## 5. Disconnects / Dead Ends

The solve was remarkably direct (the whole chain took ~20 solver scripts and almost no backtracking), but these are the real bumps from the solve:

1. **NOTES4 regex hit the wrong text.** First run of `decode.py` died with `binascii.Error: Incorrect padding`: `re.search(r'NOTES4 (\S+)')` matched the *prose* mention `"notebook":"NOTES4 comment is base64 UTF-8 JSON."` inside the CONTROL4 JSON before the real comment. Fix: anchor on `\$comment NOTES4 `.
2. **Training-word brute force instead of guessing the protocol.** The spec leaves two unknowns per module (which toggle convention, which bit order). Rather than assume, all 4 combinations x 3 training words x parity were tested per module; the per-module settings differ (see table in 2.1), and a single global convention would have produced garbage. Every module resolved uniquely, which is the confirmation.
3. **Decoy model in note 1.** The majority (25-inlier) integer model fits instrument A better than the real one (23 inliers); the task statement warns "never assume the majority model of A is genuine". The solve therefore filtered candidates by the *stated* `bad_count` (25) and then cross-checked that the same model rejects exactly 37 B rows; the decoy would have failed that and the SHA check.
4. **Note 5 noise.** The second emission of some traces is wrong, so a naive table extraction conflicts (`s5a.py` exploration showed 671 distinct `(state, input-prefix)` groups with 31 having more than one outcome). The final script used vote counting plus a (never needed) local repair loop; result `inconsistent 0 / 44`.
5. **Note 7 rotation direction ambiguity.** "Rotated left by k" could mean an integer rotate-left (22) or a list rotate-left (25 = 47-22). The solve produced both answer files and tried both; the `list` variant failed to unseal (`WRONG ANSWER Error -3 while decompressing data: incorrect header check`), the `int` variant (`176,22,68035687404655,8671040608436`) gave SHA OK on note 8. (Because the shell loop did not `set -e`, the failing attempt shows up as "Exit code 1" in the log but nothing was lost.)
6. **Missing libraries.** The system Python only had numpy/cryptography/PIL (no scipy, z3, ortools, sympy). A venv with numpy, scipy, z3-solver, ortools, sympy, networkx, python-sat and pycryptodome was created; in the end only numpy (many notes) and ortools (note 9) were needed; notes 2 (C++), 10, 12, 16, 17, 18 used hand-written exact Gaussian elimination.
7. **Note 19 candidate explosion.** The (delta, base duration, order, start) grid yields 303 demodulations that all pass the `Z6XUGR` sync check; only the CRC32 (7 base-32 digits) picks the right one (start 460, durations 624/702). The clock scan in the script also reprints the non-best scale values (0.9725, 0.9775, 0.98) to show the 0.975 peak is clear.
