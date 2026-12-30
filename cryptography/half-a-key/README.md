# Half a Key

**Category:** Cryptography · **Points:** 150

## Challenge Overview

An RSA challenge (`leak.json`) that leaks the top 312 bits of the prime `p`, with the flag encrypted under a key derived from `p`.

## Initial Insight

Knowing 312 of the high bits of `p` leaves only the low ~200 bits unknown — well within range for a Coppersmith small-root attack to recover the rest and factor `N`.

## Approach

1. Set up `f(x) = p_high + x (mod p)` and run Coppersmith / `small_roots` to recover the 200 missing low bits of `p`.
2. Split `N = p · q`.
3. Rebuild the symmetric key from `p` and decrypt the flag.

## Key Derivation & Decryption

- Coppersmith on the 312 known top bits recovers the 200 missing bits → `p`, hence `q`.
- The flag is AES-128-CTR keyed from `p`; it decrypts cleanly once `p` is known.

## Decryption Script

No code was saved for this challenge.

## Result

Coppersmith recovered the missing bits, `N` factored, and the AES-128-CTR flag decrypted.

## Flag

`BYPASS_CTF{c0ppersm1th_sees_th3_h4lf_y0u_h1d}`
