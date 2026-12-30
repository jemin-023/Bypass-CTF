# Aster Meridian

**Category:** OSINT · **Points:** 250

## Challenge Overview

The challenge is a single PNG of a survey atlas. Solving the visible map yields a `DISPATCH-…` string. That string is not the flag. It is the key to the first of 61 encrypted records hidden in the PNG, and each record's puzzle answers unlock the next one. The last record holds the flag.

## Initial Insight

Submitting the dispatch string failed, which led us to inspect the PNG's chunks. Besides the image data, the file holds two `tEXt` chunks and 61 custom `aSTr` chunks:

- `field-record` describes the map puzzle (grid geometry, plate positions, the survey table, `"dispatch":"B32"`).
- `archive-record` describes the hidden chain: each `aSTr` chunk is `sequence:u32be || ciphertext`.

## Approach

### Stage 1: the visible map

The image shows a 96×96 grid of coloured cells with a character in each, six 11×11 plates (A to F) with numbered markers, a "Survey R2 - 1 bad" table of 15 plate-pair values, and the line "Dispatch B32 / A-F".

1. **Read the grid.** Each cell is 10 px, with a 7-colour palette and 32 distinct glyphs, which turned out to be the base32 alphabet.
2. **Find each plate.** Each plate is a map patch, possibly rotated or mirrored. Matching all 8 orientations found 3 equally good locations per plate (118/121 cells), so colour alone cannot place them.
3. **Use the survey.** The table values are squared distances between plate positions. Of the 3^6 = 729 placements, exactly one breaks only one entry (CD), matching "1 bad".
4. **Read the dispatch.** The letter under each numbered marker, in number order from plate A to F, gives 92 base32 characters:

`DISPATCH-01629CC0CE001A579D554B8DF018F5B5DD0F5FD99705ACAD`

### Stage 2 and 3: sixty puzzle pages

The 60 pages hold about 40 distinct puzzle types, and pages 37 to 60 reuse earlier types with fresh data. Many puzzles state a fixed number of corrupted records, so robust fitting (majority vote or RANSAC) is the common pattern.

| Family | Examples | Approach |
|---|---|---|
| Robust algebra | affine maps, homographies, polynomials and convolution over F257 | random minimal subsets, keep the model that fits all but the stated faults |
| Combinatorial optimisation | job shop, QAP, knapsack, graph partition, crew scheduling, constrained routing | exact search in Python/C with bounds, or OR-Tools CP-SAT |
| Constraint puzzles | nonogram with missing runs, killer-style cages, seating, causal order | CP-SAT, enumerating all solutions to confirm uniqueness |
| Data recovery | Reed-Solomon-style stripes, XOR parity, RLE bit planes, hash-chained logs | decode, then check the stated CRC or SHA-256 |
| Geometry | 2-D/3-D datums, beacon trilateration, star plates, point clouds | vote for the transform, then trilaterate exactly with fractions |
| Assembly | tile mosaic, polyform cover, circular genome from reads | backtracking, de Bruijn unitigs with mate-pair checks |
| Classic DP | Viterbi, edit alignment, CYK parse, polygon triangulation | DP with lexicographic tie-breaks |

## Key Derivation & Decryption

```
key   = SHAKE256("AM" || u32be(k) || previous)
plain = zlib.inflate(ciphertext XOR key)
```

For record 1, `previous` is the dispatch string. After that it is the previous page's answers in printed order, joined by LF with no trailing newline. Every page is an HTML bulletin with two puzzles, with the data in `application/json` script blocks. A wrong answer makes inflate fail, so every answer is checked before you move on.

## Decryption Script

These are the team's working scripts, copied unchanged. Paths are hardcoded to `/root/map` and the uploaded image.

- [`map/`](map): reading the visible map and getting the first key, dumping the hidden records
- [`pages/`](pages): page decryption, per-page solvers, and reusable solvers in `gen.py`

Several pages were solved by calling `gen.py` functions from one-off commands that were not saved, so no single script solves all 60 pages from scratch.

## Result

Takeaways: a clean intermediate string that is rejected as the flag usually means another layer. When a format gives its own decryption scheme, the decryption is the answer checker. In a long chain, build reusable solvers from the start.

## Flag

`BYPASS_CTF{aster_meridian_4736c9080580fed527069271c3a36b3f}`
