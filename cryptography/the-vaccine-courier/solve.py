#!/usr/bin/env python3
"""Vaccine Courier solver. Usage: python3 -I solve.py /path/to/The_Vaccine_Courier.dat
Decodes the 5 VAC4 records (extended Hamming, affine Boolean/RM code, binary basis code, Viterbi,
Reed-Solomon-style robust interpolation) into the native token, then solves the 21 sealed notebook puzzles
in turn; each answer keys the next note (zlib + SHA-256 checked). Note 22's plaintext is the flag."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chain
pt = chain.main(sys.argv[1])
flag = pt.decode().strip()
assert re.fullmatch(r'BYPASS_CTF\{[^}]+\}', flag), flag
print(flag)
