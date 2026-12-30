# Hollow Automaton

**Category:** Reverse Engineering · **Points:** 200

## Challenge Overview

`Hollow_Automaton.cvm`. `CVM3` with sections HEAD (a plaintext description of the format), ASMB, TRCE, PROG, TERM, ARCI (JSON describing the archive) and ARCV (55 encrypted records).

## Initial Insight

The traces pin down the unknown virtual machine, and its program can be run backwards from TERM to recover the first key. Rows 0, 11, 22, 33 and 44 of ASMB are decoys.

## Approach

1. Recover the VM encoding, export permutation and opcode order from the traces.
2. Reverse the program to get the dispatch string.
3. Walk the 55-record archive chain.

## Key Derivation & Decryption

### Stage 0: the CV3 VM and the dispatch string

- ASMB pairs give the physical encoding `phys = (b^0x9f, a^0xa3, op^0x5c)`. Rows 0, 11, 22, 33 and 44 are deliberately corrupted decoys.
- TRCE has 100 traces. Each export is a fixed permutation of the cells, with each cell XORed by its own key. I fitted the permutation and keys by majority vote over cells the trace never touches.
- Brute-forcing the opcode order against the traces gives 0=ROL, 1=ADD, 2=MUL, 3=MIX, 4=XOR, 5=XORMIX, 6=SWAP. All 100 traces match.
- I un-exported TERM and ran the 6500 PROG instructions in reverse (all are invertible). The result is the frame `CV|57|DISPATCH-152035707A662EA746BBDF89044EC6E2688DB81D7845FC40|crc32`, and the CRC checks out.

### Stages 1-55: the archive chain

- For record n, the keystream is `SHAKE256("HA" || u32be(n) || previous)`. XOR it with the ciphertext, then zlib-inflate to get a CVM4 record.
- For record 1, `previous` is the dispatch string. After that, it is the previous record's answers joined by LF.
- Most records contain two SPEC/DATA puzzle pairs. Early on I stored the TLVs in a dict, which dropped one of each pair. Because of that the record-2 key failed even though the route answer was correct.
- I solved most puzzle types with existing solvers for sibling challenges in the same family, matched by puzzle title. Glue scripts: `hchain.py`, `hchild.py`, `hauto.py`, `hfin.py`.
- New types I solved myself. Most data files include `answer_sha256`, which confirmed each answer:
  - Physical Instruction Bus: slot permutation plus XOR mask, opcode map found by brute force, program inverted.
  - Sparse Quadratic Instrument: RANSAC over GF(257).
  - Textile Codec (BWT and MTF): adapted from an existing solver.
  - Predicate Machine: modulus map found against the traces, then inverted.
  - Halfword Machine: brute-forced the 7! opcode maps, then inverted.
  - Noncommuting Operations: per-label (i, j, a, b) fitted by pairwise voting mod 65537, then inverted.
- Record 55 inflates to the UTF-8 flag.

## Decryption Script

No solving script for this challenge is in the team's files, so none is included here. The team's notes name `hchain.py`, `hchild.py`, `hauto.py` and `hfin.py`, which were left in a temporary folder from the solve.

## Result

Record 55 inflates to the flag.

## Flag

`BYPASS_CTF{hollow_automaton_02be89f94ee7acaa85671ca7c3b50e9f}`
