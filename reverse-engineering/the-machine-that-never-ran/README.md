# The Machine That Never Ran

**Category:** Reverse Engineering · **Points:** 250

## Challenge Overview

A gear-machine program that runs 7 turns internally and then checks your submitted answer against the tray it computes. Get the expected tray right and it prints the flag.

## Initial Insight

You don't actually have to reverse the gear rules by hand. The program runs all 7 turns itself and then compares your answer to the tray it expects. Stopping it right at that comparison and reading out the expected tray hands you the answer directly.

## Approach

1. Load the program under a debugger (`gdb`) and let it run its 7 turns.
2. Break at the answer check and dump the expected tray the program computed:
   ```
   100331
   301132
   22303.
   222210
   3010.0
   ```
3. Feed that tray back in as the answer; the program prints the flag.

## Key Derivation & Decryption

The flag is gated only by matching the program's internally-computed tray. Reading the expected tray at the comparison point (via `gdb`) bypasses needing the gear mechanics at all.

## Decryption Script

No code was saved for this challenge.

## Result

Submitting the dumped tray made the program print the flag.

## Flag

`BYPASS_CTF{the_machine_that_never_ran_remembers_who_moved_first}`
