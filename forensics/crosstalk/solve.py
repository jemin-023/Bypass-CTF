#!/usr/bin/env python3
"""Crosstalk: python3 solve.py capture.pcap dump.bin"""
import hashlib, re, struct, sys

pcap = open(sys.argv[1], "rb").read()
blob = open(sys.argv[2], "rb").read()

txids, off = [], 24
while off < len(pcap):
    incl = struct.unpack("<I", pcap[off + 8:off + 12])[0]
    frame = pcap[off + 16:off + 16 + incl]
    off += 16 + incl
    txids.append(frame[42:44])          # DNS transaction ID

print("high bytes:", bytes(t[0] for t in txids))
key = bytes(t[1] for t in txids)        # low bytes = key
print("key:", key.hex())

stream = b"".join(hashlib.sha256(key + b"CTR" + i.to_bytes(4, "big")).digest()
                  for i in range((len(blob) + 31) // 32))
plain = bytes(a ^ b for a, b in zip(blob, stream))
for m in re.finditer(rb"BYPASS_CTF\{[ -~]*?\}", plain):
    print("offset", m.start(), "of", len(plain), ":", m.group().decode())
