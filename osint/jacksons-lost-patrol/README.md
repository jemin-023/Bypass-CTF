# Jackson's Lost Patrol

**Category:** OSINT · **Points:** 150

## Challenge Overview

A Jackson patrol disappeared while searching the abandoned highway. Ellie recovered a folded survey map and uncertain sightings from their last shelter; somewhere in them is the route the patrol followed.

## Approach

1. PNG `tEXt` "Survey" gives six affine-scrambled 31x31 panels and 54 noisy 5x5 sightings. Their centres hash to the key that decrypts the `caPT` chunk into the "Broken Trail" atlas (SHA-256 matches).
2. Six plates are placed on the 96x96 atlas using the pairwise squared distances (one is bad). Characters under the numbered markers, base32, give `DISPATCH-<hex>`.
3. The atlas PNG holds 17 `aSTr` records. Each decrypts with SHAKE256("BT" || n || previous answers): 16 puzzle bulletins, then the flag.

## Decryption Script

From inside ``:

```
sh run_all.sh Jacksons_Lost_Patrol1.png <empty dir>
```

Needs pillow, numpy, python-sat and z3-solver.

## Flag

`BYPASS_CTF{7h3_5n0w_k3p7_0ur_53cr37}`
