# Seraphite Headcount

**Category:** Miscellaneous · **Points:** 100

## Challenge Overview

A CSV (`Seraphite_Headcount.csv`) holding three `census` puzzles and 21 sealed notebook pages (`page` = hash, `body` = ciphertext).

## Initial Insight

The three census puzzles each have a unique solution; hashing their combined answer yields the token that opens the 21-page chain, where each page's answer keys the next.

## Approach

1. Solve the three census puzzles.
2. Hash the combined answer into the token and open page 1; solve each page and chain to the next.

## Key Derivation & Decryption

**Token.** Solve the 5×5 Latin square from pair sums, the line of 8 residents from offsets, and the 13 witness bits from group counts (brute force, each unique). SHA-256 of the compact JSON array = `09515f1c…aa50fe`.

**Sealed pages.** Key = `SHA256(previous + salt)`, HMAC-SHA256 keystream, then zlib and a SHA-256 check. A wrong answer cannot open the next page.

## Decryption Script

The scripts are the team's saved solving files, copied unchanged.

- [`n0.py`](n0.py) — token
- [`n1.py`](n1.py) … [`n20.py`](n20.py) — one per page
- [`verify.py`](verify.py) — replays the chain
- [`lib.py`](lib.py) — reads the CSV

Run with `bash run.sh n5.py`.

## Puzzle Types

| Page | Puzzle | Method |
|---|---|---|
| 1 | Star plate match | similarity from two fiducials (+reflection), 42 matches |
| 2 | Nonogram with erased runs | enumerate line patterns, propagate, small search |
| 3 | Cage sums, 8×8 Latin square | backtracking |
| 4 | Polyform exact cover | backtracking with anchors |
| 5 | 3-D frames + beacon | vote per axis, RANSAC on ranges (17 vs 15) |
| 6 | Subset with two sums | meet in the middle |
| 7 | Gate schedules + route | fit period/phase/span, label search with dominance |
| 8 | Parity image | GF(2) elimination, CRC32 |
| 9 | Hidden graph | majority permutation, random row subsets |
| 10 | Quadratic Boolean permutation | information-set decoding per bit |
| 11 | Minimum cut with quotas | enumerate 352716 splits |
| 12 | Unlabelled 3-D clouds | vote on translation for all 48 axis maps |
| 13 | Stable matching | enumerate 9! |
| 14 | Route with precedence | bitmask DP |
| 15 | Channel assignment | branch and bound |
| 16 | Subset with cubes | meet in the middle |
| 17 | 2-D datums + beacon | vote, count integer points (19 vs 18) |
| 18 | Ultrametric tree | majority of 7, merge by height |
| 19 | Minimum-cost flow | network simplex |
| 20 | Stations on a line | random spanning trees, 83/89 constraints |
| 21 | Flag | |

## Result

The three census answers hash to the token, which opens all 21 pages; page 21 is the flag.

## Flag

`BYPASS_CTF{n0_0n3_15_ju57_4_num83r}`
