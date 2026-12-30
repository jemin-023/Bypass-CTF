# The Last Ration

**Category:** Cryptography · **Points:** 200

## Challenge Overview

Three disguised dispatchers each hand over the same 64 ration records, scrambled differently, with the low bits of every receipt shaved off. The flag is sealed with a key built from the shaved secrets.

## Initial Insight

All three dispatchers carry the same 64 shared records, but each under a different projective scramble, and each receipt has its low bits removed. One dispatcher alone can't be inverted, but matching the shared records across all three and then recovering the missing low bits with a lattice attack rebuilds the key.

## Approach

1. Match the 64 shared ration records across the three disguised dispatchers (undo each projective scramble enough to line them up).
2. Build a lattice from the shaved receipts and run LLL to recover all 176 secret low-bit bytes.
3. Rebuild the key from the recovered bytes and verify it against the transmission's HMAC seal before trusting the flag.

## Key Derivation & Decryption

- Record matching across the three projective scrambles → shared structure.
- LLL lattice reduction recovers the 176 shaved bytes.
- Key rebuilt from the secrets; the transmission's HMAC tag verifies against it.

## Decryption Script

No code was saved for this challenge.

## Result

The lattice recovered all 176 secret bytes, the rebuilt key matched the transmission's HMAC seal, and the flag decrypted. Note the prefix here is `BYPASS{`, not `BYPASS_CTF{`.

## Flag

`BYPASS{the_last_ration_off_western_avenue_8d168f7023313690cb5ae2066e48d87c}`
