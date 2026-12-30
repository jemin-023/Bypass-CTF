# Number Station

**Category:** Cryptography · **Points:** 200

## Challenge Overview

A Diffie-Hellman style capture (`beacon.json`): prime `p`, generator `g = 2`, public `A`, and a "static" ciphertext keyed from the private exponent.

## Initial Insight

`p` is a 525-bit prime, but `p − 1` factors as `2 ×` sixteen primes of about 33 bits each. That makes the discrete log trivial by Pohlig–Hellman — the order has only small prime factors, so the "smooth order spills the whole secret".

## Approach

1. Factor `p − 1` and confirm every factor is small (~33 bits).
2. Solve the discrete log `2^x ≡ A (mod p)` with Pohlig–Hellman; it returns in seconds. Verify `2^x mod p == A`.
3. Derive the symmetric key from `x` and decrypt the static.

## Key Derivation & Decryption

- `x` = discrete log of `A` base `2` mod `p`.
- The static is AES-128-CTR with an empty nonce; key = first 16 bytes of `SHA-256(x as big-endian bytes)`.

## Decryption Script

No code was saved for this challenge.

## Result

The discrete log fell out in seconds and the AES-CTR static decrypted to the flag.

## Flag

`BYPASS_CTF{sm00th_ord3rs_sp1ll_th3_wh0le_s3cr3t}`
