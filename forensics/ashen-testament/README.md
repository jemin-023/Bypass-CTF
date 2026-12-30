# Ashen Testament

**Category:** Forensics · **Points:** 200

## Challenge Overview

A damaged storage volume holding 55 locked records, each opened by the answers before it. The last record is the flag.

## Initial Insight

The volume's outer layer unpacks into 55 sealed records arranged as a chain: each record is opened only by the exact answers from the records before it, so the whole thing self-verifies.

## Approach

1. Break the volume's outer layer to expose the 55 locked records.
2. Open record 1, solve its sub-puzzles, and carry each canonical answer forward.
3. Work through all 55 stages; the last stage's plaintext is the flag.

## Key Derivation & Decryption

Standard sealed chain: `key_n = SHA256(prev_answer || salt)`, HMAC-SHA256 keystream, XOR, zlib, with each record's own SHA-256 as the check — including the final flag page.

## Decryption Script

No code was saved for this challenge.

## Result

Re-ran the whole chain: all 55 stages open, and the last holds exactly this flag text (its SHA-256 matches the page's own hash).

## Flag

`BYPASS_CTF{ashen_testament_f2bb92ca22d2d6683f745cf3da6b7e86}`
