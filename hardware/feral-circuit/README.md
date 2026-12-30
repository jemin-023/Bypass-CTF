# Feral Circuit

**Category:** Hardware · **Points:** 200

## Challenge Overview

A VCD logic-analyzer capture (`Feral_Circuit.vcd`, 14,611,314 bytes, 395,068 lines) with signals `CLK` (1-bit `A`), `MODE` (2-bit `B`), `REF` (8-bit `C`), `BUS` (8-bit `D`), and `ARCHIVE` (256-bit `E`). The `$comment CONTROL` header defines a 55-record `FWR3` chain under domain `"FC"`.

## Initial Insight

`MODE 0` provides known logical/physical `(REF, BUS)` calibration pairs with 11 faulty probe bits total. Recovering the exact 8-bit permutation and polarity mask from `MODE 0` decodes the `MODE 1` dispatch byte stream, which seeds the `SHAKE256("FC")` chain over the `MODE 2` archive words.

## Approach

1. Parse the VCD header (`$comment CONTROL`) and sample `MODE`, `REF`, `BUS`, and `ARCHIVE` on rising edges of `CLK`.
2. Use `MODE 0`'s 80 `(REF, BUS)` calibration pairs to recover the fixed bit permutation and inversion mask despite the 11 faulty probe bits.
3. Unmap the 57 `MODE 1` `BUS` bytes to obtain the dispatch string and check its CRC32 (`1085955926`).
4. Concatenate the 49,245 `MODE 2` 256-bit big-endian words, truncate to `1,575,824` bytes, split into 55 length-prefixed ciphertexts, and solve records 1–54 to decrypt record 55.

## Key Derivation & Decryption

### Stage 1: VCD transport recovery

- Rising-edge `CLK` counts: `MODE 0` = 80 pairs, `MODE 1` = 57 bytes, `MODE 2` = 49,245 256-bit words.
- Recovered `phys_bit -> (log_bit, inv)` mapping (11 faulty probe bits total):

```
{0: (0,0), 1: (3,0), 2: (5,0), 3: (6,0), 4: (2,1), 5: (1,1), 6: (7,1), 7: (4,0)}
```

- Unmapped `MODE 1` `BUS` bytes (57 bytes, CRC32 `1085955926` matched):

```
DISPATCH-A0E25A9E8A60280987624EA7041BD051F20C1DBC90B6F84E
```

- `MODE 2` truncated to `1,575,824` bytes unpacks into 55 `u32be` length-prefixed ciphertext records.

### Stage 2: 55-record `FWR3` chain

```
key   = SHAKE256("FC" || u32be(seq) || previous_utf8)
plain = zlib.inflate(ciphertext XOR key)
```

Each plaintext holds `FWR3` magic followed by repeated `SPEC`/`DATA` chunks (`u32be` length | bytes). Records 1–54 each carry two puzzles (108 sub-problems total), solved sequentially in Python with compiled C helpers for search-heavy steps.

## Puzzle Types

| Family | Representative tasks |
|---|---|
| Robust algebra & fields | Frozen Recurrence, Resonance Kernel, Circular Multiplication over `F257`, Congruence Matrix, Integer Lifts, Interaction Ghost, Phase Mesh, Ghost Instrument, Parity Cathedral: Twin Choirs over `F65537` (Tonelli–Shanks poly sqrt) |
| Combinatorics & optimisation | Coupled Placement (QAP), Single-Pass Itinerary (Held–Karp TSP), Interference Spectrum (4-coloring branch-and-bound), Factory Interlock (job-shop), Threefold Budget (3-D knapsack), Causal Order (chronology) |
| VMs, logic & data recovery | Packed Oracle, Halfword Machine, Projection Calc, Triangular Function (T-function), Archive of Echoes (dual-revision RLE/XOR-delta chain) |
| Geometry | Glass Orchard: False Plates (BMP fiducial lattice) |

Record 54's answers decrypt record 55 (58 bytes) directly to the UTF-8 flag.

## Decryption Script

No code was saved for this challenge; the steps above are the record of the solve.

## Result

The recovered bit map matches `anchor_crc32 = 1085955926`, and all 54 double-puzzle records chain cleanly to decrypt record 55 to the flag.

## Flag

`BYPASS_CTF{feral_circuit_73fbfc602356d5cc79253748c5511ec1}`
