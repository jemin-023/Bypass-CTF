# Forbidden Signal

**Category:** Cryptography · **Points:** 150

## Challenge Overview

Two intercepted AES-GCM radio logs and a target message to forge a tag for. The two logs reuse the same nonce.

## Initial Insight

AES-GCM is only secure while the nonce is unique. Both logs have no AAD, are one block long, and share the nonce, so they leak the GHASH authentication key. With that key, the authentication becomes forgeable.

## Approach

1. XOR the two tags. With shared nonce, no AAD and one block each, the secret mask `E(J0)` cancels, leaving `(C1 − C2)·H²` — solve for `H²` and take the square root in GF(2^128) to get `H`.
2. Recover the mask `E(J0)` from one original tag now that `H` is known.
3. Run GHASH over the target AAD and ciphertext with `H`, XOR in the mask → the forged tag.

## Key Derivation & Decryption

- `H` from the tag difference (nonce reuse); `E(J0)` from one genuine tag.
- Forged tag = `GHASH_H(target AAD, target ct) XOR E(J0)`, verified against both intercepted tags.

## Decryption Script

No code was saved for this challenge.

## Result

The forged tag checks out against both intercepted tags; the recovered flag is the hex secret.

## Flag

`BYPASS_CTF{053407e2800721e405e47803e978b8a6}`
