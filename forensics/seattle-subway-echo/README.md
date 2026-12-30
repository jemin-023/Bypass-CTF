# Seattle Subway Echo

**Category:** Forensics · **Points:** 150

## Challenge Overview

A two-microphone subway recording. Undoing the echo exposes a second hidden recording, which holds a chain of 19 locked archives ending in the flag.

## Initial Insight

The recording is a two-microphone echo mix. The isolated calibration sounds give the impulse needed to invert the echo, and the de-echoed signal reveals a second recording carrying the sealed chain.

## Approach

1. Undo the two-microphone echo using the isolated calibration sounds, recovering the key to the hidden recording.
2. That recording holds 19 locked archives; each opens only if every earlier answer is exact.
3. The last archive opens to the flag.

## Key Derivation & Decryption

Echo inversion from the calibration impulses, then the standard sealed chain: `key_n = SHA256(prev_answer || salt)`, HMAC-SHA256 keystream, XOR, zlib, per-archive digest check.

## Decryption Script

No code was saved for this challenge.

## Result

The audio layer inverts cleanly and all 19 archives open in sequence; the last is the flag.

## Flag

`BYPASS_CTF{7h3_w4ll5_wh15p3r_84ck}`
