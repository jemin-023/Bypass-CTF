# Residual Signal

**Category:** Miscellaneous · **Points:** 250

## Challenge Overview

No attachment. The whole description is "Scroll UP/DOWN".

## Initial Insight

It means the custom red scrollbar on the event's home page. The scrollbar is painted with `/art/streak.png`, a 32×8192 picture, and a riddle in its metadata explains how to read it.

## Approach

1. Read a ledger from the first 128 rows.
2. Follow it to decode the rows below.
3. Reassemble the scrambled audio found there.
4. Read the flag from its spectrogram.

## Key Derivation & Decryption

1. **First 128 rows:** the two lowest bits of the blue channel, including transparent pixels, give a "FEDRA / QZ 26" ledger with instructions for the rest.
2. **Rows 128 and below:**
   - Each row starts at the sum of its opacity values mod 32.
   - Even rows read left to right, odd rows right to left.
   - The colour cycles red, green, blue with each pixel.
   - Each byte is the difference from the previous one, starting from 73.
   - The checksum matched (`4E82E224`).
3. **Scrambled audio:** the result held a WAV file cut into 16 shuffled pieces, with the odd-numbered ones reversed. Put back together, its checksum matched too (`CCE47224`).

## Decryption Script

No script was sent for this challenge, so none is included.

## Result

The spectrogram shows a firefly next to the flag text. The site accepted the flag.

## Flag

`BYPASS_CTF{DUSK_F4LLS_TW1CE}`
