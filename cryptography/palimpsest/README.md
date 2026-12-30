# Palimpsest

**Category:** Cryptography · **Points:** 150

## Challenge Overview

A mechanical cipher machine: a tree of wheels with calibration traces and sample messages. Recovering the exact stepping rule decrypts the final message, whose key opens the flag file.

## Initial Insight

Each keypress drives one wheel and the motion carries down the tree. The hard part is the rule that decides which child wheels follow and when a wheel steps backward — simple fixed-priority, typed-letter and window-based rules all fail to match every calibration trace.

## Approach

1. Rebuild each keypress of the sample messages from the calibration traces.
2. Pin down the carry rule: after the driven wheel steps, the motion goes **up** to the parent if the wheel lands on an engage position, otherwise **down** to the next child it hasn't visited yet.
3. That rule fits every calibration trace (including the one that broke earlier rules). Run the machine forward to decrypt the final message; its key opens the flag file.

## Key Derivation & Decryption

- Stepping rule: engage-position → carry to parent, else carry to next unvisited child. State is remembered between presses, which is why some wheels start stepping backward after the first keypress.
- The decrypted final message yields the key to the flag file; the file's integrity check passes.

## Decryption Script

No code was saved for this challenge.

## Result

The rebuilt machine matches every calibration trace and all sample messages; the final message decrypts, its key opens the flag file, and the integrity check passes.

## Flag

`BYPASS_CTF{the_quill_remembers_which_way_it_last_turned}`
