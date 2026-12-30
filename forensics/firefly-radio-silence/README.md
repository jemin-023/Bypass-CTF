# Firefly Radio Silence

**Category:** Forensics · **Points:** 150

## Challenge Overview

A WAV recording (`Firefly_Radio_Silence.wav`) that sounds like interference and static, but was carefully arranged: several brief signals recur, suggesting the damaged audio preserves more of the original message than it appears to.

## Initial Insight

The file is a nested chain. The outer WAV carries a `bCFG` spec that, once applied, unpacks an inner WAV; the inner WAV carries a dispatch key; and the low bits of the samples hold a 17-record cipher chain whose last record is the flag. The flag only decrypts if every earlier answer is exactly right.

## Approach

1. Read the `bCFG` chunk; undo the integer 2×2 channel mix of signal and interference.
2. Demodulate the 16 bursts, decode the `bDAT` chunk to a second WAV, and verify by SHA-256.
3. Demodulate the inner (keypad-tone) WAV to the dispatch key.
4. Carve the `nARC` record chain from the sample low bits and solve the 17 records in order.

## Key Derivation & Decryption

**Outer WAV.** The two channels are an integer 2×2 mix `[[3,1],[-2,4]]`, recovered from the calibration samples. Undoing it leaves 16 bursts in eight modulations — FSK, QAM, Walsh, PPM, multitone, PWM, PSK, chirp. Four training symbols per burst give its label map; the decoded bytes are the key to the `bDAT` chunk, which unpacks to a second WAV (SHA-256 matches).

**Inner WAV (DTMF keypad tones).** The tape runs 2.5% slow and packet symbols alternate between two lengths. A loud keypad tone masks a quieter one; the quiet one carries the data (the 16-symbol pilot gives its mapping). After Hamming(7,4) correction there are eight packets — two are decoys with valid *packet* checksums, exposed only by the *stream* checksum. Result:

```
DISPATCH-6BF8878E29E77858F898C3F0A5BF922B5544684FA871AB5C
```

**Record chain (`nARC`).** The low four bits of each sample hold 17 encrypted records. Records 1–16 each contain two puzzles whose answers unlock the next; record 17 is the flag.

## Decryption Script

No code was saved for this challenge; the steps above are the record of the solve.

## Puzzle Types

| Stage | Method |
|---|---|
| Channel de-mix | integer 2×2 inverse from calibration |
| 16 bursts | FSK / QAM / Walsh / PPM / multitone / PWM / PSK / chirp demodulation |
| Inner packets | slow-tape correction, masked-tone extraction, Hamming(7,4), stream checksum to drop 2 decoys |
| Records 1–16 | Huffman repair, spread spectrum, noisy linear systems, error-correcting polynomials, image steganography, Burrows–Wheeler recovery |
| Record 17 | flag |

## Result

The nested de-mix → demodulate → key → 17-record chain all check out; the final record holds the flag ("the static learned to sing").

## Flag

`BYPASS_CTF{7h3_57471c_l34rn3d_70_51n9}`
