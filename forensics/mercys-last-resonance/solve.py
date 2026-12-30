#!/usr/bin/env python3
"""Mercy's Last Resonance - full solver.

Usage: python3 -I /home/Jemin/bench/wave3/mercy/solve.py /path/to/Mercys_Last_Resonance.wav [outdir]

Stage 1: chirp-FSK pages (first 3,292,800 frames) -> RS(32,24) over F_257 -> zlib -> JSON spec.
Stage 2: 240 MIMO passes -> deconvolve 8 sources/bank -> fit sweep polynomials -> intersection
         edges -> unique route -> HMAC envelope -> "Cross-bank phase audit" JSON.
Stage 3: weighted min-disagreement selection (banded DP) -> envelope -> "polarity ledger" JSON.
Stage 4: 56-item subset sum (4-list MITM) -> polarity swaps -> final envelope -> flag.
Every envelope is checked against the SHA-256 given in the data.
"""
import sys, os, json, zlib, hashlib, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from demod import templates, rs_decode
from passes import parse_passes, recover_sources
from graph import mode_for, bank_coeffs, bank_edges
from route import find_routes, decrypt
from audit import solve_audit
from knap import solve_subset_sum


def ser(o):
    return json.dumps(o, separators=(',', ':'), ensure_ascii=True)


def read_wav(path):
    d = np.memmap(path, dtype=np.uint8, mode='r')
    head = bytes(d[:4096])
    p = 12; chunks = {}
    while p + 8 <= len(d):
        cid = bytes(d[p:p+4]); sz = struct.unpack('<I', bytes(d[p+4:p+8]))[0]
        chunks[cid] = (p + 8, sz); p += 8 + sz + (sz & 1)
    o, s = chunks[b'MRCY']; meta = json.loads(bytes(d[o:o+s]))['register']
    o, s = chunks[b'data']
    x = np.memmap(path, dtype='<i2', mode='r', offset=o, shape=(s // 4, 2))
    return meta, x


def stage1(meta, x):
    L = meta['symbol_frames']; SP = meta['symbols_per_page']; NP = meta['page_count']
    n0 = L * SP * NP
    z = (x[:n0, 0].astype(np.float32) + 1j * x[:n0, 1].astype(np.float32)).astype(np.complex64)
    Z = z.reshape(NP, SP, L)
    Tc = templates().conj().T.astype(np.complex64)
    pages = {}; fixed = 0
    for pg in range(NP):
        c1 = np.abs(Z[pg] @ Tc); c2 = np.abs(Z[pg].conj() @ Tc)   # conj = inverted quadrature
        s = [int(v) for v in (c1 if c1.max(1).sum() > c2.max(1).sum() else c2).argmax(1)]
        assert s[0] == meta['pilot']
        idx = s[1] + meta['page_index_radix'] * s[2]
        f, e = rs_decode(s[3:], k=meta['coefficient_count'])
        assert f is not None
        fixed += e; pages[idx] = f
    stream = bytes(sum((pages[i] for i in sorted(pages)), []))[:meta['compressed_bytes']]
    print(f'[1] {len(pages)} pages, {fixed} symbol errors corrected by RS', file=sys.stderr)
    return json.loads(zlib.decompress(stream)), n0


def stage2(spec, x, n0):
    ps = parse_passes(np.asarray(x[n0:], dtype=np.int64), spec)
    lat = spec['sweep_registry']['coefficient_lattice']; reg = spec['intersection_register']
    E = {}; C = {}
    for b in range(spec['acquisition']['banks']):
        S, res, _ = recover_sources(ps, b)
        assert res == 0
        mode = mode_for(spec, b)
        clock, rho, coefs, dev, _ = bank_coeffs(S, mode, lat)
        E[b] = bank_edges(b, mode, rho, coefs, reg, lat); C[b] = sorted(coefs)
        assert len(E[b]) == 4
        print(f'[2] bank {b:2d} mode {mode["mode"]} clock {clock:+d} rho {rho} lattice-dev {dev:.3f}', file=sys.stderr)
    routes, _ = find_routes(E, spec)
    assert len(routes) == 1
    pt, ok = decrypt(routes[0], spec)
    assert ok
    print('[2] unique route found, audit envelope SHA-256 OK', file=sys.stderr)
    return json.loads(pt), E, C


def stage3(audit, E, C):
    best, seq = solve_audit(C, audit['rows'])
    assert best == audit['minimum_weighted_disagreement']
    mat = []
    for b, i in enumerate(seq):
        v = C[b][i]; e = next(e for e in E[b] if v in (e[3], e[4]))
        mat.append([b, e[1], e[2], v, e[4] if v == e[3] else e[3], e[5], e[6], e[7], e[8], e[9]])
    pt, ok = decrypt(mat, {'sealed_audit': audit['sealed_polarity_ledger']})
    assert ok
    print(f'[3] min disagreement {best}, selection {seq}, ledger SHA-256 OK', file=sys.stderr)
    return json.loads(pt)


def stage4(ledger, E):
    ent = []
    for b in sorted(E):
        ent += sorted(E[b])[:3 if b < 8 else 2]
    w = [int.from_bytes(hashlib.sha256(ser(e).encode()).digest()[:24], 'big') for e in ent]
    sols = solve_subset_sum(w, int(ledger['checksum_decimal']), kbits=11)
    assert len(sols) == 1
    mat = []
    for e, bt in zip(ent, sols[0]):
        e = list(e)
        if bt: e[3], e[4] = e[4], e[3]
        mat.append(e)
    pt, ok = decrypt(mat, {'sealed_audit': ledger['final_envelope']})
    assert ok
    print(f'[4] polarity bits {"".join(map(str, sols[0]))}, final SHA-256 OK', file=sys.stderr)
    return pt.decode()


def main():
    path = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else None
    meta, x = read_wav(path)
    spec, n0 = stage1(meta, x)
    audit, E, C = stage2(spec, x, n0)
    ledger = stage3(audit, E, C)
    flag = stage4(ledger, E)
    if out:
        os.makedirs(out, exist_ok=True)
        for name, obj in (('stage1_spec.json', spec), ('stage2_audit.json', audit), ('stage3_ledger.json', ledger)):
            json.dump(obj, open(os.path.join(out, name), 'w'), indent=1)
    print(flag)


if __name__ == '__main__':
    main()
