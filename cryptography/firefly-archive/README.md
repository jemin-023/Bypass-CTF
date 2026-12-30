# Firefly Archive

**Category:** Cryptography · **Points:** 200

## Challenge Overview
`instance.json` holds two sets of 351 coefficients of a degree-25 ternary form ("vellum" and "glass") over F_p, p = 2^31-1, plus the flag sealed with a key built from the difference in curvature of two sets of jets at 21 points.

## Initial Insight
Each form is a sum, over 21 points, of a value, a first and a second derivative along a curve: 21 points of length 3, so a length-63 scheme. Its degree-12/13 catalecticant has rank 63, so apolarity recovers it.

## Approach
1. Turn coefficients into moments (divide by the multinomial).
2. Build multiplication-by-x and by-y matrices (63x63) from the Hankel matrix. Eigenvalues (in F_p[i]) give the points; the nilpotent part gives slope y' and y''/2.
3. The glass jets are the other jet set after projective map, Cremona map, projective map. The composition is q = T·(x², xy, y², x, y, 1). Matching point and tangent is linear in T, so try the 3 rational points and 2 conjugate pairs (small search).

## Key Derivation & Decryption
The image curvature is affine in the source curvature, so invert it per point, take curvature_B - curvature_A, and rebuild the key.

## Decryption Script
`python3 -I solve.py instance.json` (about 10 s)

## Result
The seal's HMAC matches, then the pad decrypts the flag.

## Flag
`BYPASS_CTF{second_order_descent_7497eb5d25611640406119fd7a02f154}`
