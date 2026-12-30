# The Last Witness

**Category:** Hardware · **Points:** 250

## Challenge Overview

An 8051 reverse-engineering challenge (`The_Last_Witness.zip`): a reader ROM (`reader.bin`), a code probe list (`code-probe.csv`) and two logic captures (`scope-1.vcd`, `scope-2.vcd`).

## Initial Insight

The ROM is scrambled, and the code probes pin the scrambling down. The captures carry I2C and UART traffic about memory that can only be rebuilt by combining it with what the ROM does.

## Approach

1. Recover the ROM descrambling from the probes.
2. Decode the captures and solve the RAM bytes as equations over GF(2).
3. Recover the last bytes, print the records and take their SHA-256.

## Key Derivation & Decryption

- `d.py` tries the address and data line permutations that agree with every probe and writes the candidate ROMs `rom0..5.bin`.
- `dec.py` decodes the VCD files into I2C and UART traffic; `solve.py`, `t1.py` and `t3.py` build the equations and constraints (`t2.py` is a diagnostic).
- `t4.py` solves for the RAM bytes and writes `mem.pkl`.
- `fin3.py` (with `fin.py`) recovers the remaining bytes and prints the records and the SHA-256.

Some constants (address map, ROM offsets) came from reading the disassembly by hand; `dis8051.py` is the team's small disassembler.

## Decryption Script

The team's solving files, copied unchanged. Unzip the challenge into `x/` next to a folder `s/` holding the scripts, then from `s/` run `python3 d.py`, `python3 t4.py`, `python3 fin3.py`.

- [`d.py`](d.py)
- [`dec.py`](dec.py)
- [`dis8051.py`](dis8051.py)
- [`fin.py`](fin.py)
- [`fin3.py`](fin3.py)
- [`solve.py`](solve.py)
- [`t1.py`](t1.py)
- [`t2.py`](t2.py)
- [`t3.py`](t3.py)
- [`t4.py`](t4.py)

## Result

A rerun of the scripts on the challenge files gave one solution: four complete groups (32 records, 384 bytes), hashed with SHA-256.

## Flag

`BYPASS_CTF{9a549df95f703b1ba88fcc1f1137edc48697ca629dc99dc12a2ce4c726b2729f}`
