# Marlene's Ledger

**Category:** Cryptography · **Points:** 100

## Challenge Overview

A notebook of field measurements and damaged mathematical records, given as `Marlenes_Ledger.json`. It holds four calibration puzzles and a sealed notebook of 24 pages.

## Initial Insight

The pages form a chain. The canonical answer to one page is the key to the next, and each decrypted page is checked against its SHA-256, so every step can be verified.

## Approach

1. Solve the four calibration puzzles: a linear system, a damaged polynomial, a CRT seal and a subset-moments search.
2. Solve pages 1 to 23 in order. They are mostly consensus fitting over finite fields, plus CRT, a phase mesh, a parse tree, subset sum and a lexicon.
3. Page 24's plaintext is the flag.

## Key Derivation & Decryption

The first key is the SHA-256 of the four calibration answers as compact JSON. For each page, the key is `SHA256(previous_answer || salt)`. The keystream is HMAC-SHA256 over the page number and a counter. XOR the body with it and zlib-decompress.

## Decryption Script

Standard library only, fixed random seeds:

```
python3 -I solve.py Marlenes_Ledger.json
```

`solve.py` runs the chain, `pages.py` has one solver per page and `util.py` does the modular linear algebra.

## Flag

`BYPASS_CTF{m3rcy_w45_n3v3r_4_num83r}`
