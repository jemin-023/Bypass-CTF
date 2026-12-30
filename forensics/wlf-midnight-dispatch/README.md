# WLF Midnight Dispatch

**Category:** Forensics · **Points:** 150

## Challenge Overview

A radio capture that hides a second capture inside it. Unpacking both reveals 18 locked archives; each opens with the answers from the one before, and the flag is in the last.

## Initial Insight

The capture carries a second embedded capture. Once both are unpacked, the payload is a sealed chain: 18 archives where each archive's answers derive the key to the next, so a wrong answer stops the chain.

## Approach

1. Unpack the outer capture and extract the embedded second capture.
2. Open archive 1, solve its sub-puzzle, feed the canonical answer to archive 2, and continue through all 18.
3. Archive 18 holds the flag.

## Key Derivation & Decryption

Same sealed-chain scheme as the other dispatch challenges: `key_n = SHA256(prev_answer || salt)`, HMAC-SHA256 keystream, XOR, zlib, per-archive digest check. The dispatch-chain solvers (`solvers/drive.py`, `solvers/new.py`) carry over from the sibling challenges in this family.

## Decryption Script

No code was saved for this challenge.

## Result

Re-ran the whole chain; all 18 archives open cleanly down to the flag.

## Flag

`BYPASS_CTF{4_fr3qu3ncy_c4rr13d_h0p3}`
