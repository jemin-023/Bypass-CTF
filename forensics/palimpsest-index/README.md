# Palimpsest Index

**Category:** Forensics · **Points:** 250

## Challenge Overview

A damaged FEDRA disk image (`archive.bin`, ~2.2 MB) with its own on-disk format notes. Rebuilding the scattered sectors recovers a dispatch code, which opens a second layer of 61 sealed stages ending in the flag.

## Initial Insight

The image uses `HIX2`/`PLF2` sectors with the CRC placed right after the fields. Chaining 24 genuine records back from the anchor in sector 0 yields `D` chunks that zlib-inflate to a dispatch code. That code is the `prev_answer` for a 61-stage sealed chain.

## Approach

1. Rebuild the sectors in order and walk the 24-record chain back from the anchor (`l1.py`) → dispatch code; write out the `PLX4` streams (`plx.pkl`).
2. Open stages 1–61 with the dispatch code. Each stage key = `SHAKE256(PI | seq | previous stage's answers)`, and the zlib stream must inflate, so a wrong answer cannot unlock the next stage.
3. Stage 61 is the challenge's own terminal "UTF-8 flag".

## Key Derivation & Decryption

- Stage key = `SHAKE256(PI | seq | prev answers)`; body must zlib-inflate → self-verifying chain, no guessing possible.
- Stages 1–40 are distinct puzzles (`s01`…`s39` + `auto.py`); stages 40–60 repeat the same puzzle families with new data (`auto.py N`, driven by `loop.sh`).
- Traps noted: the Textile Codec runs repeat the MTF **index**, not the symbol; several stages (state bus / ledger) carry decoy models where the majority model is **not** the genuine one.

## Decryption Script

The scripts are the saved solving files, copied unchanged. They expect to run in `/root` with `archive.bin` in `/root/w`.

- [`solvers/l1.py`](solvers/l1.py) — sector rebuild, 24-record chain → dispatch
- [`solvers/dec.py`](solvers/dec.py) — stage opener (answers joined by LF)
- [`solvers/auto.py`](solvers/auto.py), [`solvers/loop.sh`](solvers/loop.sh) — bulk stage runner
- [`solvers/s01.py`](solvers/s01.py) … one per stage

## Result

Full chain re-run from `archive.bin` gave identical `answers.json` and the same flag; all 61 stages open.

## Flag

`BYPASS_CTF{palimpsest_index_3728eedc6adafdd0ff6359cb547e105e}`
