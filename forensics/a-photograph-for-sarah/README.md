# A Photograph for Sarah

**Category:** Forensics · **Points:** 100

## Challenge Overview

A grayscale contact-sheet image. The pixels encode a 40-byte token through paired reference/negative panels, and the token opens a 21-page sealed notebook whose last page is the flag.

## Initial Insight

The platform re-encodes attached pictures (the uploaded copy came through as a 4.4 KB lossy webp, 312×19), which destroys the ±1 differences the puzzle relies on. The original 715 KB BMP, re-sent inside a `.zip`, keeps the bytes intact. After the BMP header sits a `PHOT` chunk holding a JSON config.

## Approach

1. Get the original file as a `.zip` so the bytes are not recompressed.
2. Stage 0: the sheet is 8 panels of reference / gap / negative. Solve the affine coordinate map mod 19 and the brightness map (`s·v + o`) mod 251 from calibration pixels, read the ±1 diffs into the 40-byte token.
3. Open the 21-page notebook with the token (same chain scheme as the other sealed challenges). Page 21 is the flag.

## Key Derivation & Decryption

- Token = ±1 differences across the 8 calibrated panels, 40 bytes (`token.txt`).
- Notebook: `key_n = SHA256(prev_answer || salt)`, HMAC-SHA256 keystream, XOR, zlib, per-page SHA-256. The 21 pages are varied sub-puzzles (plate lattices, star-plate fits, two-model regression, edge-matching mural, GF(2) inversion, Reed-Solomon over GF(257), QAP, polyomino exact cover, and so on).

## Decryption Script

The scripts are the saved solving files, copied unchanged.

- [`solvers/s0.py`](solvers/s0.py) — stage-0 panel solve → token
- [`solvers/dec.py`](solvers/dec.py) — notebook chain driver
- one solver per note under [`solvers/`]()

## Result

The 8 panel pairs give the token, which opens all 21 notes in sequence; note 21 is the flag.

## Flag

`BYPASS_CTF{4_m3m0ry_7h3_w0rld_c4nn07_3r453}`
