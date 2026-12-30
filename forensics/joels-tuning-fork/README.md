# Joel's Tuning Fork

**Category:** Forensics · **Points:** 100

## Challenge Overview

An audio file carrying six tone bursts. The bursts decode to a 48-byte token, and that token unlocks a chain of 19 sealed notebook pages; the last page holds the flag.

## Initial Insight

The six tone bursts are a frequency-shift encoding, not noise. Decoding them yields the native token, which is the `prev_answer` for page 1 of a sealed chain of the same shape used across this CTF (HMAC-SHA256 keystream keyed by `SHA256(prev_answer || salt)`, XOR, then zlib, with a per-page SHA-256 check).

## Approach

1. Isolate the six tone bursts and read them into the 48-byte token.
2. Open page 1 with the token, solve its sub-puzzle (the first is a spread-spectrum radio frame), and feed the exact canonical answer into page 2.
3. Repeat through all 19 pages. Page 19 is the flag.

## Key Derivation & Decryption

- `key_n = SHA256(prev_answer || salt)`; `keystream = HMAC-SHA256(key_n, uint16be(n) || uint32be(ctr))`; XOR the base64 body, zlib-inflate, verify the page SHA-256.
- First `prev_answer` is the audio token. Each page's canonical answer opens the next, so a wrong answer cannot decrypt the following page.

## Decryption Script

The scripts are the saved solving files, copied unchanged.

- [`d.py`](d.py), [`n.py`](n.py), [`p.py`](p.py) — token read and chain driver
- [`solvers/s1.py`](solvers/s1.py) … [`solvers/s18.py`](solvers/s18.py) — one solver per page

## Result

All 19 pages decrypted with matching SHA-256 hashes on a full re-run; page 19 is the flag.

## Flag

`BYPASS_CTF{qu137_57r1n95_571ll_51n9}`
