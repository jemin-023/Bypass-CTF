#!/usr/bin/env python3
"""Cordyceps Transmission: full solve from the original .dat.
Usage: python3 -I solve_all.py [path/to/Cordyceps_Transmission.dat]
Stage 1 (solve.py) recovers out/archive.bin; stage 2 (stage2/run.py) walks all 20 folios and prints the flag."""
import os, sys, subprocess, shutil
here = os.path.dirname(os.path.abspath(__file__))
dat = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "extracted", "Cordyceps_Transmission.dat"))
work = os.path.join(here, "run_from_scratch"); shutil.rmtree(work, ignore_errors=True)
os.makedirs(os.path.join(work, "out"))
r = subprocess.run([sys.executable, "-I", os.path.join(here, "solve.py"), dat, os.path.join(work, "out")])
if r.returncode: sys.exit("stage 1 failed")
arc = os.path.join(work, "out", "archive.bin")
s2 = os.path.join(work, "stage2"); os.makedirs(s2)
r = subprocess.run([sys.executable, "-I", os.path.join(here, "stage2", "run.py"), arc], cwd=s2)
if r.returncode: sys.exit("stage 2 failed")
flag = open(os.path.join(s2, "flag.txt")).read()
print("\nFLAG:", flag, "\n(work dir:", work + ")")
