# Ferrite Cathedral

**Category:** Cryptography · **Points:** 250

## Challenge Overview

A sealed transcript (`Ferrite_Cathedral.json`) built on the same chain design as FEDRA Blackout Logs, but larger: a polynomial dispatch layer feeds a 61-stage decode chain ending in the flag.

## Initial Insight

The outer layer is a polynomial "dispatch" over field `p = 65539`. Solving it seeds a 61-stage sealed chain of the same shape as FEDRA/Overlook, so the FEDRA solver carries over directly.

## Approach

1. Recover the dispatch by interpolating the polynomial layer over `p = 65539`.
2. Seed the 61-stage chain and grind through it, reusing the FEDRA sealed-chain solver.
3. Stage 61 holds the flag.

## Key Derivation & Decryption

- Polynomial dispatch over `GF(65539)` → chain seed.
- 61-stage sealed chain (`SHA256`-based keystream, zlib, per-stage digest check); a wrong stage answer stops the chain.

## Decryption Script

No code was saved for this challenge.

## Result

All 61 stages fell; verified by a full second pass from the original file.

## Flag

`BYPASS_CTF{ferrite_cathedral_37dce52831380bc71f42511bdab8c12c}`
