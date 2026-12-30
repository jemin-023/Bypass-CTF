# WLF Courier Intercept

**Category:** Forensics · **Points:** 100

## Challenge Overview

A libpcap capture (`WLF_Courier_Intercept.pcap`). A field unit recorded fragments of a WLF courier's last communication; the task is to follow the genuine exchange until the concealed dispatch can be reconstructed.

## Initial Insight

The genuine traffic is mixed with decoy packets ("the empty channel"). Once the real IPv4/UDP exchange is reassembled and filtered, the payload is not one message but a 17-note chain in which each note, once recovered, is the key that decrypts the next.

## Approach

1. Parse the libpcap file and reassemble fragmented IPv4/UDP packets by `(src, dst, proto, id)` + fragment offset.
2. Filter the genuine exchange by CRC32 validation plus the epoch/sequence fields; discard the decoys.
3. Walk the 17-note chain. Verify every note by SHA-256, and confirm each by using it to decrypt the next.

## Key Derivation & Decryption

The reassembled stream is a chain of 17 notes. Each note is sealed with a different classical/coding technique and verified by a SHA-256 digest before it is used as the key material for the next:

- repeating-XOR masks recovered from calibration pairs
- Berlekamp–Welch decoding and GF(65537) arithmetic
- canonical Huffman codes
- Burrows–Wheeler transform + MTF
- Reed-Solomon shards
- Viterbi / convolutional decoding
- sequence-alignment dynamic programming
- circular convolution over F257
- HMAC-SHA256 key-chaining, then zlib

The flag is in note 17.

## Decryption Script

No code was saved for this challenge; the steps above are the record of the solve.

## Result

The decoys form the "empty channel"; only the CRC-valid, correctly-sequenced notes form the real chain. Decrypting all 17 in order yields the dispatch and its flag.

## Flag

`BYPASS_CTF{7h3_3mp7y_ch4nn3l_r3m41n5}`
