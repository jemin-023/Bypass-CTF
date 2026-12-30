# Pittsburgh Checkpoint

**Category:** Reverse Engineering · **Points:** 150

## Challenge Overview

A custom virtual machine with nine modules, each with its own opcodes, wrapped around a second byte-level VM. Past the two VM layers is a chain of 17 puzzle records ending in the flag.

## Initial Insight

Layer one is a custom VM with nine modules; the interpreter can be rebuilt from the calibration records. It decrypts to a second, byte-level VM that must be run **backwards** to recover a dispatch. The export step of that second VM is the tricky part — not a per-byte mask or a plain permutation, but a fixed shuffle of the 80 cells plus an XOR mask.

## Approach

1. Rebuild the nine-module interpreter from the calibration records and run the programs to get the first key.
2. Decode the second layer's program (~6,500 valid instructions), work out its export step (fixed 80-cell shuffle + XOR mask), and run it backwards to recover the dispatch; its CRC matches.
3. The dispatch opens a chain of 17 puzzle records with two puzzles each; work through to the flag.

## Key Derivation & Decryption

- Layer 1: custom nine-module VM, interpreter rebuilt from calibration.
- Layer 2: byte-level VM run in reverse; export = fixed shuffle of 80 cells + XOR mask; dispatch CRC verifies.
- Final: 17-record sealed chain, two puzzles each, every answer unlocking the next.

## Decryption Script

No code was saved for this challenge.

## Result

Both VM layers cracked, the dispatch CRC matched, and the 17-record chain opened to the flag (last decryption re-run to confirm).

## Flag

`BYPASS_CTF{7h3_8r0k3n_9473_r3m3m83r5}`
