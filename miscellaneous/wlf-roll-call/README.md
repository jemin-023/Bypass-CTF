# WLF Roll Call

**Category:** Miscellaneous · **Points:** 150

## Challenge Overview

A roster CSV (`WLF_Roll_Call.csv`) that opens into a 6×6 puzzle, then 35 sealed puzzle pages, then a hidden second set of 19 records. The flag is in the last record.

## Initial Insight

The CSV front-loads a 6×6 puzzle whose answer seeds a chain of 35 sealed pages (each answer unlocks the next). At the end of those 35 the archive carries a **second** hidden set of 19 sealed records, and the flag sits in the last of those.

## Approach

1. Solve the 6×6 puzzle to seed the chain.
2. Work through the 35 sealed pages in order.
3. Open the hidden second set of 19 records; the last one is the flag.

## Key Derivation & Decryption

Standard sealed chain (`key_n = SHA256(prev_answer || salt)`, HMAC-SHA256 keystream, zlib, per-page digest check), applied first to the 35 pages, then to the hidden 19-record set.

## Decryption Script

No code was saved for this challenge.

## Result

Every one of the 35 + 19 pages passed its digest check; the final record is the flag.

## Flag

`BYPASS_CTF{3v3ry_m1551n9_f4c3_m4773r3d}`
