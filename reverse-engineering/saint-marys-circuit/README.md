# Saint Mary's Circuit — Writeup

**Category:** Reversing (VCD waveform forensics / chained decoding puzzle)
**Flag:** `BYPASS_CTF{7h3_pul53_r3fu53d_70_d13}`

> Challenge text: *"A signal recorder found beneath Saint Mary's Hospital captured the last activity of an unfamiliar research circuit ... several signal lines appear to have changed their behavior. The surviving trace includes repeated activity and readings from before the failure. Within those observations, the circuit may have preserved the results of its final operation."*

## 1. Initial Insight

`Saint_Marys_Circuit.vcd` (14,357 lines, 677,231 bytes) is a VCD (value-change dump) logic-analyzer capture with six signals
(`clk`, `valid`, `cal`, 5-bit `module`, 8-bit `index`, 12-bit `bus`). The key observation was reading the file's own
`$comment` records in the header instead of looking at the waveform shapes:

* `$comment CONFIG9 {...}` is a **machine-readable decoding specification** (JSON): sampling rule, the wiring model, the data encoding (Gray index, Hamming(12,8), XOR chain),
  16 module descriptors (active clock edge, 20 training words, `start_sequence`, `data_count = 12`) and an `archive` block (`key = SHA256(token)`, nonce, HMAC-SHA256 stream, expected SHA-256 and size 2,621,185 of an inner file named `Saint Mary's Circuit.vcd`).
* `$comment SEALED9 <base64>` is the sealed ciphertext of that inner archive (565,328 base64 characters = 423,996 ciphertext bytes, which inflate to 2,621,185 bytes).

So the challenge is "implement the spec": the capture hides a **token** that is the decryption key of a sealed second VCD. That inner VCD turned out to be
another self-describing capture (`CONTROL {...}`), which in turn contains 21 nested, mutually-keyed puzzle records; record 21 is the flag. The title's
"preserved the results of its final operation" = the terminal record. The "damaged equipment / changed behaviour of several signal lines" = the unknown bit permutations, XOR masks, opcode bijections and sparse corrupted
readings every puzzle has to be calibrated against.

## 2. Mathematical/Technical Approach

### Layer 1 — decode the 16-module capture (`solve.py`)
1. **Sampling.** Rebuild the per-timestep state of all six signals; a sample is a *transition of `clk` to the module's active edge* (`falling` for most modules, `rising` for modules 5, 11, 12, 14 and 15) with `valid=1` and `module` matching. `cal=1` samples are calibration words, `cal=0` samples are data captures. Everything else is a decoy.
2. **Wiring recovery.** Each module has an unknown permutation of the 12 word bits and an unknown XOR mask. The 20 training words are `0, 1, 2, 4, ..., 2048` (a one-hot sweep) followed by 7 random words. Word `0` read back is the mask `m`; for every one-hot word `1<<b`, `observed XOR m` is a single bit at position `perm[b]`. The 7 random words are used as an assertion that the recovered `(perm, mask)` reproduces all 20 observations.
3. **Unwire + Hamming(12,8).** Undo mask and permutation to get the logical 12-bit word. It is a Hamming(12,8) code (positions 1..12 from LSB, parity at 1,2,4,8, even parity): the syndrome is the XOR of the positions of all set bits; a nonzero syndrome `s` means "flip bit `s`" (at most one corrupt bit). Data bits sit at positions 3,5,6,7,9,10,11,12 (LSB data bit first) -> one byte. 5-11 corrections per module were needed.
4. **Index = Gray code.** The 8-bit `index` bus is `g = seq XOR (seq>>1)` with `seq` advancing mod 256 from `start_sequence`; invert Gray (`n ^= n>>1; n ^= n>>2; n ^= n>>4`), logical position is `(seq - start) mod 256`, which must come out as exactly `{0..11}` once each (captures are repeated/shuffled; every repeat must agree).
5. **XOR chain.** "Each decoded byte is current original XOR previous original": undo with a running XOR (`prev ^= decoded; original = prev`).
6. **Token + key.** Concatenate the 16 modules x 12 bytes = 192 bytes; token = **lowercase hex text** (384 chars, "token_encoding: ASCII text"). `key = SHA256(token)`; keystream = `HMAC-SHA256(key, nonce || uint32_be(counter))` for counter 0,1,..; `plain = zlib.inflate(ciphertext XOR keystream)`. Result: 2,621,185 bytes whose SHA-256 matches the one in `CONFIG9` -> cryptographic confirmation that the whole layer is right.

### Layer 2 — the inner capture (`l2.py`, `rec.py`)
The inner VCD has signals `CLK`, 2-bit `MODE`, 8-bit `REF`, 8-bit `BUS`, 256-bit `ARCHIVE` and a `CONTROL` JSON comment: *21 records; record n is XORed with a SHAKE-256 stream keyed by
`b"QC" || u32be(n) || previous`; then zlib-inflate; `previous` = the canonical answers of record n-1, in printed order, joined by LF with no trailing LF; the terminal record is the UTF-8 flag;
record 1's "previous" is the recovered dispatch string.* Sampling is on rising `CLK`:
* **MODE 0**: `REF` is a known logical byte and `BUS` the physical byte seen through a fixed *bit permutation + XOR constant* ("eleven faulty probe bits"). For each physical bit, pick the (logical bit, inversion) that agrees with the most of the 80 probes (78-80 of the 80 probes agree for the winning (logical bit, inversion), only ~43-51 for the runner up) -> exact wiring despite the faults.
* **MODE 1**: `BUS` bytes pushed through that wiring spell the 57-byte **dispatch** key `DISPATCH-23C8802C1B0D8781FA036B3E47C39487102BAC16EC44EFC9`, confirmed by the supplied `anchor_crc32`.
* **MODE 2**: successive 256-bit `ARCHIVE` words (big-endian) are concatenated and truncated to `archive_bytes = 283,735`; parsed as u32be-length-prefixed ciphertexts -> **21 records** (sizes 3,090 ... 144,707 ... 44 bytes).

Decrypted record format: `FWR3` magic, then repeated `SPEC` / `DATA` blobs (u32be length | bytes). Every record 1..20 holds **two puzzles** (SPEC text + JSON DATA); the **canonical answers** of the two puzzles, joined with `\n`, are the key material for the next record. A wrong answer simply fails to inflate, so every record is self-checking and the whole chain is an oracle: ambiguous candidates (rotation direction, clock shift, ...) are resolved by trying to open the next record (`tryopen` in `lib.py`).

### Layer 3 — the 20 records (40 puzzles); all solved with calibrate-then-invert
Every puzzle has the same shape: *unknown fixed transformation (bijection of opcodes, bus permutation, XOR mask, affine map, field prime, ...) + calibration data that contains a bounded number of corrupted entries* -> recover the transformation by exhaustive search over a small group, **RANSAC / consensus over random minimal subsets**, majority vote or exact modular linear algebra, then invert it on the "main" data and validate by CRC / SHA-256 / opening the next record.

| # | Puzzle A | Technique | Puzzle B | Technique |
|---|---|---|---|---|
| 1 | Postfix Scriptorium: 6 opaque operator tags <-> ADD,SUB,MUL,XOR,ROL,MIX (5 altered calibrations) | try all 6! = 720 bijections, score vs 35 calibration expressions (best 30/35), evaluate main RPN programs to ASCII, CRC32 | Resonance Kernel: 9-tap FIR + bias, rotated output recording, 9 bad readings | RANSAC: exact-solve random 9-subsets (round to ints; coefficient 0 fixed = 1), then try every rotation, invert the filter, CRC |
| 2 | Clockwork Oracle: 20-byte-register reversible VM, 7 opcodes + export permutation of registers | search 7! opcode maps, intersect per-slot register candidates across traces (unique), run main program backwards | State Bus: Mealy lookup, `(state,input)->(output,next)` | follow table to recover inputs, SHA-256 check |
| 3 | Halfword Machine: same VM with 16-bit regs, new opcodes (ANDXOR 0xfff0) | permutations of opcode subset, inverse program | Binary Lattice: 20-bit invertible affine map over GF(2) with sparse output faults | robust consensus: Gaussian elimination over random `w+3` row subsets per output bit until error count <= bound, invert main blocks |
| 4 | Parity-Coupled Permutation (32-bit) | same GF(2) robust affine fit (`lib.affine`), 17 false bits | Predicate Machine: opcode -> modulus in {3,5,7,11}; `if cell[b]%m < cell[c]%m then a+=b else a^=c` | 4! assignments tested on traces, invert program |
| 5 | Sheared Codebook: Hamming(7,4) behind an unknown bit permutation + polarity | fit per-bit (position, polarity) on noisy training, restore, nearest-codeword decode, CRC32 | Latent Channel: min-cost hidden-state path (HMM/Viterbi style) with lexicographic tie-break | backward DP then forward argmin walk |
| 6 | Integer Lifts: exact updates `x_i += c*x_j^2` | undo in reverse order (exact integers) | Composite Register: affine map over F257, 5 bad probes | RANSAC with mod-p Gaussian elimination (`solvep`) |
| 7 | Feedback Alphabet: `c[i]=m[i]+k[i mod p]+a*c[i-1] mod 251`, period 5-10 | brute force `a` and period; per-phase mode of residuals = key | Noncommuting Operations: per-letter `cell_i += a*cell_j + b mod 65537` | per-letter (i,j,a,b) from pairwise probe differences + consensus, invert the program |
| 8 | Reversible Loom: 1-D binary CA `(A,B)->(B, A xor F(B))`, unknown 8-bit rule + export rotation | 256 rules x rotation consistent with all calibrations, rewind main run (rotation direction ambiguous -> two candidates, tested by opening record 9) | Prism Matrix: 6-channel affine map over a prime field, bus permutation, chained blocks, 9 damaged calibrations | 720 channel permutations scored on labels, RANSAC (7-row subsets), chained inversion, ids of damaged samples |
| 9 | Masked Parity Volume: 7 bytes/row (6 data + XOR parity), bus reorder + XOR mask, one erased byte per row | per-slot majority vote for (source byte, mask); rebuild erased byte from parity | Physical Instruction Bus: 4-byte instructions, field reorder + XOR masks, 4 ops | same bus vote, 4! opcode maps, invert program |
| 10 | Broken Telegraph: canonical Huffman, 4 unknown code lengths (multiset known), 4-lane interleave, two burst errors | enumerate length permutations (Kraft sum must be 1), burst start/length windows, deinterleave, decode, CRC32; opened next record to disambiguate | Feedback Cell: `S <- a*S + b*input mod 65537` | pairwise 2x2 solve, majority over probes, run backwards |
| 11 | Rational Refraction: rational function over a prime, 12 corrupt outputs | linear system `P(x) - y*Q(x) = y*x^m` on random subsets (monic Q), keep when <= 12 residuals | Frozen Recurrence: order-11 linear recurrence mod p, 32-step forecast | solve 11x11 from random traces, accept on >k+10 matches, forecast |
| 12 | Trellis Echo: K=5 rate-1/3 convolutional code, unknown masks + polarity | try all 31 masks per channel on training, hard-decision Viterbi (16 states), CRC32 | Black Pendulum: fixed-point `v+=impulse-floor(x/d); x+=v`, sensor `gain*x+bias`, clock shift k, 6 false readings | numpy brute force over (x0,v0,d) hitting the trusted terminal position, then mode-count of `reading-gain*x` over shifts/gains |
| 13 | Circular Multiplication: circulant kernel over F257 | solve circulant system per probe, vote the kernel, invert target | Rotated Bit Bus: 32-bit permutation+mask | per-bit agreement count over probes |
| 14 | Locked Circuit: keys/doors/switches/time-mod-5 maze, min time then lexicographic path | Dijkstra on the reverse of the product state graph `(pos, keys, doors, switches, t mod 5)`, tie-break by smallest move letter | Unwritten Parities: 13x13 binary image, 63 missing cells, parity equations | GF(2) elimination (`lib.solve`), CRC32 |
| 15 | Projection Calc: 6x6 grid in 0..3, row/col totals trusted, 7 bad projections | RANSAC modular solve with totals + 26 random projections | Parity Cathedral: two deg-7 polynomials, only the unordered pair (sum, product) is visible | interpolate `f+g` (robust), `f*g` (deg 14), discriminant `D=(f+g)^2-4fg=(f-g)^2`, modular sqrt, `f,g=(S+-sqrt D)/2` |
| 16 | Nonlinear Parity: 8-bit permutation, each output bit has algebraic degree <= 2 | fit ANF (37 monomials) per bit by GF(2) RANSAC, invert the permutation, decode | Serial Operators: letters = affine bijections over F65537 | per letter (a,c) by pairs+consensus, invert sequence |
| 17 | Extension Field Bus: affine map over GF(2^8) (poly 0x11b) | Gauss-Jordan in GF(256) with RANSAC (<= 11 bad) | Phase Mesh: pairwise phase differences mod p, hundreds corrupted | triangle voting around the anchor node, list edges that disagree |
| 18 | Carry Cipher: `y=a*x+b+S; S=3S+5x+y` over F257 | the stream is linear in (a, b, S0): one linear system | Spectrum Card: 32 symbols = distinct dual tones, unknown clock factor (0.975), alternating short/long symbol durations (2 WAVs) | Goertzel-style tone energies -> measured codebook; search start/duration/sign of delta; CRC base-32 digits |
| 19 | Network Projection: hidden graph, neighbour-sum probes, bus permutation, damaged probes | per channel RANSAC for a 0/1 adjacency row; bus from calibration label votes | State Echo: Mealy machine with wrong second outputs in compound runs | local search on next-state table minimising inconsistent traces |
| 20 | Field of Mirrors: unknown prime (interval), affine relabel of x, twin polynomials | best prime = most register tests satisfied; affine relabel by pair voting; twin-polynomial trick as in 15B | Packed Oracle: 3-byte packed VM instructions (field order + masks), export bus | majority vote for field/mask, then the register-VM search of 2/20 |
| 21 | terminal record | decrypt with SHAKE-256 keyed by the answers of record 20 -> zlib -> the flag | | |

Record 21 is 44 bytes of ciphertext; decrypted with `SHAKE256(b"QC" || u32be(21) || a20)` and inflated, it is exactly the flag string.

## 3. Implementation (actual code, in code blocks, with filenames)

Run order: `scripts/solve.py` -> `l2.py` -> (`rec.py` for record 1; `show.py` for records 2..20) -> `r1.py` ... `r20.py` (18 is split in `r18a.py` + `r18b.py`) -> final decrypt of record 21 (inline, last step of `run_all.sh`).
Dependencies: Python 3 with `numpy` and `sympy` (`sqrt_mod`). The original venv also had scipy, z3, ortools, pysat, pycryptodome, pillow, galois, numba installed, none of which the final scripts import.
`show.py O n` opens record n using `O/a{n-1}` and writes `O/r{n}_{i}_SPEC|DATA`; `r{n}.py O` reads those and writes `O/a{n}` (the next record's key).

### 3.1 Layer 1

#### `scripts/solve.py`

```python
import sys,json,re,base64,hashlib,hmac,zlib
from collections import defaultdict
raw=open(sys.argv[1]).read()
cfg=json.loads(re.search(r'CONFIG9 (\{.*?\}) \$end',raw,re.S).group(1))
sealed=re.search(r'comment SEALED9 (.*?)\$end',raw,re.S).group(1)
ct=base64.b64decode(''.join(sealed.split()))
body=raw[raw.index('$enddefinitions'):]
body=re.sub(r'\$comment.*?\$end','',body,flags=re.S).replace('$enddefinitions $end','')
st={c:None for c in '!"#$%&'}; steps=[]; 
for l in body.split('\n'):
    l=l.strip()
    if not l or l.startswith('$'): continue
    if l[0]=='#':
        steps.append(dict(st))   # state after previous timestep
    elif l[0]=='b':
        v,i=l[1:].split(); st[i]=int(v,2) if set(v)<=set('01') else None
    else: st[l[1:]]=int(l[0]) if l[0] in '01' else None
steps.append(dict(st))
edge={m['module']:m['active_edge'] for m in cfg['modules']}
cal=defaultdict(list);dat=defaultdict(list)
for a,b in zip(steps,steps[1:]):
    if a['!'] is None or a['!']==b['!']: continue
    e='rising' if b['!'] else 'falling'
    if b['"']!=1 or edge.get(b['$'])!=e: continue
    (cal if b['#'] else dat)[b['$']].append((b['%'],b['&']))
tok=b''
for m in cfg['modules']:
    k=m['module'];T=m['training_words'];C=[x[1] for x in cal[k]]
    assert len(C)==len(T),(k,len(C),len(T))
    mask=C[T.index(0)]
    perm=[]
    for b in range(12):
        d=C[T.index(1<<b)]^mask; assert bin(d).count('1')==1,(k,b); perm.append(d.bit_length()-1)
    wire=lambda w:sum(((w>>b)&1)<<perm[b] for b in range(12))^mask
    assert all(wire(t)==c for t,c in zip(T,C)),k
    out={};fix=0
    for g,w in dat[k]:
        w^=mask; u=sum(((w>>perm[b])&1)<<b for b in range(12))
        s=0
        for p in range(1,13):
            if u>>(p-1)&1: s^=p
        if s: assert s<=12; u^=1<<(s-1);fix+=1
        by=sum(((u>>(p-1))&1)<<i for i,p in enumerate([3,5,6,7,9,10,11,12]))
        n=g; 
        for sh in(1,2,4): n^=n>>sh
        out.setdefault((n-m['start_sequence'])%256,set()).add(by)
    print(k,len(dat[k]),sorted(out),'fixed',fix,file=sys.stderr)
    assert sorted(out)==list(range(m['data_count'])) and all(len(v)==1 for v in out.values()),(k,out)
    prev=0;o=[]
    for i in range(m['data_count']): prev^=min(out[i]); o.append(prev)
    tok+=bytes(o)
token=tok.hex(); print('token',token,tok)
A=cfg['archive'];key=hashlib.sha256(token.encode()).digest();n=bytes.fromhex(A['nonce'])
ks=b''.join(hmac.new(key,n+i.to_bytes(4,'big'),hashlib.sha256).digest() for i in range(len(ct)//32+1))
d=zlib.decompressobj(); pt=d.decompress(bytes(x^y for x,y in zip(ct,ks)),A['bytes']+1)
print(len(pt),A['bytes'],hashlib.sha256(pt).hexdigest()==A['sha256'])
open(sys.argv[2],'wb').write(pt)
```

### 3.2 Layer 2 and the record framework

#### `scripts/l2.py`

```python
import sys,json,re,hashlib,zlib,struct,pickle
raw=open(sys.argv[1]).read()
ctl=json.loads(re.search(r'CONTROL (\{.*?\}) \$end',raw).group(1))
st={};S=[]
for l in raw[raw.index('$enddefinitions'):].split('\n')[1:]:
    if not l or l[0] in '#$': continue
    if l[0]=='b': v,i=l[1:].split(); st[i]=int(v,2)
    else:
        if l=='1A' and st.get('A')==0: S.append((st['B'],st['C'],st['D'],st['E']))
        st['A']=int(l[0])
P=[(r,b) for m,r,b,_ in S if m==0];print(len(P))
# each physical bit = logical bit ^ const
best=[]
for pb in range(8):
    s=sorted(((sum(((b>>pb)&1)==(((r>>lb)&1)^x) for r,b in P),lb,x) for lb in range(8) for x in(0,1)),reverse=True)
    print(pb,s[:3]); best.append(s[0])
def dec(b): return sum((((b>>pb)&1)^best[pb][2])<<best[pb][1] for pb in range(8))
D=bytes(dec(b) for m,_,b,_ in S if m==1)
print(len(D),D,zlib.crc32(D)==ctl['anchor_crc32'])
A=b''.join(e.to_bytes(32,'big') for m,_,_,e in S if m==2)[:ctl['archive_bytes']]
recs=[];o=0
while o<len(A):
    n=struct.unpack('>I',A[o:o+4])[0]; recs.append(A[o+4:o+4+n]); o+=4+n
print([len(r) for r in recs],len(recs),o==len(A))
pickle.dump((D,recs),open(sys.argv[2],'wb'))
```

#### `scripts/rec.py`

```python
import sys,hashlib,zlib,pickle,struct,os
D,recs=pickle.load(open(sys.argv[1] if sys.argv[1].endswith('pkl') else sys.argv[1]+'/recs.pkl','rb'))
def openrec(n,prev):
    c=recs[n-1];ks=hashlib.shake_256(b'QC'+struct.pack('>I',n)+prev).digest(len(c))
    p=zlib.decompress((int.from_bytes(c,'big')^int.from_bytes(ks,'big')).to_bytes(len(c),'big'))
    assert p[:4]==b'FWR3',p[:20]
    out=[];o=4
    while o<len(p):
        t=p[o:o+4];n2=struct.unpack('>I',p[o+4:o+8])[0];out.append((t,p[o+8:o+8+n2]));o+=8+n2
    return out
if __name__=='__main__':
    n=int(sys.argv[2]);prev=open(sys.argv[3],'rb').read() if len(sys.argv)>3 else D
    for i,(t,b) in enumerate(openrec(n,prev)):
        fn=f'{os.path.dirname(sys.argv[1])}/r{n}_{i}_{t.decode()}';open(fn,'wb').write(b)
        print(fn,len(b));print(b[:6000].decode('utf8','replace'))
```

#### `scripts/show.py`

```python
import sys,json,pickle
from rec import openrec
def sm(o,d=0,k=''):
    p='  '*d+(k+': ' if k else '')
    if isinstance(o,dict):
        print(p+'{');[sm(v,d+1,str(a)) for a,v in o.items()]
    elif isinstance(o,list):
        s=json.dumps(o)
        if len(s)<700: print(p+s)
        else:
            print(p+f'list[{len(o)}]')
            if all(isinstance(x,dict) and 'name' in x for x in o): [sm(v,d+1) for v in o]
            else:
              for v in o[:3]: print('  '*(d+1)+json.dumps(v)[:500])
    else: s=json.dumps(o);print(p+s[:600]+(f'...({len(s)})' if len(s)>600 else ''))
O=sys.argv[1];n=int(sys.argv[2])
for i,(t,b) in enumerate(openrec(n,open(O+f'/a{n-1}','rb').read())):
    fn=f'{O}/r{n}_{i}_{t.decode()}';open(fn,'wb').write(b);print('=====',fn,len(b))
    if t==b'SPEC': print(b.decode())
    else: sm(json.loads(b))
```

#### `scripts/lib.py`

```python
import json,random,hashlib,itertools,sys,zlib,math
from collections import Counter,defaultdict
def solve(rows,n):
    piv={}
    for a,y in rows:
        for c,(pa,py) in piv.items():
            if a>>c&1:a^=pa;y^=py
        if a==0:
            if y:return None
            continue
        c=a.bit_length()-1
        for k,(pa,py) in list(piv.items()):
            if pa>>c&1:piv[k]=(pa^a,py^y)
        piv[c]=(a,y)
    return sum(piv[c][1]<<c for c in piv) if len(piv)==n else None
par=lambda x:x.bit_count()&1
def affine(T,w,maxe,extra=3):
    """robust affine fit; returns list of (mask|const<<w)"""
    M=[]
    for b in range(w):
        R=[(x|1<<w,y>>b&1) for x,y in T]
        while 1:
            s=solve(random.sample(R,w+extra),w+1)
            if s is None: continue
            if sum(par(s&a)!=y for a,y in R)<=maxe: break
        M.append(s)
    return M
def affinv(M,w,c): return solve([(M[b]&((1<<w)-1),(c>>b&1)^(M[b]>>w)) for b in range(w)],w)
def load(O,n,i): return json.load(open(f'{O}/r{n}_{i}_DATA'))
def chk(s,J): h=hashlib.sha256(s.encode()).hexdigest()==J['answer_sha256'];print(repr(s)[:300],h);return h
def save(O,n,*a): open(f'{O}/a{n}','w').write('\n'.join(a))
def solvep(A,Y,p):
    """solve A X = Y mod p (Y matrix rows). returns X or None"""
    n=len(A[0]);R=[list(a)+list(y) for a,y in zip(A,Y)];r=0
    for c in range(n):
        q=next((i for i in range(r,len(R)) if R[i][c]%p),None)
        if q is None:return None
        R[r],R[q]=R[q],R[r];iv=pow(R[r][c],-1,p);R[r]=[x*iv%p for x in R[r]]
        for i in range(len(R)):
            if i!=r and R[i][c]:
                f=R[i][c];R[i]=[(x-f*y)%p for x,y in zip(R[i],R[r])]
        r+=1
    if any(any(x%p for x in row[n:]) for row in R[r:]):return None
    return [row[n:] for row in R[:n]]
def tryopen(O,n,*cands):
    """cands: list of candidate lists per answer; saves combo that opens record n+1"""
    sys.argv=['x',O]
    from rec import openrec
    for c in itertools.product(*cands):
        try: openrec(n+1,'\n'.join(c).encode())
        except Exception: continue
        save(O,n,*c);print('OPENED',c);return c
    print('NO CANDIDATE OPENED')
```

### 3.3 Per-record solvers

#### `scripts/r1.py`

```python
import sys,json,itertools,zlib
import numpy as np
O=sys.argv[1]
J=json.load(open(O+'/r1_1_DATA'))[0]['json']
rol=lambda a,b:((a<<(b%8))|(a>>(8-b%8)))&255
F={'ADD':lambda a,b:(a+b)&255,'SUB':lambda a,b:(a-b)&255,'MUL':lambda a,b:a*b&255,'XOR':lambda a,b:a^b,'ROL':rol,'MIX':lambda a,b:(3*a+5*b)&255}
def ev(e,m):
    s=[]
    for t in e:
        if isinstance(t,int): s.append(t)
        else: b=s.pop();a=s.pop();s.append(F[m[t]](a,b))
    return s[0]
r=[]
for p in itertools.permutations(F):
    m=dict(zip(J['operators'],p)); r.append((sum(ev(c['expression'],m)==c['result'] for c in J['calibration']),p))
r.sort(reverse=True);print(r[:2],len(J['calibration']))
m=dict(zip(J['operators'],r[0][1]))
b=bytes(ev(e,m) for e in J['program']);print(b,zlib.crc32(b)==J['crc32'])
a1=b.decode()+'|'+','.join(f'{k}:{m[k]}' for k in sorted(m))
d=json.load(open(O+'/r1_3_DATA'));K=d[0]['json'];R=d[1]['json']
X=np.array([t[0]+[1] for t in K['trials']]);y=np.array([t[1] for t in K['trials']])
# LAD-style robust: random subsets, c0=1
rng=np.random.default_rng(1);best=(0,)
Y=y-X[:,0];Z=X[:,1:]
for _ in range(200000):
    i=rng.choice(len(Y),9,replace=False)
    try:w=np.linalg.solve(Z[i],Y[i])
    except Exception: continue
    w=np.rint(w)
    c=int((Z@w==Y).sum())
    if c>best[0]: best=(c,w.astype(int));print(best)
    if c>=len(Y)-9:break
w=[1]+list(map(int,best[1]));k=w[:9];bias=w[9]
s=R['samples'];n=len(s)
for rot in range(n):
    h=list(R['history_oldest_first'])
    for v in s[rot:]+s[:rot]:
        x=v-bias-sum(k[j]*h[-j] for j in range(1,9))
        if not 0<=x<256:break
        h.append(x)
    else:
        msg=bytes(h[8:]);print(rot,msg,zlib.crc32(msg)==R['message_crc32'])
        if zlib.crc32(msg)==R['message_crc32']: a2=msg.decode()+'|'+','.join(map(str,w))
open(O+'/a1','w').write(a1+'\n'+a2);print(a1);print(a2)
```

#### `scripts/r2.py`

```python
import sys,json,itertools,hashlib
O=sys.argv[1]
d=json.load(open(O+'/r2_1_DATA'));T=d[0]['json']['compound_traces'];P=d[1]['json']
rol=lambda a,b:((a<<(b%8))|(a>>(8-b%8)))&255
NM=['XOR','ADD','ROL','SWAP','MIX','MUL','XORMIX']
def step(r,op,a,b):
    if op=='XOR': r[a]^=b
    elif op=='ADD': r[a]=(r[a]+b)&255
    elif op=='ROL': r[a]=rol(r[a],b)
    elif op=='SWAP': r[a],r[b]=r[b],r[a]
    elif op=='MIX': r[a]=(r[a]+r[b])&255
    elif op=='MUL': r[a]=r[a]*(b|1)&255
    else: r[a]^=r[b]
ops=sorted({i[0] for t in T for i in t['instructions']});print(ops)
big=[o for o in ops if any(i[0]==o and i[2]>=20 for t in T for i in t['instructions'])];print('imm',big)
from collections import Counter
sols=[]
for p in itertools.permutations(NM):
    m=dict(zip(ops,p))
    if any(m[o] in('SWAP','MIX','XORMIX') for o in big): continue
    cand=[set(range(20)) for _ in range(20)];ok=1
    for t in T:
        r=list(bytes.fromhex(t['before']))
        for o,a,b in t['instructions']: step(r,m[o],a,b)
        e=bytes.fromhex(t['exported_after'])
        if sorted(r)!=sorted(e): ok=0;break
        for s in range(20): cand[s]={c for c in cand[s] if r[c]==e[s]}
        if not all(cand): ok=0;break
    if ok: sols.append((m,cand));print(m,cand)
m,cand=sols[0];bus=[min(c) for c in cand];assert len(sols)==1 and sorted(bus)==list(range(20))
r=[0]*20
for s,v in enumerate(bytes.fromhex(P['exported_terminal'])): r[bus[s]]=v
for o,a,b in reversed(P['instructions']):
    k=m[o]
    if k=='ADD': r[a]=(r[a]-b)&255
    elif k=='ROL': r[a]=rol(r[a],-b%8)
    elif k=='MIX': r[a]=(r[a]-r[b])&255
    elif k=='MUL': r[a]=r[a]*pow(b|1,-1,256)&255
    else: step(r,k,a,b)
a1=bytes(r).hex()+'|'+','.join(map(str,bus))+'|'+','.join(f'{o}:{m[o]}' for o in ops)
q=json.load(open(O+'/r2_3_DATA'))[0]['json']
D={(s,o):(i,n) for s,i,o,n in q['probes']};s=0;x=''
for o in q['target']: i,s=D[s,o];x+=str(i)
print(hashlib.sha256(x.encode()).hexdigest()==q['answer_sha256'])
open(O+'/a2','w').write(a1+'\n'+x);print(a1,x)
```

#### `scripts/r3.py`

```python
import sys,json,itertools,hashlib,random
O=sys.argv[1]
d=json.load(open(O+'/r3_1_DATA'))[0]['json']
M=65535
rol=lambda a,b:((a<<(b%16))|(a>>(16-b%16)))&M
def step(r,k,a,b):
    if k==0:r[a]^=b
    elif k==1:r[a]=(r[a]+b)&M
    elif k==2:r[a]=rol(r[a],b)
    elif k==3:r[a],r[b]=r[b],r[a]
    elif k==4:r[a]=(r[a]+r[b])&M
    elif k==5:r[a]=r[a]*(2*b+1)&M
    else:r[a]^=r[b]&0xfff0
ops=sorted({i[0] for t in d['probes'] for i in t[1]});print(ops)
sol=[]
for p in itertools.permutations(range(7),len(ops)):
    m=dict(zip(ops,p))
    try:
      for b,ins,af in d['probes']:
        r=list(b)
        for o,x,y in ins: step(r,m[o],x,y)
        if r!=af: break
      else: sol.append(m)
    except IndexError: pass
print(sol);m=sol[0]
r=list(d['terminal'])
for o,a,b in reversed(d['program']):
    k=m[o]
    if k==1:r[a]=(r[a]-b)&M
    elif k==2:r[a]=rol(r[a],-b%16)
    elif k==4:r[a]=(r[a]-r[b])&M
    elif k==5:r[a]=r[a]*pow(2*b+1,-1,65536)&M
    else:step(r,k,a,b)
a1=','.join(map(str,r));print(a1,hashlib.sha256(a1.encode()).hexdigest()==d['answer_sha256'])
d=json.load(open(O+'/r3_3_DATA'))[0]['json'];w=d['width'];T=d['traces']
def solve(rows,n): # rows (mask,rhs) -> unique sol or None
    piv={}
    for a,y in rows:
        for c,(pa,py) in piv.items():
            if a>>c&1:a^=pa;y^=py
        if a==0:
            if y:return None
            continue
        c=a.bit_length()-1
        for k,(pa,py) in list(piv.items()):
            if pa>>c&1:piv[k]=(pa^a,py^y)
        piv[c]=(a,y)
    return sum(piv[c][1]<<c for c in piv) if len(piv)==n else None
random.seed(1);masks=[]
par=lambda x:x.bit_count()&1
for b in range(w):
    R=[(x|1<<w,y>>b&1) for x,y in T]
    while 1:
        s=solve(random.sample(R,w+3),w+1)
        if s is None:continue
        e=sum(par(s&a)!=y for a,y in R)
        if e<=d['max_faults_per_output_bit']:break
    masks.append(s);print(e,end=' ')
out=[]
for c in d['capture']:
    out.append(solve([(masks[b]&((1<<w)-1),(c>>b&1)^(masks[b]>>w)) for b in range(w)],w))
a2=','.join(f'{v:05x}' for v in out);print(a2)
open(O+'/a3','w').write(a1+'\n'+a2)
```

#### `scripts/r4.py`

```python
from lib import *
O=sys.argv[1]
d=load(O,4,1)[0]['json']
M=affine(d['probes'],32,17)
a1=b''.join(affinv(M,32,t).to_bytes(4,'little') for t in d['target']).decode('latin1')
print(chk(a1,d) or chk(a1.rstrip('\0 '),d)); 
d=load(O,4,3)[0]['json']
ops=sorted({i[0] for t in d['probes'] for i in t[1]});print(ops)
def fwd(r,i,m):
    o,a,b,c=i;k=m[o]
    r[a]=(r[a]+r[b])&255 if r[b]%k<r[c]%k else r[a]^r[c]
S=[]
for p in itertools.permutations([3,5,7,11],len(ops)):
    m=dict(zip(ops,p));ok=1
    for b,ins,af in d['probes']:
        r=list(b)
        for i in ins:fwd(r,i,m)
        if r!=af:ok=0;break
    if ok:S.append(m)
print(S);m=S[0];r=list(d['terminal'])
for o,a,b,c in reversed(d['program']):
    k=m[o]
    r[a]=(r[a]-r[b])&255 if r[b]%k<r[c]%k else r[a]^r[c]
a2=bytes(r).hex();chk(a2,d);save(O,4,a1,a2)
```

#### `scripts/r5.py`

```python
from lib import *
O=sys.argv[1]
d=load(O,5,1);C=d[0]['json'];K=d[1]['json']
def enc(n):
    a,b,c,e=[n>>i&1 for i in(3,2,1,0)]
    w=[0]*8;w[3],w[5],w[6],w[7]=a,b,c,e
    for p in(1,2,4): w[p]=sum(w[q] for q in range(1,8) if q&p and q!=p)&1
    return w[1:]
E_={n:enc(n) for n in range(16)}
best=[]
for s in range(7):
    r=sorted(((sum((E_[n][c]^x)==o[s] for n,o in K['training']),c,x) for c in range(7) for x in(0,1)),reverse=True);print(r[:2]);best.append(r[0])
perm=[b[1] for b in best];pol=[b[2] for b in best];assert sorted(perm)==list(range(7))
W=C['word_count'];tag={t['tag']:t['actual_plane'] for t in K['plane_tags']}
pl={tag[t]:C['bits'][i*W:(i+1)*W] for i,t in enumerate(C['planes'])}
N=[]
for w in range(W):
    v=[0]*7
    for s in range(7): v[perm[s]]=int(pl[s][w])^pol[s]
    N.append(min(range(16),key=lambda n:sum(a!=b for a,b in zip(E_[n],v))))
B=bytes(N[i]<<4|N[i+1] for i in range(0,W,2));print(B,zlib.crc32(B[:-4])==int.from_bytes(B[-4:],'big'))
a1=B[:-4].decode()+'|'+','.join(map(str,perm))+'|'+''.join(map(str,pol))
d=load(O,5,3)[0]['json'];T=d['transition_cost'];Em=d['emission_cost'];ob=d['observations'];n=len(T)
# backward DP
f=[0 if j==d['terminal'] else 1e9 for j in range(n)]; nx=[]
for o in reversed(ob[1:]):
    c=[[T[i][j]+Em[j][o]+f[j] for j in range(n)] for i in range(n)]
    nx.append([r.index(min(r)) for r in c]);f=[min(r) for r in c]
nx.reverse()
c=[T[d['start']][j]+Em[j][ob[0]]+f[j] for j in range(n)];s=c.index(min(c));P=[s]
for t in nx: s=t[s];P.append(s)
a2=f"{min(c)}|"+''.join(d['states'][s] for s in P)
print(a1);print(a2);save(O,5,a1,a2)
```

#### `scripts/r6.py`

```python
from lib import *
O=sys.argv[1]
d=load(O,6,1)[0]['json'];r=list(map(int,d['terminal']))
for i,j,c in reversed(d['operations']): r[i]-=c*r[j]**2
a1=','.join(map(str,r));chk(a1,d)
d=load(O,6,3)[0]['json'];p=d['p'];X=[x+[1] for x,_ in d['probes']];n=6
M=[]
for c in range(n):
    y=[[b[c]] for _,b in d['probes']]
    while 1:
        ix=random.sample(range(len(X)),n+1);s=solvep([X[i] for i in ix],[y[i] for i in ix],p)
        if s and sum(sum(a*b[0] for a,b in zip(X[i],s))%p!=y[i][0] for i in range(len(X)))<=5:break
    M.append([v[0] for v in s])
o=[]
for t in d['target']: o+=[v[0] for v in solvep([m[:n] for m in M],[[(t[i]-M[i][n])%p] for i in range(n)],p)]
a2=bytes(o).rstrip(b'\0').decode('latin1');chk(a2,d);save(O,6,a1,a2)
```

#### `scripts/r7.py`

```python
from lib import *
O=sys.argv[1]
d=load(O,7,1)[0]['json'];q=251;R=[]
for a in range(1,q):
  for per in range(5,11):
    C=[Counter() for _ in range(per)];z=Counter();tot=0
    for m,c in d['probes']:
        z[(c[0]-m[0])%q]+=1
        for i in range(1,len(m)): C[i%per][(c[i]-m[i]-a*c[i-1])%q]+=1;tot+=1
    R.append((tot-sum(x.most_common(1)[0][1] for x in C),per,a,[x.most_common(1)[0][0] for x in C],z.most_common(2)))
R.sort(key=lambda t:t[0]);print(R[:3])
_,per,a,k,z=R[0];t=d['target']
m=[(t[0]-z[0][0])%q]+[(t[i]-k[i%per]-a*t[i-1])%q for i in range(1,len(t))]
a1=bytes(m).decode('latin1');chk(a1,d)
d=load(O,7,3)[0]['json'];p=d['p'];n=5;by=defaultdict(list)
for l,b,e in d['probes']:by[l].append((b,e))
L={}
for l,v in sorted(by.items()):
    best=(-1,)
    for i in range(n):
      for j in range(n):
        if i==j:continue
        for (x,X),(y,Y) in itertools.combinations(v,2):
            if (x[j]-y[j])%p==0:continue
            a=((X[i]-x[i])-(Y[i]-y[i]))*pow(x[j]-y[j],-1,p)%p;b=(X[i]-x[i]-a*x[j])%p
            if not a:continue
            s=0
            for u,U in v:
                w=list(u);w[i]=(w[i]+a*w[j]+b)%p;s+=w==U
            if s>best[0]:best=(s,i,j,a,b)
    print(l,len(v),best);L[l]=best[1:]
r=list(d['terminal'])
for l in reversed(d['program']):
    i,j,a,b=L[l];r[i]=(r[i]-a*r[j]-b)%p
a2=','.join(map(str,r))
if not chk(a2,d):
    r=list(d['terminal'])
    for l in d['program']:
        i,j,a,b=L[l];r[i]=(r[i]-a*r[j]-b)%p
    a2=','.join(map(str,r));chk(a2,d)
save(O,7,a1,a2)
```

#### `scripts/r8.py`

```python
from lib import *
O=sys.argv[1]
d=load(O,8,1)[0]['json'];w=d['width'];MK=(1<<w)-1
rr=lambda x,r:((x>>r)|(x<<(w-r)))&MK if r else x
def F(x,rule):
    l=rr(x,w-1);r=rr(x,1);o=0   # cell i: left=bit i-1, right=bit i+1
    for k in range(8):
        if rule>>k&1: o|=(l if k&4 else ~l)&(x if k&2 else ~x)&(r if k&1 else ~r)
    return o&MK
sol=[]
for rule in range(256):
    rots=set(range(w))
    for c in d['calibration']:
        A,B=c['initial']
        for _ in range(c['steps']):A,B=B,A^F(B,rule)
        rots={r for r in rots if [rr(A,r),rr(B,r)]==c['exported']}
        if not rots:break
    for r in rots:sol.append((rule,r))
print(sol);C1=[]
for rule,r in sol:
    A,B=[rr(x,(w-r)%w) for x in d['exported_terminal']]
    for _ in range(d['main_steps']):A,B=B^F(A,rule),A
    C1+=[f'{rule},{q},{A},{B}' for q in(r,(w-r)%w)]
print(C1)
D=load(O,8,3);K=D[0]['json'];C=D[1]['json'];p=K['modulus']
best=max(itertools.permutations(range(6)),key=lambda q:sum([l['canonical'][i] for i in q]==l['exported'] for l in K['channel_labels']))
print(best,sum([l['canonical'][i] for i in best]==l['exported'] for l in K['channel_labels']))
def canon(e):
    v=[0]*6
    for s,i in enumerate(best):v[i]=e[s]
    return v
X=[s['stimulus']+[1] for s in K['samples']];Y=[canon(s['exported']) for s in K['samples']]
while 1:
    ix=random.sample(range(len(X)),7);s=solvep([X[i] for i in ix],[Y[i] for i in ix],p)
    if not s:continue
    bad=[i for i in range(len(X)) if [sum(X[i][k]*s[k][c] for k in range(7))%p for c in range(6)]!=Y[i]]
    if len(bad)<=K['sample_faults']:break
ids=sorted(K['samples'][i]['id'] for i in bad);print(ids)
prev=C['initial_feedback'];out=[]
for b in C['blocks']:
    y=canon(b)
    x=[v[0] for v in solvep([[s[k][c] for k in range(6)] for c in range(6)],[[(y[c]-s[6][c])%p] for c in range(6)],p)]
    out+=[(a-q)%p for a,q in zip(x,prev)];prev=y
m=''.join(C['alphabet'][i] for i in out);print(m,zlib.crc32(m.encode())==C['crc32'])
tryopen(O,8,C1,[m+'|'+','.join(ids)])
```

#### `scripts/r9.py`

```python
from lib import *
O=sys.argv[1]
d=load(O,9,1)[0]['json']
def bus(P,n):
    R=[]
    for s in range(n):
        R.append(max((Counter(x[i]^y[s] for x,y in P).most_common(1)[0][1],i,Counter(x[i]^y[s] for x,y in P).most_common(1)[0][0]) for i in range(n)))
    print(R,len(P));assert sorted(r[1] for r in R)==list(range(n));return [r[1:] for r in R]
B=bus(d['probes'],7);o=[]
for t in d['target']:
    v=[None]*7
    for s,(i,m) in enumerate(B):
        if t[s] is not None:v[i]=t[s]^m
    if None in v:
        k=v.index(None);x=0
        for q in v:x^=q or 0
        v[k]=x
    o+=v[:6]
a1=bytes(o).decode('latin1');chk(a1,d)
d=load(O,9,3)[0]['json'];B=bus(d['assembly'],4)
def dec(ph):
    v=[0]*4
    for s,(i,m) in enumerate(B):v[i]=ph[s]^m
    return v
rol=lambda a,b:((a<<b)|(a>>(8-b)))&255
def step(r,k,a,b,c,inv=0):
    if k==0:r[a]^=r[b]^r[c]
    elif k==1:r[a]=(r[a]+(r[c]-r[b] if inv else r[b]-r[c]))&255
    elif k==2:r[a]=rol(r[a],(-r[b] if inv else r[b])&7)
    else:r[a],r[b]=r[b],r[a]
ops=sorted({dec(i)[0] for t in d['traces'] for i in t[1]}|{dec(i)[0] for i in d['program']});print(ops)
S=[]
for p in itertools.permutations(range(4)):
    m=dict(zip(ops,p))
    for b,I,af in d['traces']:
        r=list(b)
        for i in I:
            o,a,x,y=dec(i);step(r,m[o],a,x,y)
        if r!=af:break
    else:S.append(m)
print(S);m=S[0];r=list(d['terminal'])
for i in reversed(d['program']):
    o,a,x,y=dec(i);step(r,m[o],a,x,y,1)
a2=bytes(r).hex();chk(a2,d);save(O,9,a1,a2)
```

#### `scripts/r10.py`

```python
from lib import *
O=sys.argv[1]
d=load(O,10,1)[0]['json'];tx=[int(c) for c in d['transmitted_bits']];N=len(tx);L=d['lanes']
pos=[i for l in range(L) for i in range(l,N,L)]  # tx index -> raw pos
miss=sorted(k for k,v in d['partial_lengths'].items() if v is None)
def book(q):
    ln=dict(d['partial_lengths']);ln.update(zip(miss,q));c=0;pl=None;B={}
    for l,ch in sorted((l,ch) for ch,l in ln.items()):
        if pl is not None:c=(c<<(l-pl))
        pl=l;B[l,c]=ch;c+=1
    print(q,sum(2.0**-l for l in ln.values()));return B
W=[[(s,l) for l in d['burst_lengths'] for s in range(a,b-l+1)] for a,b in d['burst_windows']]
C1=[]
for q in set(itertools.permutations(d['erased_length_multiset'])):
    B=book(q)
    for u in W[0]:
        for v in W[1]:
            t=tx[:]
            for s,l in(u,v):
                for i in range(s,s+l):t[i]^=1
            raw=[0]*N
            for i,p in enumerate(pos):raw[p]=t[i]
            c=l=0;o=[]
            for b in raw:
                c=c*2+b;l+=1
                if (l,c) in B:o.append(B[l,c]);c=l=0
                elif l>9:break
            if l==0 and len(o)==d['plaintext_length'] and zlib.crc32(''.join(o).encode())==d['crc32']:
                C1.append(''.join(o)+'|'+','.join(f'{s}:{l}' for s,l in(u,v))+'|'+','.join(f'{k}:{x}' for k,x in zip(miss,q)))
print(C1)
d=load(O,10,3)[0]['json'];p=d['p'];best=(0,)
for x,y in itertools.combinations(d['probes'],2):
    D=(x[0]*y[1]-x[1]*y[0])%p
    if not D:continue
    D=pow(D,-1,p);a=(x[2]*y[1]-x[1]*y[2])*D%p;b=(x[0]*y[2]-x[2]*y[0])*D%p
    best=max(best,(sum((a*s+b*i-z)%p==0 for s,i,z in d['probes']),a,b))
print(best);_,a,b=best;s=d['terminal'];ia=pow(a,-1,p)
for i in reversed(d['inputs']):s=(s-b*i)*ia%p
chk(str(s),d);tryopen(O,10,C1,[str(s)])
```

#### `scripts/r11.py`

```python
from lib import *
O=sys.argv[1]
d=load(O,11,1)[0]['json'];p=d['prime'];n=d['numerator_degree'];m=d['denominator_degree'];R=d['rows']
ev=lambda c,x:sum(a*pow(x,i,p) for i,a in enumerate(c))%p
while 1:
    q=random.sample(R,n+m+1)
    s=solvep([[pow(x,i,p) for i in range(n+1)]+[-y*pow(x,i,p)%p for i in range(m)] for x,y in q],[[y*pow(x,m,p)%p] for x,y in q],p)
    if not s:continue
    s=[v[0] for v in s];P=s[:n+1];Q=s[n+1:]+[1]
    bad=[x for x,y in R if ev(P,x)!=y*ev(Q,x)%p]
    if len(bad)<=d['faults']:break
print(len(bad));J=lambda v:','.join(map(str,v))
a1=J(P)+'|'+J(Q)+'|'+J(sorted(bad))
d=load(O,11,3)[0]['json'];p=d['modulus'];k=d['order'];T=d['traces']
while 1:
    q=random.sample(T,k);s=solvep([t[:k][::-1] for t in q],[[t[k]] for t in q],p)
    if not s:continue
    c=[v[0] for v in s]
    if sum(sum(a*b for a,b in zip(c,t[:k][::-1]))%p==t[k] for t in T)>k+10:break
def run(s,n):
    h=list(s)
    for _ in range(n):h.append(sum(a*b for a,b in zip(c,h[::-1]))%p)
    return h[k:]
print(Counter(sum(a!=b for a,b in zip(run(t[:k],7),t[k:])) for t in T))
a2=J(c)+'|'+J(run(d['terminal_seed'],d['forecast_count']))
print(a1);print(a2);save(O,11,a1,a2)
```

#### `scripts/r12.py`

```python
from lib import *
import numpy as np
O=sys.argv[1]
D=load(O,12,1);C=D[0]['json'];T=D[1]['json']['training']
masks=[];pol=[]
for ch in range(3):
    r=[]
    for m in range(1,32):
        e=n=0
        for t in T:
            h=0
            for i,b in enumerate(t['input']):
                x=h<<1|int(b);h=x&15;e+=par(x&m)!=int(t['output'][3*i+ch]);n+=1
        r+=[(e,m,0),(n-e,m,1)]
    r.sort();print(r[:2]);masks.append(r[0][1]);pol.append(r[0][2])
enc=[int(c) for c in C['encoded']];n=len(enc)//3
out=[[par(x&m)^q for m,q in zip(masks,pol)] for x in range(32)]
f=[0]+[1e9]*15;bk=[]
for i in range(n):
    z=enc[3*i:3*i+3];g=[1e9]*16;k=[0]*16
    for h in range(16):
        for b in(0,1):
            x=h<<1|b;c=f[h]+sum(u!=v for u,v in zip(out[x],z))
            if c<g[x&15]:g[x&15]=c;k[x&15]=x
    f=g;bk.append(k)
s=0;bits=[]
for k in reversed(bk):x=k[s];bits.append(x&1);s=x>>1
bits=bits[::-1][:C['payload_bytes']*8];B=int(''.join(map(str,bits)),2).to_bytes(C['payload_bytes'],'big')
print(f[0],B,zlib.crc32(B[:-4])==int.from_bytes(B[-4:],'big'))
a1=B[:-4].decode('latin1')+'|'+','.join(map(str,masks))+'|'+''.join(map(str,pol))
d=load(O,12,3)[0]['json'];imp=d['impulses'];xb=d['initial_x_bounds'];vb=d['initial_v_bounds'];db=d['divisors'];print(db,len(imp))
X0,V0,DD=[a.ravel() for a in np.meshgrid(np.arange(xb[0],xb[1]+1),np.arange(vb[0],vb[1]+1),np.arange(db[0],db[1]+1),indexing='ij')]
x=X0.copy();v=V0.copy();H=[]
for u in imp:v=v+u-np.floor_divide(x,DD);x=x+v;H.append(x.astype(np.int32))
fb=d['final_velocity_bounds'];ok=np.where((x==d['final_position'])&(v>=fb[0])&(v<=fb[1]))[0];print(len(ok))
H=np.array(H)[:,ok];tk=np.array([r['tick'] for r in d['readings']]);se=np.array([r['sensor'] for r in d['readings']]);print(tk.min(),tk.max())
C2=[]
for k in range(-4,5):
    q=tk+k;g0=(q>=0)&(q<len(imp))
    for g in d['gain_options']:
        for z in range(len(ok)):
            b=se[g0]-g*H[q[g0],z];bb,c=Counter(b.tolist()).most_common(1)[0]
            if c>=20:
                i=ok[z];bad=sorted(int(t) for t,s_,o in zip(tk,se,g0) if not o or s_-g*H[t+k,z]!=bb);print(c,k,g,bb)
                C2+=[f'{X0[i]},{V0[i]},{DD[i]},{v[i]},{kk},{g},{bb}|'+','.join(map(str,bad)) for kk in(k,k+1,k-1)]
print(C2);tryopen(O,12,[a1],C2)
```

#### `scripts/r13.py`

```python
from lib import *
O=sys.argv[1]
d=load(O,13,1)[0]['json'];p=d['p'];n=17
circ=lambda x:[[x[(i-j)%n] for j in range(n)] for i in range(n)]
ks=Counter()
for x,y in d['probes']:
    s=solvep(circ(x),[[v] for v in y],p)
    if s:ks[tuple(v[0] for v in s)]+=1
print(ks.most_common(2));k=ks.most_common(1)[0][0]
o=[]
for t in d['target']:o+=[v[0] for v in solvep(circ(k),[[v] for v in t],p)]
a1=bytes(o).rstrip(b'\0').decode('latin1');chk(a1,d)
d=load(O,13,3)[0]['json'];P=d['probes'];B=[]
for s in range(32):
    B.append(max((sum((x>>i&1)^(y>>s&1)==c for x,y in P),i,c) for i in range(32) for c in(0,1)))
print(sorted(b[0] for b in B)[:5]);assert len({b[1] for b in B})==32
a2=b''.join(sum(((t>>s&1)^c)<<i for s,(_,i,c) in enumerate(B)).to_bytes(4,'little') for t in d['target']).decode('latin1')
if not chk(a2,d):a2=a2.rstrip('\0');chk(a2,d)
save(O,13,a1,a2)
```

#### `scripts/r14.py`

```python
from lib import *
import heapq
O=sys.argv[1]
d=load(O,14,1)[0]['json'];G=d['rows']
for r in range(len(G)):
    for c in range(len(G[r])):
        if G[r][c]=='S':st=(r,c,0,0,0,0)
mv=[('D',1,0),('L',0,-1),('R',0,1),('U',-1,0)]
def nxt(s):
    r,c,K,D,B,t=s
    for m,dr,dc in mv:
        a,b=r+dr,c+dc
        if not(0<=a<len(G) and 0<=b<len(G[a])):continue
        g=G[a][b]
        if g=='#':continue
        w=3 if g=='~' else 1;k,q,z=K,D,B
        if g in 'abc':k|=1<<'abc'.index(g)
        elif g in 'ABC':
            i=1<<'ABC'.index(g)
            if not q&i:
                if not k&i:continue
                q|=i
        elif g in '1234':z^=1<<int(g)-1
        elif g=='!' and z!=15:continue
        elif g=='%' and z&5!=5:continue
        elif g=='?' and (t+w)%5 not in(0,1):continue
        elif g=='X':
            if (k,q,z)!=(7,7,15):continue
            yield m,w,'GOAL';continue
        yield m,w,(a,b,k,q,z,(t+w)%5)
    yield 'W',1,(r,c,K,D,B,(t+1)%5)
rev=defaultdict(list);seen={st};Q=[st]
while Q:
    s=Q.pop()
    for m,w,n in nxt(s):
        rev[n].append((s,w))
        if n!='GOAL' and n not in seen:seen.add(n);Q.append(n)
print(len(seen));dist={'GOAL':0};H=[(0,0,'GOAL')];ct=0
while H:
    e,_,s=heapq.heappop(H)
    if e>dist[s]:continue
    for p,w in rev[s]:
        if e+w<dist.get(p,1e9):dist[p]=e+w;ct+=1;heapq.heappush(H,(e+w,ct,p))
s=st;path=''
while s!='GOAL':
    m,w,s=min(((m,w,n) for m,w,n in nxt(s) if n in dist and dist[n]+w==dist[s]),key=lambda q:q[0])
    path+=m
a1=f'{dist[st]}|{path}';print(a1,d['time_limit'])
d=load(O,14,3)[0]['json'];N=169;kn=d['known'];kn=kn.items() if isinstance(kn,dict) else kn
R=[(1<<int(k),v) for k,v in kn]+[(sum(1<<c for c in q['cells']),q['parity']) for q in d['parities']]
s=solve(R,N);a2=''.join(str(s>>i&1) for i in range(N));print(a2,zlib.crc32(a2.encode())==d['checksum'])
save(O,14,a1,a2)
```

#### `scripts/r15.py`

```python
from lib import *
from sympy.ntheory import sqrt_mod
O=sys.argv[1]
d=load(O,15,1)[0]['json'];w,h=d['width'],d['height'];p=10007
base=[([int(i//w==r) for i in range(36)],d['row_totals'][r]) for r in range(h)]+[([int(i%w==c) for i in range(36)],d['column_totals'][c]) for c in range(w)]
M=d['measurements'];A=[(m['mask'],m['reading']) for m in M]
while 1:
    q=base+random.sample(A,26);s=solvep([a for a,_ in q],[[b%p] for _,b in q],p)
    if not s:continue
    s=[v[0] for v in s]
    if max(s)>3:continue
    bad=[m['id'] for m,(a,b) in zip(M,A) if sum(x*y for x,y in zip(a,s))!=b]
    if len(bad)<=d['faults']:break
a1=''.join(map(str,s))+'|'+','.join(sorted(bad));print(a1)
d=load(O,15,3)[0]['json'];p=d['modulus'];n=d['degree_each']
R=[(r['x'],*r['unordered_pair']) for r in d['rows'] if r.get('unordered_pair') and None not in r['unordered_pair']];print(len(R))
ev=lambda c,x:sum(a*pow(x,i,p) for i,a in enumerate(c))%p
def interp(pts,k):
    s=solvep([[pow(x,i,p) for i in range(k)] for x,_ in pts],[[y] for _,y in pts],p);return s and [v[0] for v in s]
while 1:
    s=interp([(x,(a+b)%p) for x,a,b in random.sample(R,n+1)],n+1)
    good=[r for r in R if ev(s,r[0])==(r[1]+r[2])%p]
    if len(good)>=len(R)-d['bad_pairs']:break
print(len(good));q=interp([(x,a*b%p) for x,a,b in good],2*n+1);assert q
D=[-4*c%p for c in q]
for i in range(n+1):
    for j in range(n+1):D[i+j]=(D[i+j]+s[i]*s[j])%p
r=[0]*(n+1);r[n]=sqrt_mod(D[2*n],p)
for k in range(n-1,-1,-1):
    t=D[n+k]-sum(r[i]*r[n+k-i] for i in range(k+1,n));r[k]=t*pow(2*r[n],-1,p)%p
i2=pow(2,-1,p);f=[(a+b)*i2%p for a,b in zip(s,r)];g=[(a-b)*i2%p for a,b in zip(s,r)]
print(sum({ev(f,x),ev(g,x)}=={a,b} for x,a,b in R))
bad=sorted(x for x,a,b in R if sorted((ev(f,x),ev(g,x)))!=sorted((a,b)))
J=lambda v:','.join(map(str,v));f,g=sorted((f,g));a2=J(f)+'|'+J(g)+'|'+J(bad);print(a2);save(O,15,a1,a2)
```

#### `scripts/r16.py`

```python
from lib import *
O=sys.argv[1]
d=load(O,16,1)[0]['json']
mons=[0]+[1<<i for i in range(8)]+[1<<i|1<<j for i in range(8) for j in range(i)]
row=lambda x:sum(1<<k for k,m in enumerate(mons) if x&m==m)
F=[]
for b in range(8):
    R=[(row(x),y>>b&1) for x,y in d['examples']]
    while 1:
        s=solve(random.sample(R,44),37)
        if s is None:continue
        e=sum(par(s&a)!=y for a,y in R)
        if e<30:break
    print(e,end=' ');F.append(s)
P=[sum(par(F[b]&row(x))<<b for b in range(8)) for x in range(256)];print(sorted(P)==list(range(256)))
m=bytes(P.index(c) for c in d['ciphertext']);print(m,zlib.crc32(m)==d['crc32'])
a1=m.decode()+'|'+bytes(P).hex()
d=load(O,16,3)[0]['json'];p=d['p'];by=defaultdict(list)
for l,x,y in d['probes']:by[l].append((x,y))
L={}
for l,v in by.items():
    b=(0,)
    for (x,X),(y,Y) in itertools.combinations(v,2):
        if x==y:continue
        a=(X-Y)*pow(x-y,-1,p)%p;c=(X-a*x)%p;b=max(b,(sum((a*u+c-w)%p==0 for u,w in v),a,c))
    print(l,len(v),b);L[l]=b[1:]
for pr in(d['program'][::-1],d['program']):
    s=d['terminal']
    for l in pr:s=(s-L[l][1])*pow(L[l][0],-1,p)%p
    if chk(str(s),d):break
save(O,16,a1,str(s))
```

#### `scripts/r17.py`

```python
from lib import *
O=sys.argv[1]
def gm(a,b):
    r=0
    while b:
        if b&1:r^=a
        a<<=1
        if a&256:a^=0x11b
        b>>=1
    return r
MT=[[gm(a,b) for b in range(256)] for a in range(256)];INV=[0]+[MT[a].index(1) for a in range(1,256)]
def sg(A,Y):
    n=len(A[0]);R=[list(a)+[y] for a,y in zip(A,Y)]
    for c in range(n):
        q=next((i for i in range(c,len(R)) if R[i][c]),None)
        if q is None:return None
        R[c],R[q]=R[q],R[c];v=INV[R[c][c]];R[c]=[MT[v][x] for x in R[c]]
        for i in range(len(R)):
            if i!=c and R[i][c]:f=R[i][c];R[i]=[x^MT[f][y] for x,y in zip(R[i],R[c])]
    return [R[i][n] for i in range(n)]
def dot(a,b):
    r=0
    for x,y in zip(a,b):r^=MT[x][y]
    return r
d=load(O,17,1)[0]['json'];M=[]
for c in range(7):
    while 1:
        q=random.sample(d['probes'],8);s=sg([x+[1] for x,_ in q],[y[c] for _,y in q])
        if s and sum(dot(x+[1],s)!=y[c] for x,y in d['probes'])<=11:break
    M.append(s)
o=[]
for t in d['target']:o+=sg([m[:7] for m in M],[t[i]^M[i][7] for i in range(7)])
a1=bytes(o).rstrip(b'\0').decode('latin1');chk(a1,d)
d=load(O,17,3)[0]['json'];p=d['modulus'];N=d['nodes'];w={}
for r in d['readings']:w[r['a'],r['b']]=r['delta'];w[r['b'],r['a']]=-r['delta']%p
a0,v0=d['anchor'];ph={n:v0 if n==a0 else (v0+Counter((w[a0,k]+w[k,n])%p if k!=a0 else w[a0,n] for k in N if k!=n).most_common(1)[0][0])%p for n in N}
bad=sorted(r['id'] for r in d['readings'] if (ph[r['b']]-ph[r['a']]-r['delta'])%p);print(len(bad),d['faults'])
save(O,17,a1,','.join(str(ph[n]) for n in N)+'|'+','.join(bad))
```

#### `scripts/r18a.py`

```python
from lib import *
import numpy as np,base64,io,wave
O=sys.argv[1]
d=load(O,18,1)[0]['json'];p=d['p'];A=[];Y=[]
for xs,ys in d['probes']:
    k=1;c=0  # S_i = k*S + c
    for x,y in zip(xs,ys):
        A.append([x,1,k]);Y.append([(y-c)%p]);k=3*k%p;c=(3*c+5*x+y)%p
s=solvep(A,Y,p);print(s);a,b,S=[v[0] for v in s];o=[]
for y in d['target']:x=(y-b-S)*pow(a,-1,p)%p;o.append(x);S=(3*S+5*x+y)%p
a1=bytes(o).decode('latin1');chk(a1,d);open(O+'/a18_1','w').write(a1)
D=load(O,18,3);c=D[1]['json']
def wav(x):
    w=wave.open(io.BytesIO(base64.b64decode(x['base64'])));print(w.getparams());return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)
R=wav(D[0]);T=wav(D[2]);n=len(T)//32;f=n/c['nominal_training_samples'];print(n,f)
F=np.array(c['nominal_frequency_candidates'])
def E(seg):
    t=np.arange(len(seg));return np.abs(np.exp(-2j*np.pi*np.outer(F/f/8000,t))@(seg*np.hanning(len(seg))))/len(seg)
cb={}
for i,s in enumerate(c['training_symbols']):
    e=E(T[i*n:(i+1)*n]);q=np.argsort(-e);cb[s]=tuple(sorted(int(F[j]) for j in q[:2]));print(s,cb[s],np.round(e[q[:4]]))
print(len(set(cb.values())),len(cb))
np.savez(O+'/w18.npz',R=R,f=f);json.dump(cb,open(O+'/cb18.json','w'))
r=np.abs(R).reshape(-1)[:len(R)//50*50].reshape(-1,50).mean(1);print(np.round(r[:30]),np.round(r[-30:]))
```

#### `scripts/r18b.py`

```python
from lib import *
import numpy as np
O=sys.argv[1];c=load(O,18,3)[1]['json'];z=np.load(O+'/w18.npz');R=z['R'];f=float(z['f']);cb=json.load(open(O+'/cb18.json'))
nz=np.nonzero(R)[0];s0,e0=nz[0],nz[-1]+1;L=e0-s0;print(s0,e0,L)
F=np.array(c['nominal_frequency_candidates']);ix={v:i for i,v in enumerate(F)};al=c['alphabet'];K=len(c['sync'])+c['payload_symbols']+7
cum=np.concatenate([np.zeros((len(F),1)),np.cumsum(R*np.exp(-2j*np.pi*np.outer(F/f/8000,np.arange(len(R)))),1)],1)
res=[]
for sgn in(1,-1):
  for dl in c['actual_duration_delta_candidates']:
    for st in range(s0-4,s0+2):
      for tot in range(L-2,L+8):
        A=(tot-(K//2)*sgn*dl)/K
        if A!=int(A):continue
        A=int(A);b=st+np.concatenate([[0],np.cumsum([A if i%2==0 else A+sgn*dl for i in range(K)])])
        if b[-1]>len(R):continue
        e=np.abs(cum[:,b[1:]]-cum[:,b[:-1]])/np.diff(b)
        sc=np.array([e[ix[cb[a][0]]]+e[ix[cb[a][1]]] for a in al]);q=sc.argmax(0);m=''.join(al[i] for i in q)
        res.append((sc.max(0).sum(),sgn*dl,A,st,m))
res.sort(reverse=True)
for r in res[:4]:print(r)
C=[]
for r in res[:40]:
    m=r[4];x=0
    if not m.startswith(c['sync']):continue
    for ch in m[70:]:x=x*32+al.index(ch)
    if x==zlib.crc32(m[6:70].encode()):C.append(m[6:70]);print('CRC OK',r[1:4],m[6:70]);break
a2=C[0]+'|'+','.join(f'{cb[a][0]}/{cb[a][1]}' for a in al);save(O,18,open(O+'/a18_1').read(),a2)
```

#### `scripts/r19.py`

```python
from lib import *
O=sys.argv[1]
d=load(O,19,1)[0]['json'];N=d['nodes'];n=len(N);cal=d['label_calibration'];T=d['probe_tests'];p=10007
bus=[max(range(n),key=lambda i:sum(a[i]==b[s] for a,b in cal)) for s in range(n)];print([sum(a[i]==b[s] for a,b in cal) for s,i in enumerate(bus)],len(cal));assert len(set(bus))==n
adj=[None]*n
for s in range(n):
    while 1:
        q=random.sample(T,n);r=solvep([t['probe'] for t in q],[[t['measured'][s]%p] for t in q],p)
        if not r:continue
        r=[v[0] for v in r]
        if max(r)<=1:break
    print(sum(sum(a*b for a,b in zip(r,t['probe']))!=t['measured'][s] for t in T),end=' ')
    adj[bus[s]]=r
assert all(adj[i][j]==adj[j][i] for i in range(n) for j in range(n)) and not any(adj[i][i] for i in range(n))
a1=','.join(f'{N[i]}>{N[j]}' for i in range(n) for j in range(i+1,n) if adj[i][j])+'|'+','.join(map(str,bus));print(a1)
D=load(O,19,3);c=D[0]['json'];q=D[1]['json'];Q=c['states'];I=c['input_symbols'];out={};ln=Counter()
for t in c['traces']:
    k=(t['start'],t['inputs'][0]);assert out.setdefault(k,t['outputs'][0])==t['outputs'][0];ln[len(t['inputs'])]+=1
print(ln,len(out))
sc={(s,a):Counter() for s in Q for a in I}
for t in c['traces']:
    s,i,o=t['start'],t['inputs'],t['outputs']
    if len(i)==1:sc[s,i[0]][t['end']]+=1000
    else:
        for u in Q:sc[s,i[0]][u]+=out[u,i[1]]==o[1]
nx={k:v.most_common(1)[0][0] for k,v in sc.items()}
def run(t,nx):
    s=t['start'];o=[]
    for a in t['inputs']:o.append(out[s,a]);s=nx[s,a]
    return s==t['end'],sum(x!=y for x,y in zip(o,t['outputs']))
def tot(nx):return sum((not r[0])+min(r[1],1)*.01 for r in(run(t,nx) for t in c['traces']))
cur=tot(nx);print(cur)
imp=1
while imp:
    imp=0
    for k in nx:
        for u in Q:
            m=dict(nx);m[k]=u;v=tot(m)
            if v<cur:nx,cur,imp=m,v,1
print(cur,Counter(run(t,nx) for t in c['traces']))
s=q['initial'];x=''
for o in q['encoded']:
    a=next(a for a in I if out[s,a]==o);x+=a;s=nx[s,a]
print(x,s==q['terminal'],zlib.crc32(x.encode())==q['crc32'])
tab='\n'.join(f'{s},{a},{out[s,a]},{nx[s,a]}' for s in Q for a in I)
save(O,19,a1,x+'|'+hashlib.sha256(tab.encode()).hexdigest())
```

#### `scripts/r20.py`

```python
from lib import *
from sympy import primerange
from sympy.ntheory import sqrt_mod
import base64
O=sys.argv[1]
D=load(O,20,1);K=D[0]['json'];C=D[1]['json']
r=sorted(((sum((a*b+c-z)%p==0 for a,b,c,z in K['register_tests']),p) for p in primerange(*K['prime_interval'])),reverse=True);print(r[:2]);p=r[0][1]
b=(0,)
for (x,X),(y,Y) in itertools.combinations(K['tag_calibration'],2):
    a=(X-Y)*pow(x-y,-1,p)%p;c=(X-a*x)%p;b=max(b,(sum((a*u+c-w)%p==0 for u,w in K['tag_calibration']),a,c))
print(b);_,ga,bi=b;n=C['degree']
R=[((t['tag']-bi)*pow(ga,-1,p)%p,*t['pair']) for t in C['rows']]
ev=lambda c,x:sum(a*pow(x,i,p) for i,a in enumerate(c))%p
def interp(pts,k):
    s=solvep([[pow(x,i,p) for i in range(k)] for x,_ in pts],[[y] for _,y in pts],p);return s and [v[0] for v in s]
while 1:
    s=interp([(x,(a+b)%p) for x,a,b in random.sample(R,n+1)],n+1)
    good=s and [r for r in R if ev(s,r[0])==(r[1]+r[2])%p]
    if good and len(good)>=len(R)-C['corrupted_pairs']:break
q=interp([(x,a*b%p) for x,a,b in good],2*n+1);assert q
E=[-4*c%p for c in q]
for i in range(n+1):
    for j in range(n+1):E[i+j]=(E[i+j]+s[i]*s[j])%p
r=[0]*(n+1);r[n]=sqrt_mod(E[2*n],p)
for k in range(n-1,-1,-1):r[k]=(E[n+k]-sum(r[i]*r[n+k-i] for i in range(k+1,n)))*pow(2*r[n],-1,p)%p
i2=pow(2,-1,p);f,g=sorted(([(a+b)*i2%p for a,b in zip(s,r)],[(a-b)*i2%p for a,b in zip(s,r)]))
bad=sorted(x for x,a,b in R if sorted((ev(f,x),ev(g,x)))!=sorted((a,b)));print(len(bad))
J=lambda v:','.join(map(str,v));a1=f'{p},{ga},{bi}|'+J(f)+'|'+J(g)+'|'+J(bad)
D=load(O,20,3);fx=[(t['logical'],bytes.fromhex(t['packed'])) for t in D[0]['json']['fixtures']]
B=[]
for s in range(3):
    m=max((Counter(l[i]^k[s] for l,k in fx).most_common(1)[0][::-1]+(i,) for i in range(3)),key=lambda z:z[0]);B.append((m[2],m[1]))
print(B,m)
def dec(st):
    o=[]
    for i in range(0,len(st),3):
        v=[0]*3
        for s,(f_,m) in enumerate(B):v[f_]=st[i+s]^m
        o.append(v)
    return o
rol=lambda a,b:((a<<(b%8))|(a>>(8-b%8)))&255
NM=['XOR','ADD','ROL','SWAP','MIX','MUL','XORMIX']
def step(r,op,a,b):
    if op=='XOR': r[a]^=b
    elif op=='ADD': r[a]=(r[a]+b)&255
    elif op=='ROL': r[a]=rol(r[a],b)
    elif op=='SWAP': r[a],r[b]=r[b],r[a]
    elif op=='MIX': r[a]=(r[a]+r[b])&255
    elif op=='MUL': r[a]=r[a]*(b|1)&255
    else: r[a]^=r[b]
W=D[1]['json'];n=W['registers'];T=[(bytes.fromhex(t['before']),dec(bytes.fromhex(t['packed_stream'])),bytes.fromhex(t['exported_after'])) for t in W['traces']]
ops=sorted({i[0] for t in T for i in t[1]});print(ops);sols=[]
for pm in itertools.permutations(NM):
    m=dict(zip(ops,pm));cand=[set(range(n)) for _ in range(n)]
    try:
        for x,I,e in T:
            r=list(x)
            for o,a,b in I:step(r,m[o],a,b)
            if sorted(r)!=sorted(e):break
            cand=[{c for c in cand[s] if r[c]==e[s]} for s in range(n)]
        else:
            if all(cand):sols.append((m,cand))
    except IndexError:pass
print(sols);m,cand=sols[0];bus=[min(c) for c in cand];assert len(set(bus))==n
r=[0]*n
for s,v in enumerate(bytes.fromhex(D[3]['json']['exported'])):r[bus[s]]=v
prog=base64.b64decode(D[2]['base64']);print(len(prog)%3)
for o,a,b in reversed(dec(prog)):
    k=m[o]
    if k=='ADD': r[a]=(r[a]-b)&255
    elif k=='ROL': r[a]=rol(r[a],-b%8)
    elif k=='MIX': r[a]=(r[a]-r[b])&255
    elif k=='MUL': r[a]=r[a]*pow(b|1,-1,256)&255
    else: step(r,k,a,b)
a2='|'.join([bytes(r).hex(),J([b[0] for b in B]),J([b[1] for b in B]),J(bus),','.join(f'{o}:{m[o]}' for o in ops)])
print(a1);print(a2);save(O,20,a1,a2)
```

### 3.4 Driver

## 4. Flag Discovery & Verification

The last step (`r20.py` followed by an inline decrypt of record 21) printed (verbatim):

```
65543,63958,50940|58484,43587,45242,63328,23213,41805,30025,13959,7313|62765,11435,61905,27085,49921,60672,50251,61642,44930|7790,19307,30324,39027,53066,60404,60742,63900
ea90b8c3df15076cda87fbff7b305f9d|0,1,2|86,6,48|6,4,8,12,7,1,3,5,9,10,15,2,13,14,0,11|70:ADD,96:ROL,128:XORMIX,146:MIX,194:MUL,209:SWAP,219:XOR
44 b'x\xdas\x8a\x0cp\x0c\x0e\x8ew\x0eq\xab6\xcf0\x8e/(\xcd15\x8e/2N+55N\x8977\x88O14\xae\x05\x00\xd6v\x0b\x89'
b'BYPASS_CTF{7h3_pul53_r3fu53d_70_d13}'
```

(The two long lines are the canonical answers of record 20: `prime,gain,bias | f | g | bad x`, and `initial registers | field order | masks | export bus | opcode map`; the 44-byte string is the ciphertext of record 21, the last line the zlib-inflated plaintext.)

Why this is trustworthy and not a lucky guess: record 21 only inflates to valid zlib data if the SHAKE-256 key (= the exact canonical answers of both puzzles of record 20, which are in turn needed to open every earlier record) is right, and the output is a well-formed flag string.
Further checks along the way: layer-1 SHA-256 `True`, dispatch CRC32 `True`, every record opened with a valid `FWR3` magic, and per-puzzle CRC32/SHA-256 checks printed `True` throughout. Leetspeak: "the pulse refused to die". The flag was **not** submitted to the CTF platform.
A full re-run on the original `Saint_Marys_Circuit.vcd` reproduced this exact final line.

## 5. Disconnects / Dead Ends

* **First decode attempt failed with `zlib.error: incorrect header check`** even though every training word matched, all indices 0..11 were present and the token looked plausible. We first assumed a key-derivation misreading and wrote `var.py` (kept as `scripts/dead_end_var.py`), a brute force over token variants
  (raw / delta / cumulative-XOR / module-reversed / byte-reversed / interleaved / bit-reversed) x (hex, HEX, raw bytes, newline) x (SHA-256 key vs direct key) x (nonce as bytes vs hex) x (counter big/little endian, start 0/1), looking for a zlib `0x78` header. **No hit.** The real cause was a plain regex bug: `re.search(r'SEALED9 (.*?)\$end', raw)` matched the *words* "SEALED9 followed by base64 ciphertext" inside the CONFIG9 `archive_comment` (only 63 characters long before the next `$end`) instead of the real blob (a single 565,353-character line). The diagnostics (`63 'ertext","title":"Saint Mary\'s Circuit"} '`) exposed it; anchoring the pattern to `comment SEALED9 (` fixed it and the SHA-256 then matched (`True`). Lesson: the decoder was right the whole time, the loader was wrong.
* **Tooling gaps:** `scipy` and `z3` were missing; no `z3`/`minisat`/`cadical` binaries either. A `uv` venv with numpy/sympy/ortools/pysat was built and the rest was written as hand-rolled modular linear algebra (`solvep`, GF(2) `solve`, `affine`).
* **Ambiguity resolved by the oracle, not by reasoning:** several records have two or three equally consistent answers (record 8A: rotation `r` vs `w-r`, giving `204,12,...` vs `204,35,...`; record 10A enumerates every permutation of the erased code lengths and burst placements but only one survives the CRC; record 12B: clock shift `k` vs `k+-1`). Rather than guess, `lib.tryopen` attempts to open the next record with each candidate; only the correct one inflates (`OPENED (...)`). Record 8 picked `204,35,...` and record 12 picked `-84,-3,12,-187,3,2,-335|...`.
* **Rewrites mid-chain:** `r1.py` RANSAC for the FIR kernel first reported only 2 and then 32 matching readings before converging; `r14.py` needed a `sed` edit of its path-extraction tie-break (min over `(move, weight, node)` tuples -> `key=lambda q: q[0]`, so lexicographic move order is the tie-break); `r7.py` and `r16.py` try both forward and backward application of the program until the SHA-256 check passes; `r2.py` filters opcode maps to those where immediates cannot be register operands.
* **Record 18B (audio) took two passes:** `r18a.py` measured the tone codebook from the training WAV (clock factor `0.975` from the training length, 624 samples per symbol; 32 distinct frequency pairs found for the 32 symbols) and `r18b.py` then searched the start offset, alternating symbol length (`A`, `A+-delta`) and total length to decode the main WAV; the CRC base-32 check passed for start 265 / delta 78 / base 624.
