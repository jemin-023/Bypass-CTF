# Cordyceps Census

**Category:** Miscellaneous · **Points:** 200

## Challenge Overview

`Cordyceps_Census.csv`, with these row types:

- `control` row: JSON describing the format. `grid`: a Sudoku. `glyph`: 57 lookup records. `archive`: 55 base64 ciphertexts, split into parts.
- Ciphertext n is `zlib(plaintext) XOR SHAKE256("CC" || u32be(n) || previous)`. `previous` is stage n-1's answers joined by LF.

## Initial Insight

The Sudoku and the glyph records give the first key. After that, a wrong key fails to inflate, so every step checks itself.

## Approach

- **Corrupted linear/affine/polynomial data over GF(p):** RANSAC plus Gaussian elimination, then CRT where needed.
- **Offsets, clocks, permutations:** majority voting over differences.
- **Subset sums:** meet in the middle.
- **Nonogram, cages, tilings, mosaic, projections:** OR-Tools CP-SAT.
- **Routes, scheduling, alignment, parsing, HMM:** dynamic programming with lexicographic tie-breaks.
- **Audio/spread spectrum:** tone correlation and despreading, confirmed by CRC32.
- **Archives:** XOR parity, RLE/delta undo, Reed-Solomon-style interpolation, CRC chains.

Several late stages (48-54) repeat earlier puzzle types, so their solvers were reused.

## Key Derivation & Decryption

1. Solve the Sudoku (unique). For each glyph `[row, col, symbols]`, in numeric order, take `symbols[digit-1]`. This spells the first key: `DISPATCH-835D797EDFF39EC7FEA0C21742B17BCAF687E1686DB47A42`.
2. Decrypt stage 1. Stages 1-54 each hold two puzzles as CSV rows (spec + JSON observations).
3. Solve both puzzles, join the answers with LF, and decrypt the next stage. A wrong key fails to inflate, so every step checks itself. Many puzzles also carry a SHA-256 or CRC32.
4. Stage 55 inflates to the flag.

## Decryption Script

No solving script for this challenge is in the team's files, so none is included here.

## Result

Stage 55 inflates to the flag.

## Flag

`BYPASS_CTF{cordyceps_census_d2cb6be32e9057854b43abc5ade69799}`
