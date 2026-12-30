# FEDRA Blackout Logs

**Category:** Forensics · **Points:** 150

## Challenge Overview

A damaged drive stored as scattered, partly-overwritten blocks. Rebuilding it recovers the last committed dispatch record, which opens a 17-stage decode chain ending in the flag.

## Initial Insight

The blocks are a damaged drive image. Reassembled from the scattered, partly-overwritten blocks, the recovered image passes its checksum. Inside sit two more encoded layers, and the last committed dispatch record is the chain's seed. The catch: each stage hides **two** puzzles, and both answers together unlock the next stage.

## Approach

1. Rebuild the drive from its scattered blocks and verify the checksum.
2. Peel back the two inner encoded layers to recover the last committed dispatch record.
3. Open the final 17-stage chain; solve both sub-puzzles per stage. Stage 17 holds the flag.

## Key Derivation & Decryption

Block reassembly with checksum verification, then a sealed chain where each stage's two canonical answers (concatenated) derive the next stage's key (`SHA256`-based keystream, zlib, digest check).

## Decryption Script

No code was saved for this challenge.

## Result

The rebuilt image checksums correctly and all 17 two-puzzle stages open down to the flag.

## Flag

`BYPASS_CTF{7h3_c17y_n3v3r_w0k3}`
