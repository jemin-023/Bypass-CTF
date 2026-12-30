#!/usr/bin/env python3
"""Jackson Gatekeeper solver. Usage: python3 -I solve.py /path/to/Jackson_Gatekeeper.bin
Runs the JGATE4 stack VM (opcodes inferred from calibration), hashes the terminal triples into the
native token, then solves the 20 sealed notebook puzzles in turn; each answer is the key for the next
note (wrong answers fail zlib + SHA-256 checks). Note 21's plaintext is the flag."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chain
pt = chain.main(sys.argv[1])
flag = pt.decode().strip()
assert re.fullmatch(r'BYPASS_CTF\{[^}]+\}', flag), flag
print(flag)
