# Salt Lake Cipher

**Category:** Cryptography · **Points:** 150

## Challenge Overview

`Salt_Lake_Cipher.json` (133 KB) has three layers: 44 chained puzzle pages, an instrument ("FC9") inside a sealed archive, and 19 archive entries. The last entry is the flag.

## Initial Insight

Every stage can be checked against data in the file: SHA-256 digests on each page and on the archive, CRC32 on the dispatch and many messages, and `answer_sha256` on most cryptograms. The flag has no hash of its own, but its entry only decrypts if all 18 folios before it were answered correctly.

## Approach

`Salt_Lake_Cipher.json` (133 KB) has three layers.

1. **44 chained pages.** Puzzle A01 is in the clear. Each later page is decrypted with key = SHA-256 of the previous answer as compact canonical JSON, and an HMAC-SHA256(key, nonce‖ctr) keystream. Each page carries a SHA-256 of its plaintext, so a wrong answer format is caught immediately; the solver tries format variants and keeps the one that verifies. Page 45 is an ASCII token. SHA-256(token) unseals `sealed_archive` (zlib, SHA-256 checked) into a second JSON ("FC9").
2. **FC9 instrument → dispatch string.**
3. **19 archive entries.** Each is XORed with SHAKE256("AC"‖seq u32be‖previous) and then zlib-inflated. "previous" is the recovered dispatch for entry 1, and after that the canonical answers of the previous folio joined by LF. Entries 1–18 are folios of 2 cryptograms each. Entry 19 is the flag.

The layers are solved in order.

### Layer 1: puzzles A01–A44

All arithmetic is modular linear algebra and polynomial work, implemented in `lib.py`:
- **Common conjugator** (A01): nullspace of SA = BS over 5-of-7 subsets.
- **Relabeling** (A02): propagate Q[S[x]] = S[P[x]].
- **Polynomial composition** (A03): Berlekamp–Welch, then h from the top coefficients of F, then g by linear solve.
- **Hermite data with 3 bad rows** (A04): solve with every choice of 3 rows dropped.
- **Traces to eigenvalues** (A05): Newton's identities, then roots.
- **Square roots + CRT** (A06).
- **Discrete logs** (A07, A22): baby-step giant-step.
- **Sylvester equations** (A08, A40).
- **Möbius maps** (A09).
- **EC scalar table** (A10).
- **gcd** (A11).
- **Subspace intersection** (A12).
- **Determinant lemma** (A13).
- **F_p² interpolation** (A14).
- **Quotient ring** (A15).
- **Rational function** (A16).
- **Homography** (A17).
- **Series reversion** (A18).
- **Matrix square root by Lagrange** (A19).
- **Turnpike** (A20).
- **Monomial conjugator** (A29): searched over permutations, because the centralizer here is 7-dimensional.
- **Power-series Newton lifts** (A25, A37).
- …and the rest are similar.

The answer for A28 had to be a 2-D matrix rather than a flat row-major list; the digest showed which.

## Key Derivation & Decryption

### Layer 2: FC9

- **Modulus.** The bench rows "a,b,(ab+c) mod p" are satisfied by p = 65539 for exactly 15 of 18 rows (3 decoys). Brute force over GF(2^16) polynomials and over other primes found nothing better.
- **Calibration.** Per stream, 12 of the 13 calibration rows lie on a line `tag = α·x + β`, and 11–12 rows lie on a line `export = γ·y + δ`. These are affine relabelings.
- **Samples.** Mapping each sample back gives x, S = F+G and P = F·G. Berlekamp–Welch decodes S (degree 9) and P (degree 18); both report the same 7 bad samples per stream.
- **F and G.** F, G = (S ± √(S²−4P))/2, using a power-series square root.
- **Dispatch.** The coefficients are u16be words. In the order G0, F0, F1, G1 they form `length(57) | data | crc32 | padding`. The CRC verifies, and the data is `DISPATCH-7273EA76C863A0149C0EB719A07BD38D95FB37F7FB16FD30`.

### Layer 3: 18 folios

There are 36 cryptograms. Each answer was checked by its `answer_sha256` where one exists, and otherwise by whether it opens the next entry.

- **Affine/linear maps:**
  - Over F257, robust to errors (Composite Register).
  - Over GF(2) with bit-packed random information sets (Binary Lattice, Parity-Coupled Permutation).
  - Bit permutation with an XOR mask (Rotated Bit Bus).
  - Mod 2^16, eliminating with unit pivots only (Composite Ring Cipher).
  - Over F31 with a permuted export bus and chaining (Prism Matrix).
- **Coding:**
  - Hamming(7,4) with a learned bit permutation and polarities (Sheared Codebook).
  - Canonical Huffman with 4 lost code lengths, 2 bit bursts and 4-lane interleaving (Broken Telegraph; brute force checked by CRC).
  - Convolutional code: masks learned from training, then Viterbi decoding (Trellis Echo).
  - Arithmetic decoding with exact Fractions (Fractional Press).
- **Reed–Solomon / CRT families:** Residue Chronicle, Residue Mirror, Split Codeword, Numbered Shares, Twin Choirs, Field of Mirrors (the prime is found from bench tests, then tag gain/bias, then sum/product RS decoding).
- **Search and dynamic programming:**
  - Killer-style Latin square (Cipher Cages).
  - GF(2) parity image (Unwritten Parities, CRC checked).
  - CKY parse with lexicographic tie-breaking (Weighted Syntax).
  - Viterbi with lexicographic tie-breaking (Latent Channel).
  - Dictionary inference for the unsegmented code (Unglossed Register). The symbol order is the `symbols` list in the data.
- **Others:**
  - Mixed-radix digit permutation.
  - Cantor–Zassenhaus root finding (Root Register, p = 10⁶+3).
  - Recurrences (Orphan, Frozen).
  - Inverting a triangular quadratic map bit by bit.
  - Möbius alphabet.
  - Column cipher (searched all 7! permutations).
  - Sparse quadratic and interaction models fitted by robust least squares over a large prime.
  - Carry cipher (linear in a, b, S0).
  - Exponent ledger (dlog, then inverse exponent mod 2^16).
  - Integer lifts (ops run in reverse).

## Decryption Script

The scripts are the team's saved solving files, copied unchanged. Paths such as `/home/...` are the ones used while solving.

- [`arch.py`](arch.py)
- [`chain.py`](chain.py)
- [`chain2.py`](chain2.py)
- [`fc9.py`](fc9.py)
- [`gf.py`](gf.py)
- [`lib.py`](lib.py)
- [`run2.py`](run2.py)
- [`solve.py`](solve.py)
- [`solvers.py`](solvers.py)
- [`solvers2.py`](solvers2.py)
- [`r.sh`](r.sh)

**The three stages** (from `solve.py`)

```python
def stage_a(j):
    rec = j['first_experiment']; pages = {e['number']: e for e in j['sealed_experiments']}; n = 1
    while True:
        cands = getattr(solvers, 's_' + rec['id'])(rec['observations'])
        pt = None
        for cnd in cands:
            pt = open_page(cnd, pages[n + 1])
            if pt is not None: break
        assert pt is not None, rec['id']
        n += 1
        if n == max(pages): return pt
        rec = json.loads(pt)

def stage_b(arc):
    p = 65539   # bench: unique prime satisfying 15/18 register tests (3 decoys)
    assert sum((a * b + c) % p == d for a, b, c, d in arc['bench']) == len(arc['bench']) - 3
    polys = []
    for s in arc['streams']:
        F, G, _ = solve_stream(s, p); polys += [F, G]
    from itertools import permutations
    tb = lambda P: b''.join(v.to_bytes(2, 'big') for v in P) if all(v < 65536 for v in P) else None
    for perm in permutations(range(4)):
        bs = [tb(polys[i]) for i in perm]
        if None in bs: continue
        b = b''.join(bs); L = int.from_bytes(b[:2], 'big')
        if 6 + L <= len(b) and zlib.crc32(b[2:2 + L]) == int.from_bytes(b[2 + L:6 + L], 'big'):
            return b[2:2 + L].decode()
    raise AssertionError('dispatch not found')

def main():
    j = json.load(open(sys.argv[1]))
    token = stage_a(j)
    d = j['sealed_archive']['descriptor']
    pt = stream_xor(hashlib.sha256(token).digest(), bytes.fromhex(d['nonce']), base64.b64decode(j['sealed_archive']['data']))
    arc = zlib.decompress(pt); assert hashlib.sha256(arc).hexdigest() == d['sha256']
    print('[A] 44 pages solved, archive unsealed (SHA-256 OK)', file=sys.stderr)
    arc = json.loads(arc)
    dispatch = stage_b(arc); print('[B] dispatch', dispatch, file=sys.stderr)
    flag = run(arc['archive'], dispatch, None, verbose=False)
    print(flag)

if __name__ == '__main__':
    main()
```

## Result

The solver prints the flag in about 31 s:

```
ulimit -v 3000000; export OPENBLAS_NUM_THREADS=1
python3 -I solve.py Salt_Lake_Cipher.json
```

`chain.py`, `run2.py` and `r.sh` were used during development.

### Dead ends

- **Bench modulus.** No modulus satisfies all 18 bench rows (gcd = 1). Assuming GF(2^16) was wrong; the bench is a prime field with 3 decoy rows.
- **Calibration relations.** Looking for conic-type relations in the FC9 calibration showed odd "rank 4" behaviour. It was caused by 12 of 13 points lying on a line, which meant the relabelings are simply affine.
- **Robust fitting.** The general affine GF(2) fit was ambiguous for Rotated Bit Bus (64 probes, 33 unknowns); using the stated permutation-plus-mask structure fixed it. The first version of the robust least-squares helper was too slow; the leaner `robust_fast` replaced it.

## Flag

`BYPASS_CTF{7h3_7ru7h_5urv1v35_7h3_f1r3}`
