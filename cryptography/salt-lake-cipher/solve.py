#!/usr/bin/env python3
"""Salt Lake Cipher - full solver.
Usage: python3 -I /home/Jemin/bench/crypto/saltlake/solve.py /path/to/Salt_Lake_Cipher.json
Stage A: 44 chained puzzle pages (A01..A44), each answer keys the next page (SHA-256 digest checked);
         page 45 is the archive token that unseals `sealed_archive` (SHA-256 checked).
Stage B: FC9 instrument in the archive -> prime 65539, tag/export lines, sum/product RS decode,
         polynomial pair -> packed dispatch string (CRC32 checked).
Stage C: 18 folios of cryptograms (SHAKE256 keystream keyed by previous answers); entry 19 is the flag.
"""
import sys, os, json, base64, hashlib, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lib import open_page, stream_xor, canon
import solvers
from fc9 import solve_stream
from chain2 import run

def stage_a(j):
    rec = j['first_experiment']; pages = {e['number']: e for e in j['sealed_experiments']}; n = 1
    while True:
        cands = getattr(solvers, 's_' + rec['id'])(rec['observations'])
        pt = None
        for cnd in cands:
            pt = open_page(cnd, pages[n + 1])
            if pt is not None: break
        assert pt is not None, rec['id']
        n += 1
        if n == max(pages): return pt
        rec = json.loads(pt)

def stage_b(arc):
    p = 65539   # bench: unique prime satisfying 15/18 register tests (3 decoys)
    assert sum((a * b + c) % p == d for a, b, c, d in arc['bench']) == len(arc['bench']) - 3
    polys = []
    for s in arc['streams']:
        F, G, _ = solve_stream(s, p); polys += [F, G]
    from itertools import permutations
    tb = lambda P: b''.join(v.to_bytes(2, 'big') for v in P) if all(v < 65536 for v in P) else None
    for perm in permutations(range(4)):
        bs = [tb(polys[i]) for i in perm]
        if None in bs: continue
        b = b''.join(bs); L = int.from_bytes(b[:2], 'big')
        if 6 + L <= len(b) and zlib.crc32(b[2:2 + L]) == int.from_bytes(b[2 + L:6 + L], 'big'):
            return b[2:2 + L].decode()
    raise AssertionError('dispatch not found')

def main():
    j = json.load(open(sys.argv[1]))
    token = stage_a(j)
    d = j['sealed_archive']['descriptor']
    pt = stream_xor(hashlib.sha256(token).digest(), bytes.fromhex(d['nonce']), base64.b64decode(j['sealed_archive']['data']))
    arc = zlib.decompress(pt); assert hashlib.sha256(arc).hexdigest() == d['sha256']
    print('[A] 44 pages solved, archive unsealed (SHA-256 OK)', file=sys.stderr)
    arc = json.loads(arc)
    dispatch = stage_b(arc); print('[B] dispatch', dispatch, file=sys.stderr)
    flag = run(arc['archive'], dispatch, None, verbose=False)
    print(flag)

if __name__ == '__main__':
    main()
