# The Brick Tax

**Category:** Steganography · **Points:** 150

## Challenge Overview

A PNG with no extra chunks or trailing data. The LSBs are identical across R, G and B, but the channel differences are always even and constant over 6×6 px blocks, so `(G-R)/2` and `(G-B)/2` give two 353×353 layers of base-4 values that each look like noise.

## Initial Insight

The two layers are two misaligned "print passes". Each has exactly two illegal values, -1 and -2, which are the registration marks.

## Approach

1. Align the two layers with an affine map mod 353.
2. Decode the 10×10 wall of 24×24 tiles.
3. Rebuild the wall as a jigsaw.
4. Solve a domino tiling to get the key for the last stage.
5. Solve the 50-bit load test.

## Key Derivation & Decryption

### Aligning the print passes

353 is prime, so an affine map mod 353 was assumed. The marks fix all but two parameters. Brute force over the other 353² options (both mark pairings) with a chi-square test gave one map scoring 4406, against 63 for the runner-up:

```
(y, x) -> (303y + 266x + 253, 19y + 238x + 62) mod 353
```

XORing the aligned layers shows instructions and the wall. Subtraction was tried first and scrambled 1s and 3s in the tiles.

### Decoding the tiles

Each tile has its own ink permutation and rotation or flip. The corners should read 3, 2, 1, 0 clockwise, which gives the permutation for each orientation. Edge dots are Hamming(15,11) codewords with up to 2 errors and give the seam IDs. The core holds a u16 serial, four u16 costs and 54 bytes of text. Two orientations per tile survived the edge check, and only one had all four costs below 10000.

### Rebuilding the wall

Solved with CP-SAT: touching seams must match and the outer border must be 0, with some tiles pinned from obvious sentence continuations. Two walls remained, and `wall_sha256` picked the right one. The text read in row-major order is a JSON puzzle.

### Domino tiling

Cover the wall with dominoes, exactly 24 vertical, seam sum ≡ 7 mod 11, stamp sum ≡ 3 mod 7, minimum cost. A broken-profile DP over (column mask, vertical count, mod 11, mod 7) found a unique optimum of 340037, matching the JSON. The key is the SHA-256 of the tiling as compact JSON; the keystream is `HMAC-SHA256(key, counter)` with a 4-byte big-endian counter from 0. XOR, then zlib-decompress.

### Load test

Find 50 bits with exactly 25 ones and `sum((i+1)*bit_i) ≡ 7 mod 17` minimising the weighted XOR disagreements. CP-SAT was too slow, so simulated annealing with swap moves was used and reached cost 125 (stated bound 131):

```
00010110001010111010011000111101001111010011000101
```

125 was not separately proven minimal, but the hash match confirms the bits.

## Decryption Script

The full solving scripts were not sent, so none is included. The formulas above are what was provided.

Hints explained: "two faulty print passes" are the two layers, "two registration marks" the -1 and -2 cells, "the group" most likely the affine group mod 353, and "meticulous wall survey" the tile instructions.

## Result

Using the bit array as key material in the same envelope decrypts the flag, and its SHA-256 matches.

## Flag

`BYPASS_CTF{0n3_p3bbl3_07h3r_w4y_70_v1c70ry}`
