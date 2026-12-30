# Quarantine Ward Six

**Category:** Forensics · **Points:** 100

## Challenge Overview

A SQLite database (`Quarantine_Ward_Six.sqlite`, SHA-256 `791f09c6…61314`). The `note` table documents the record format; the data itself is a set of hash-linked revision chains plus 22 sealed notes.

## Initial Insight

Each patient ID has a hash-linked chain of revisions (`before` → `after`, both SHA-256 of the cell array), with decoy branches — some carrying valid CRC32s. The `commits` table gives the trusted last hash for each patient, so the real history can be replayed backwards from a known-good endpoint.

## Approach

1. Drop every row with a bad CRC32.
2. For each of the 31 patient IDs, walk back from the committed hash to the all-zero hash, replaying `base` then `add` patches and checking the hash at every step.
3. Hash the recovered state into the token, then use it to open the 22-note chain.

## Key Derivation & Decryption

**Token.** The sorted list of `[id, cells]` across all 31 IDs, hashed with SHA-256, gives the token `7e4d6f02…1d1fbf`.

**Sealed notes.** The 22 notes each use an HMAC-SHA256 keystream, keyed by `SHA256(previous answer + salt)`, then zlib. A wrong answer cannot decrypt the next note, so every step self-verifies.

## Decryption Script

The scripts are the team's saved solving files, copied unchanged.

- [`solve.py`](solve.py) — database read, token, note decryption
- [`n1.py`](n1.py) … [`n21.py`](n21.py) — one solver per note
- [`show.py`](show.py) — inspection helper

## Puzzle Types

| Note | Puzzle | Method |
|---|---|---|
| 1 | Payment reconciliation | majority clock offset, ordered matching, recompute balances, 11 false ones |
| 2 | Split journal halves | join by time window, SHA-256 check, walk back from terminal |
| 3 | BWT + MTF + run lengths | runs repeat the MTF index; mix damaged copies via CRC32 |
| 4 | Unknown prefix code | backtracking over word splits, prefix-free constraint |
| 5 | Event chronology | slot sums force blocks of four; precedence, weights, CRC32 |
| 6 | Damaged inscriptions | edit-distance search, CRC32 |
| 7 | Job-shop schedule | memoised exact search, smallest sequence at makespan 33 |
| 8 | Seating | backtracking |
| 9 | Arithmetic coding | exact integer decode |
| 10 | Homography | exact RANSAC with fractions, 20/25 points agree |
| 11 | Quadratic clocks | integer quadratic through triples |
| 12 | Stations on a line | random spanning trees, 83/89 constraints |
| 13 | Rotated ring fragments | undo rotation, overlaps agree |
| 14 | XOR parity stripe | only the parity shard was missing |
| 15 | File journal | replay in sequence order with checkpoints |
| 16 | Permuted, masked lanes | majority vote on calibration pairs |
| 17 | Chained XOR frames | undo XOR, keep valid-CRC32 frames |
| 18 | Affine feedback cipher | fit a=229, b=149, invert |
| 19 | Record carving | find markers, check CRC + digest, follow parents |
| 20 | Reed-Solomon over F257 | solve 6 coefficients from 7 points |
| 21 | Damaged replicas | mix byte variants, CRC32 |
| 22 | Flag | |

## Result

All 31 revision chains replay cleanly to the token, which opens all 22 notes in sequence; note 22 is the flag.

## Flag

`BYPASS_CTF{7h3_d00r5_cl053d_47_d4wn}`
