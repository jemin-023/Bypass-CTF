#!/usr/bin/env python3
"""Solve Marlene's Ledger from the challenge JSON alone.  Usage: python3 -I solve.py Marlenes_Ledger.json"""
import base64, hashlib, hmac, itertools, json, struct, sys, zlib

import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from util import solve_mod

d = json.load(open(sys.argv[1]))
lin, poly, crt, sub = d["calibration"]

# 1. linear register: solve each row from the probes where that output survived
p = lin["p"]
matrix = []
for row in range(lin["output_width"]):
    eq = [(x, y[row]) for x, y in lin["probes"] if y[row] is not None]
    matrix.append(solve_mod([e[0] for e in eq], [e[1] for e in eq], p))

# 2. damaged polynomial: try every 7-point subset, keep the fit with exactly 5 misses
p = poly["p"]; pts = poly["rows"]; k = poly["degree_bound"] + 1
found = set()
for S in itertools.combinations(range(len(pts)), k):
    coeff = solve_mod([[pow(pts[i][0], e, p) for e in range(k)] for i in S], [pts[i][1] for i in S], p)
    bad = [i for i, (x, y) in enumerate(pts) if sum(c * pow(x, e, p) for e, c in enumerate(coeff)) % p != y]
    if len(bad) == poly["corrupt"]:
        found.add((tuple(coeff), tuple(bad))); break
(coeff, bad), = found

# 3. residue seal (CRT)
N = 1
for m in crt["moduli"]: N *= m
seal = sum(r * (N // m) * pow(N // m, -1, m) for r, m in zip(crt["residues"], crt["moduli"])) % N

# 4. subset moments
p = sub["p"]
hits = [list(S) for S in itertools.combinations(range(len(sub["elements"])), 6)
        if [sum(pow(sub["elements"][i], e, p) for i in S) % p for e in range(1, 7)] == sub["moments_1_to_6"]]
assert len(hits) == 1, hits

answers = [matrix, [list(coeff), list(bad)], seal, hits[0]]
compact = json.dumps(answers, separators=(",", ":"))
token = hashlib.sha256(compact.encode("ascii")).hexdigest()
print("answers:", compact)
print("token:", token)

# sealed notebook
nb = d["notebook"]; salt = bytes.fromhex(nb["salt"]); import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from pages import SOLVERS, opener
prev = token
for page in nb["pages"]:
    n = page["number"]
    text = opener(page, prev, salt)
    if n == len(nb["pages"]):
        print(f"page {n}: sha256 OK")
        print("FLAG:", text)
        break
    prev = SOLVERS[n](json.loads(text) if text.lstrip().startswith("{") else text)
    print(f"page {n}: {prev[:120]}...")
