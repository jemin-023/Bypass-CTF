# Firefly Infected Trials

**Category:** Miscellaneous · **Points:** 150

## Challenge Overview

A JSON file (`Firefly_Infected_Trials.json`) containing two chained puzzle sets, where each answer is the key to the next page.

## Initial Insight

Set 1 is 33 logic-circuit puzzles whose final page yields a token; that token opens a sealed archive of 64-bit parity equations, which in turn unlocks a 20-layer second chain ending in the flag.

## Approach

1. Solve set 1's 33 pages in order to reach page 34 (the token).
2. Open the archive with the token; solve its GF(2) parity system to get the `DISPATCH-…` string.
3. Walk the 20 layers of set 2, each seeded by the previous layer's answers.

## Key Derivation & Decryption

**Set 1.** Key = SHA256 of the canonical JSON of the previous answer; keystream = SHA3-256(key, nonce, counter); each page has a SHA-256 digest. The 33 puzzles are mostly logic circuits. Page 34 is a token that opens the sealed archive (HMAC-SHA256 stream, then zlib, SHA-256 checked).

**Set 2.** The archive holds 64-bit parity equations. Solving them over GF(2) gives the `DISPATCH-…` string (CRC32-checked), which opens layer 1. Each layer has two puzzles; their answers joined by a newline seed SHAKE256 for the next layer. Layer 20 is the flag.

## Decryption Script

The scripts are the team's saved solving files, copied unchanged.

- [`n1.py`](n1.py) … [`n33.py`](n33.py) — set-1 pages
- [`final.py`](final.py) — archive
- [`m0.py`](m0.py) … [`m19.py`](m19.py) — set-2 layers
- [`lib.py`](lib.py), [`lib2.py`](lib2.py), [`vm.py`](vm.py) — shared helpers

Run with `bash run.sh m5.py`.

## Result

Set 1 → token → archive GF(2) solve → `DISPATCH-…` → 20 layers; layer 20 holds the flag.

## Flag

`BYPASS_CTF{7h3_1mp05518l3_m4ch1n3_dr34m3d}`
