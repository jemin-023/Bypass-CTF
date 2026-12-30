# Last Light Dispatch

**Category:** Forensics · **Points:** 200

## Challenge Overview

A dispatch recording built like WLF Midnight Dispatch, just longer: 55 locked archives that open one after another, with the flag in the last.

## Initial Insight

The capture is the same sealed-chain family as WLF Midnight Dispatch. Each of the 55 archives is unlocked by the previous archive's answers, so the whole chain self-verifies.

## Approach

1. Unpack the capture into its 55 archives.
2. Open archive 1, then feed each archive's canonical answer into the next. Reuse the dispatch-chain solvers from the sibling challenges.
3. Archive 55 holds the flag.

## Key Derivation & Decryption

`key_n = SHA256(prev_answer || salt)`, HMAC-SHA256 keystream, XOR, zlib, per-archive digest check. `solvers/drive.py` and `solvers/new.py` solve this puzzle family and were reused unchanged.

## Decryption Script

No code was saved for this challenge.

## Result

Replayed all 55 archives; the chain opens cleanly to the flag.

## Flag

`BYPASS_CTF{last_light_dispatch_bc8fe783552f2afacf5b184c5fdb749d}`
