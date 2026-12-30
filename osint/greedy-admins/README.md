# Greedy Admins?

**Category:** OSINT · **Points:** 150

## Challenge Overview

A payment screen with a price list: pay for a hint, or pay more for the flag. It shows a UPI QR code with the ID printed above it, and a riddle. Payments are not refunded.

## Initial Insight

The riddle says to look at what already sits in front of you, so the payment screen itself holds the answer and nothing needs to be paid.

## Approach

1. Decode the QR code, in case it hides a different name or a note.
2. Read the riddle against the UPI ID.

## Key Derivation & Decryption

The QR is white on black. With the colours inverted, OpenCV's QR reader gives:

```
upi://pay?pa=singh.make.me.richh@fam
```

It is a plain payment link with the same ID that is printed above the code. A quick strings check on the image found nothing useful (not a full steganography check).

The rest is reasoning on the riddle:

- "Handed down from his family" is the surname, so `singh` goes.
- "The road that starts where the name ends" is `@fam`, so that stays.
- "Change nothing" keeps the double `h` in `richh`.

The dot after `singh` goes too.

## Decryption Script

No script file or code was sent for this challenge. The only tool step was the QR decode described above (invert the colours, then OpenCV's QR reader).

## Result

The surname and its dot go, and the handle `@fam` stays.

## Flag

`BYPASS_CTF{make.me.richh@fam}`
