# Dead Air Hymn

**Category:** Steganography · **Points:** 200

## Challenge Overview

`Dead_Air_Hymn.wav`, an 8 kHz stereo PCM file. Besides audio it has the chunks `nrly` (modem spec), `nIDX` (chain spec) and `nARC` (payload).

## Initial Insight

Subtracting the two channels (L-R) exposes a DTMF signal that carries the first key.

## Approach

- RANSAC over GF(p) and GF(2) for data with false readings (rational functions, recurrences, parity maps).
- Unlabelled polynomial pairs: interpolate the sum and product, then take the polynomial square root of the discriminant.
- Reversible VMs: try all 5040 opcode mappings, match register columns to recover the export order, then run the program backwards.
- Signal decoding: tone bins, chirp slopes (phase-independent matching), differential phase.
- BWT + move-to-front + run-length archive, Huffman burst repair, second-order cellular automaton rewind.

## Key Derivation & Decryption

1. **RIFF chunks.** Besides audio, the file has `nrly` (modem spec), `nIDX` (chain spec) and `nARC` (payload).
2. **Audio to key.** Subtract the channels (L-R) to expose the DTMF signal.
   - The clock is stretched by 1.025, so a 600-sample symbol lasts 615 samples and the tones are divided by 1.025.
   - The 16-symbol pilot gives the hex-digit-to-tone mapping, which is scrambled.
   - Packets start with sync `DABCA1` and a 3-hex-digit byte length. Symbols alternate between 492 and 615 samples, and either can come first.
   - Undo the column interleave, correct Hamming(7,4), and check each packet's CRC32. Eight packets were found, with two duplicate indices, giving parts 0-5.
   - Join and inflate: `DISPATCH-E02E116A84FBD5D1175F53FBC32DDDEB1A55AD55EF66B762`.
3. **Payload.** Take the low nibble of each `nARC` u16 sample, high nibble first. This gives 55 length-prefixed ciphertexts.
4. **Chain.** Stage n is `zlib(plaintext) XOR SHAKE256("DH" || u32be(n) || previous)`, where `previous` is the prior stage's answers joined by LF. Stages 1-54 are puzzles. Stage 55 is the flag. A wrong answer fails to inflate, so each step checks itself.

## Decryption Script

No solving script for this challenge is in the team's files, so none is included here.

## Result

Stage 55 of the chain is the flag.

## Flag

`BYPASS_CTF{dead_air_hymn_1d946854842a069aa56e4dec90da72fb}`
