# Cordyceps Transmission

**Category:** Cryptography · **Points:** 150

## Challenge Overview

`Cordyceps_Transmission.dat` is `magic | u32le json_len | JSON | blob`. The JSON holds 11 records, each encoded with a different code. The decrypted blob is an archive of 20 sealed folios.

## Initial Insight

The 11 decoded records form the key to the blob, and every later folio is keyed by the answers to the one before it. A wrong answer simply fails to unseal.

## Approach

Stage 1 decodes the error-correcting-code records and decrypts the archive. Stage 2 walks the folio chain, solving two puzzles in each folio.

The `.dat` file is `magic | u32le json_len | JSON | blob`. The JSON holds 11 records, each encoded with
a different code:

| record | decoding |
|---|---|
| Extended Hamming, BCH-like cyclic, Golay, unstructured linear code | brute-force or nearest-codeword decode with the given generator (carry-less multiply for the cyclic codes) |
| Reed-Muller first order | nearest RM(1,5) codeword |
| Convolutional transmission | Viterbi |
| Prime-field evaluation code | Reed-Solomon style interpolation |
| Quaternary majority | majority vote |
| Product parity tiles | row/column parity correction |
| Canonical prefix stream | canonical Huffman decode |
| Punctured parity projection | unique byte matching the surviving parity masks |

## Key Derivation & Decryption

The decoded bytes are concatenated and hex-encoded into a token. The keystream is
`HMAC-SHA256(sha256(token), nonce || u32be i)`. XOR with the blob, then zlib-inflate, gives `archive.bin`.
Its SHA-256 matches the value given.

### Stage 2: 20 sealed folios

The archive configuration has an F257 evaluation table: 8-byte blocks, each a polynomial of
degree 7 or less, with 5 wrong points per block. Decoding it (RS by RANSAC) gives the 57-byte
dispatch, which is checked against its CRC. Folio `n` is unsealed as
`zlib(ct XOR SHAKE256("SC" || u32be n || prev))`. For folio 1, `prev` is the dispatch. After that,
`prev` is the previous folio's two canonical answers joined by LF. Folio 20 is not JSON: it
decrypts to a zlib-compressed UTF-8 flag. Every folio holds two puzzles. When a puzzle gives
`answer_sha256`, the answer is checked against it. Otherwise the answer is accepted only if it
unseals the next folio.

| # | puzzle | method |
|---|---|---|
| 1 | Projective Alphabet | Mobius map over F257 ∪ {∞} fitted by RANSAC (9 false calibrations); invert |
| 1 | Interaction Ghost | integer affine model with one pairwise interaction term; brute-force the pair and robust-fit (14 false samples) |
| 2 | Unglossed Register | infer the prefix-free 2–4-letter lexicon from 3-symbol concatenations; order A–Z then 2–9 (confirmed by unsealing) |
| 2 | Eight-Lane Stegogram | bit permutation + XOR mask from probes; Hamming(7,4) decode |
| 3 | Binary Lattice | GF(2) affine 20-bit map per output bit by RANSAC; solve the inverse |
| 3 | Affine Transport | `y=(a*x+b) mod 256` with CBC-like feedback; checked against the archive digest |
| 4 | Sheared Codebook | recover the Hamming(7,4) bit permutation and polarity; decode |
| 4 | Projection Calc | 0–3 grid from row/column totals plus masked projections (7 replaced) |
| 5 | Exponent Ledger | per-channel discrete log in a group of order 65536 |
| 5 | Rotated Bit Bus | 32-bit permutation + mask by majority (9 bad bits); invert |
| 6 | Textile Codec | witness-voted MTF table, RLE, inverse BWT for every primary index, CRC + chain digest |
| 6 | Archive of Echoes | parse two header revisions, XOR-delta + RLE, then DFS over the parent-tag chain to match the archive SHA-256 |
| 7 | Parity-Coupled Permutation | per-output-bit GF(2) affine fit by RANSAC (17 bad probes); solve for the 12 LE target words |
| 7 | Latent Channel | min-cost Viterbi with fixed start and terminal; backward cost-to-go plus a greedy forward pass gives the lexicographically smallest path (cost 834) |
| 8 | Feedback Alphabet | `a` from pairwise probe differences (majority vote mod 251); per-position effective key by majority, which absorbs the IV; decrypt |
| 8 | Column Cipher | try all 7! position permutations, keep the one with a consistent substitution bijection, decrypt and trim to length 32 |
| 9 | Prism Matrix | label-card majority gives the output permutation; 6×6 affine map over GF(31) by RANSAC (bad IDs K01,K02,K10,K22,K25,K27,K29,K31,K33); undo the chaining; CRC-checked |
| 9 | Root Register | evaluate the degree-9 polynomial at every element of F_1000003 (numpy) |
| 10 | Anonymous Erasure Rows | lane→x from the calibration; interpolate 6 coefficients per stripe from 7 points and check the 7th |
| 10 | Phase Mesh | 2-path votes from the anchor, then iterate each node's mode over all neighbours; edges that disagree are the altered ones |
| 11 | Carry Cipher | `y_i = a x_i + b + 3^i S0 + known` is linear in (a, b, S0); solve, verify, invert |
| 11 | Field of Mirrors | prime = 65543 from the register tests; tag map by RANSAC; RS-decode the sum polynomial (degree 8, 8 bad rows); interpolate the product; take the square root of `s²−4p` as a polynomial to split f and g. The bench calibration is `tag = gain*x + bias` (confirmed by unsealing) |
| 12 | Broken Telegraph | 24 assignments of the missing lengths × every burst position and length in both windows; canonical Huffman decode, length + CRC. Answer: missing lengths 7:7, 9:6, M:5, Q:4; bursts 51:4, 263:4 |
| 12 | Extension Field Bus | per-row affine fit over GF(2^8) (poly 0x11B) by RANSAC; invert the matrix; strip zero padding |
| 13 | Residue Chronicle | per-channel gain and bias from test vectors (2 bad each); try every set of 5 bad channels, CRT, keep the result under 2^150 with matching SHA-256 |
| 13 | Circular Multiplication | solve the 17×17 circulant for the kernel (majority across probes); deconvolve the target |
| 14 | Weighted Syntax | CKY over (cost, serialized string); lexicographic order composes because a tree string is never a prefix of another; leaves are `X(terminal)` (confirmed by unsealing) |
| 14 | Unwritten Parities | GF(2) elimination over the 63 unknown cells (unique solution); CRC check |
| 15 | Triangular Function | per output bit, find the unique product pair and linear terms over GF(2); invert bit by bit from the LSB |
| 15 | Scarred Inscription | candidates = deletion (or insertion) from one copy × one substitution; filter by CRC and edit distance ≤ 2 to all 9 copies |
| 16 | Stripe Morgue | group shards by tag; drop the 2-shard subset that makes all 20 columns consistent with degree 7; read the frames (idx, len, text, CRC32) |
| 16 | Sequence Alignment | edit-distance DP with cost-to-go; greedy D < I < M gives the lexicographically smallest optimum (cost 125) |
| 17 | Twin Choirs | same twin-polynomial method as folio 11 over F65537, with 4 erasures dropped |
| 17 | Fractional Press | exact arithmetic decoding with `Fraction`; CRC-checked |
| 18 | Resonance Kernel | 9-tap integer filter + bias by RANSAC mod a large prime, checked against the bounds; try all 96 capture rotations and invert recursively; ASCII + CRC. Kernel `1,-1,2,-2,-2,2,-2,-2,3`, bias −9 |
| 18 | Frozen Recurrence | the first post-seed equation of each trace depends only on exact seeds; RANSAC for the 11 coefficients; check that every trace has exactly one altered value; forecast 32 values |
| 19 | Numbered Shares | recover x from the two position fields; RS-decode degree 11 (9 bad) |
| 19 | Mixed Radix | the export permutation is fixed by the probes' mixed-radix digits; undo it and recompose |
| 20 | terminal | `zlib(ct XOR SHAKE256("SC"‖20‖answers19))` = `BYPASS_CTF{4_wh15p3r_5urv1v3d_7h3_5p0r35}` |

## Decryption Script

The scripts are the team's saved solving files, copied unchanged. Paths such as `/home/...` are the ones used while solving.

- [`solve.py`](solve.py)
- [`solve_all.py`](solve_all.py)
- [`stage2/common.py`](stage2/common.py)
- [`stage2/run.py`](stage2/run.py)
- [`stage2/solvers.py`](stage2/solvers.py)
- [`stage2/solvers2.py`](stage2/solvers2.py)

**Stage 1 key and archive decryption** (from `solve.py`)

```python
data = b""
for r in J["records"]:
    bits = H[r["mode"]](r) if r["mode"] in H else block(r)
    assert len(bits) % 8 == 0, (r["mode"], len(bits))
    b = int(bits, 2).to_bytes(len(bits)//8, "big"); data += b
    print(f"{r['mode']:32s} {b.hex()}  {b!r}", file=sys.stderr)
token = data.hex()
print("token:", token, file=sys.stderr)
A = J["archive"]; key = hashlib.sha256(token.encode()).digest(); nonce = bytes.fromhex(A["nonce"])
ks = b"".join(hmac.new(key, nonce + struct.pack(">I", i), hashlib.sha256).digest() for i in range(len(blob)//32 + 1))
plain = zlib.decompress(bytes(a ^ b for a, b in zip(blob, ks)))
ok = hashlib.sha256(plain).hexdigest() == A["sha256"]
print("archive:", len(plain), "bytes, sha256", "OK" if ok else "MISMATCH", file=sys.stderr)
if len(sys.argv) > 2: open(sys.argv[2] + "/archive.bin", "wb").write(plain)
print(plain[:600])
```

## Result

`solve_all.py` runs both stages from the original file in about 15 s and under 1 GB, with nothing hardcoded:

```
python3 -I solve_all.py extracted/Cordyceps_Transmission.dat
```

Folio 20 decrypts to the flag.

## Flag

`BYPASS_CTF{4_wh15p3r_5urv1v3d_7h3_5p0r35}`
