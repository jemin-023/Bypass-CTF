# Crosstalk

**Category:** Forensics · **Points:** 200

## Challenge Overview
Given `capture.pcap` and `dump.bin`. Recover the 16-byte key that left the network, then open the blob.

## Initial Insight
The capture holds 16 DNS queries. The query name hex-decodes to `not_the_real_channel`.
The high bytes of the transaction IDs spell `USE_THE_LOW_IDS!`.

## Key Derivation & Decryption
Key = the low byte of each transaction ID, in packet order:
`3285e642a1affbbb46ffa9749cebe34a`.
Keystream = SHA-256(key + b"CTR" + i as 4-byte big-endian), XORed with `dump.bin`.
The flag sits in the middle of otherwise random-looking bytes, so search the whole output for it.

## Decryption Script
`solve.py`: `python3 solve.py capture.pcap dump.bin`

## Flag
`BYPASS_CTF{dns_txid_br34dcrumb_n0_s1gn4tur3_cr0ss_4rt1f4ct}`
