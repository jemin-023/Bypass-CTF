# The Last Exposure

**Category:** Steganography · **Points:** 100

## Challenge Overview

A handout `The_Last_Exposure.zip` containing `footage.avi` — forty seconds of a surveillance camera (Camera 07): an empty corridor with flickering lights. The transmission is fragmented, corrupted, and contaminated with false records; the authentic message must be recovered.

## Initial Insight

"The camera never blinked, but something between its memories changed." The `CAP` frame counter normally increments by one per frame; a handful of frames *reuse* an earlier `CAP` number. Those replays are where data is hidden — recoverable by differencing a replay against the original frame that shares its `CAP` id.

## Approach

1. Read the format and the hash-chain rules printed on the title/end cards.
2. Find every frame whose `CAP` counter repeats an earlier value (the replays).
3. Difference each replay against the original frame with the same `CAP` id to reveal the hidden text.
4. Follow the hash chain from the start tag to the end tag, discarding decoy branches.

## Key Derivation & Decryption

1. **Format.** `footage.avi` is uncompressed 8-bit grayscale, 960 frames @ 24 fps, no audio — so tiny pixel changes survive intact.
2. **Rules on the title card.** `SAME CAP-ID = SAME EXPOSURE`; start tag `9f07be62`; 5 blocks; `TAG = SHA256(PREV|NN|DATA)[0:8]`; the end card expects end tag `61c61436`.
3. **Find the replays.** Reading `CAP` on every frame shows 20 that reuse an earlier number.
4. **Reveal the text.** Subtracting the original same-`CAP` frame from each replay leaves faint hidden text with `SEQ`, `PREV`, `NEXT`, `DATA` fields.
5. **Remove decoys.** The 20 records include false branches (e.g. `th3_w4rd_w4s_n3v3r_3mpty`) that end on the wrong tag. Only one chain runs from start tag to end tag:

| Block | Replay frame ← original CAP | Data | Resulting tag |
|---|---|---|---|
| 01 | 249 ← 1240 | `BYPASS_CTF{` | `693a93d0` |
| 02 | 568 ← 1551 | `th3_c4m3r4_` | `84437af6` |
| 03 | 149 ← 1118 | `n3v3r_` | `8238ab5a` |
| 04 | 762 ← 1731 | `bl1nk3d` | `d52a77bc` |
| 05 | 414 ← 1376 | `}` | `61c61436` (matches the end card) |

## Decryption Script

Solved by frame-level analysis of the AVI (CAP-counter scan, same-CAP frame differencing, SHA-256 tag-chain walk). No standalone script was saved; the steps above are the record of the solve.

## Result

Exactly one replay chain runs from the start tag to the card's expected end tag `61c61436`; its five data blocks concatenate to the flag.

## Flag

`BYPASS_CTF{th3_c4m3r4_n3v3r_bl1nk3d}`
