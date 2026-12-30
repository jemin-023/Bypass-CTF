# Jackson Gatekeeper

**Category:** Reverse Engineering · **Points:** 100

## Challenge Overview

`Jackson_Gatekeeper.bin` (223,083 bytes):
- `JGATE4\0` magic, then a uint32 LE JSON length (215,872), then a JSON document, then 7,200 bytes of program code.
- JSON keys: `possible_operations` (16 stack-VM ops: PUSH LOAD SAVE ADD SUB XOR AND OR ROT DUP SWAP DROP MUL NEG SELECT JNZ), `rule`, `token`, `modules` (5 modules, each with 80 single-instruction calibration examples `before/after [stack,registers,pc]` and 4 programs of 120 words), and `notebook`: 21 sealed pages plus a salt.
- Instruction word: opcode uint8 then argument uint16 LE. Each module has its own unknown opcode permutation ("examples of the controller interpreting unfamiliar instructions").
- Notebook rule: key_n = SHA256(prev_answer || salt); keystream = HMAC-SHA256(key_n, uint16be(n)||uint32be(ctr)) for ctr = 0,1,...; XOR with the base64 body, zlib-inflate, then check the page's SHA-256. The first prev_answer is the VM "native token". Each later note is a puzzle whose exact canonical answer opens the next note. Note 21 holds the flag.

## Initial Insight

Each module's opcode numbers are an unknown permutation, but the calibration examples show what every instruction does, so the permutation can be inferred.

## Approach

1. Infer the opcodes and run the 20 programs to get the native token.
2. Solve notes 1 to 20 in order. Note 21 holds the flag.

## Key Derivation & Decryption

1. **Opcode inference (stage 0).** For each module, test every calibration example against all 16 ops. Each module came out as a clean bijection of 16 opcodes with no ambiguity (`vm.infer`).
2. **Run the 20 programs** (module order, then program order) from their given initial stack and registers until PC = 120. All halt in 110 to 112 steps. Token = SHA-256 of the compact JSON of the 20 terminal triples: `36a03859e1ba7760...6e21`. This opens note 1, which is the evidence that the token is correct.
3. **Notes 1 to 20.** Each is a JSON puzzle (description + evidence). Solvers are in `notes/nNN.py`. Every answer is checked automatically, because only the exact answer opens the next page (zlib + SHA-256). Several notes also include their own `answer_sha256` or CRC32.
   1. 20-register byte VM with 7 unknown opcodes and an unknown export permutation: brute-force 7! opcode maps against compound traces, derive the permutation by intersecting candidates, then run the program in reverse.
   2. Mealy machine (11 states x 4 inputs): outputs come from trusted first emissions. Next-states come from a DFS that ignores the possibly wrong second emissions. Decode the recording; CRC32 checks.
   3. As note 1, plus an instruction packing step: field order and XOR masks found by majority vote over the assembler fixtures (exactly 4 faulty, as stated).
   4. 6x6 grid with cells 0 to 3, 60 projections, 7 wrong: random-subset least squares, keep the integer solution that violates exactly 7.
   5. Graph recovery: export permutation by majority over label calibrations, then each adjacency row by robust 0/1 solve against the probes (at most 6 bad readings per channel). The result is symmetric, which confirms it.
   6. 8-bit permutation with quadratic ANF: per output bit, GF(2) solve over 37 monomials with random subsets. Check it is a bijection, invert the ciphertext; CRC32 checks.
   7. Postfix calculator: 6! operator maps; exactly one has at most 5 mismatches; CRC32 checks.
   8. Min-cost 4-colouring (21 vertices): branch and bound in lexicographic DFS order.
   9. Full Mealy table given: decode the output stream back to inputs.
   10. Affine update over F65537: (a,b) by pairwise consensus, then run backwards.
   11. Exact integer square-add operations: run backwards.
   12. 32-bit bit permutation + XOR mask: per-bit best-agreement source, then invert.
   13. Per-letter affine maps over F65537: fit by consensus, then invert the program.
   14. 16-bit 12-register VM with 7 unknown opcodes: 7! brute force, then reverse 2,400 instructions.
   15. Conditional add/xor with an unknown opcode-to-modulus map: brute force, then reverse.
   16. Fixed-point mechanics: run backwards from the trusted final position over all (d, final v); pick (k, gain, bias) where at least 25 of 31 readings agree. One unique candidate.
   17. Two-model regression: B permutation by majority vote; gain/bias by search (at most 5 faults). Fit candidate models from A by random 9-row exact solves. The genuine model is the one that rejects exactly 25 A rows and 37 B rows. (The majority model of A is the decoy.)
   18. Reversible second-order cellular automaton: the calibration allows 4 conventions (neighbour orientation x rotation direction), which give rules 80/10 and rotation 2/45. All give the same initial rows. Only `80,2,...` opens note 19, so the file itself settles the convention.
   19. Weighted CKY parse with lexicographic tie-break. The leaf serialisation is ambiguous; only `A(<terminal>)` opens note 20.
   20. 4-byte packed VM (field order and masks from assembler rows with 7 faulty), 4! op maps, reverse the program; `answer_sha256` matches.
4. Note 21 plaintext (SHA-256 verified) = the flag.

## Decryption Script

The scripts are the team's saved solving files, copied unchanged. Paths such as `/home/...` are the ones used while solving.

- [`chain.py`](chain.py)
- [`inspect_note.py`](inspect_note.py)
- [`notes/gf2.py`](notes/gf2.py)
- [`notes/n01.py`](notes/n01.py)
- [`notes/n02.py`](notes/n02.py)
- [`notes/n03.py`](notes/n03.py)
- [`notes/n04.py`](notes/n04.py)
- [`notes/n05.py`](notes/n05.py)
- [`notes/n06.py`](notes/n06.py)
- [`notes/n07.py`](notes/n07.py)
- [`notes/n08.py`](notes/n08.py)
- [`notes/n09.py`](notes/n09.py)
- [`notes/n10.py`](notes/n10.py)
- [`notes/n11.py`](notes/n11.py)
- [`notes/n12.py`](notes/n12.py)
- [`notes/n13.py`](notes/n13.py)
- [`notes/n14.py`](notes/n14.py)
- [`notes/n15.py`](notes/n15.py)
- [`notes/n16.py`](notes/n16.py)
- [`notes/n17.py`](notes/n17.py)
- [`notes/n18.py`](notes/n18.py)
- [`notes/n19.py`](notes/n19.py)
- [`notes/n20.py`](notes/n20.py)
- [`solve.py`](solve.py)
- [`vm.py`](vm.py)

**Opcode inference** (from `vm.py`)

```python
def infer(o):
    ops=list(o['possible_operations'])
    maps=[]
    for m in o['modules']:
        cand={}
        for c in m['calibration']:
            opc,arg=c['word']; b=c['before']; a=c['after']
            ok=set()
            for op in ops:
                try:
                    r=step(op,arg,*b)
                except Exception: continue
                if [r[0],r[1],r[2]]==a: ok.add(op)
            cand[opc]=cand.get(opc,set(ops))&ok
        maps.append(cand)
    return maps
```

**The chain driver** (from `chain.py`)

```python
def main(path, upto=21, save=None):
    o,p=vm.load(path); out,_=vm.run_all(o,p); prev=vm.token(out)
    nb=o['notebook']
    for n in range(1,22):
        pt=vm.open_note(nb,n,prev)
        if pt is None: print(f'note {n}: failed to open with answer {prev!r}'); return None
        if save:
            os.makedirs(save,exist_ok=True); open(os.path.join(save,f'note{n:02d}.txt'),'wb').write(pt)
        if n==21 or n>upto: return pt
        j=json.loads(pt)
        mod=importlib.import_module(f'notes.n{n:02d}')
        ans=mod.solve(j)
        if isinstance(ans,list):  # several readings of the spec: keep the one that opens the next sealed note
            ok=[a for a in ans if vm.open_note(nb,n+1,a) is not None]
            print(f'note {n}: {len(ans)} candidate answers, {len(ok)} open note {n+1}: {ok}', file=sys.stderr)
            assert len(ok)==1
            ans=ok[0]
        prev=ans
        print(f'note {n}: answer {prev[:120]}', file=sys.stderr)
```

## Result

It prints the flag in about 3 s:

```
cd jackson
python3 -I solve.py Jackson_Gatekeeper.bin
```

### Dead ends and notes

- No z3 or scipy is installed, so randomized exact or robust linear solves (numpy) and small brute-force searches were used instead. All were fast and well under the memory cap.
- Notes 18 and 19 have specification wording that allows more than one serialisation. The solver lists every reading and keeps only the one whose answer decrypts the next sealed page. Nothing was guessed by plausibility.
- The flag cannot be a decoy: it is the final page, and it only decrypts after all 21 links are correct, each confirmed by SHA-256.

## Flag

`BYPASS_CTF{7h3_l47ch_k3p7_175_pr0m153}`
