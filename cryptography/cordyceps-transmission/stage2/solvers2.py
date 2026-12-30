"""Folio 6+ solvers (registered into solvers.S)."""
import struct, zlib, hashlib
from collections import Counter
from solvers import reg

def _echo_parse(raw):
    out = []
    if len(raw) < 8: return out
    for rev in "AB":
        if rev == "A": tag, ordn, L, crc = struct.unpack("<BBHI", raw[:8])
        else: crc, ordn, tag, L = struct.unpack(">IBBH", raw[:8])
        pay = raw[8:]
        if L != len(pay) or L % 2: continue
        w = (tag ^ (ordn*29)) & 255; pay = bytes(b ^ w for b in pay)
        exp = bytearray(); ok = True
        for i in range(0, L, 2):
            cnt, val = (pay[i], pay[i+1]) if rev == "A" else (pay[i+1], pay[i])
            if cnt == 0: ok = False; break
            exp += bytes([val])*cnt
        if not ok: continue
        pt = bytearray(); prev = 0
        for d in exp: prev ^= d; pt.append(prev)
        if zlib.crc32(bytes(pt)) == crc: out.append((tag, ordn, crc, bytes(pt)))
    return out

def _chain(blocks, n, first_tag, tagof, ordok, terminal, sha, body=lambda b: b[3]):
    sols = []
    def dfs(pos, tag, ch):
        if len(sols) > 3: return
        if pos == n:
            if ch[-1][2] == terminal:
                arc = b"".join(body(b) for b in ch)
                if hashlib.sha256(arc).hexdigest() == sha: sols.append(ch[:])
            return
        for b in blocks:
            if b[0] == tag and ordok(b, pos): dfs(pos+1, tagof(b), ch+[b])
    dfs(0, first_tag, [])
    assert len(sols) == 1, len(sols)
    return sols[0]

@reg("Archive of Echoes: Broken Directory")
def echoes(o, spec):
    card = o["directory-card.json"]
    blocks = list({b for k, v in o.items() if k.startswith("fragments/") for b in _echo_parse(v)})
    ch = _chain(blocks, card["blocks"], 0, lambda b: b[2] & 255, lambda b, pos: b[1] == pos % 8,
                card["terminal_crc32"], card["archive_sha256"])
    return b"".join(b[3] for b in ch).decode()

def _ibwt(L, p):
    n = len(L); order = sorted(range(n), key=lambda i: (L[i], i))  # stable: F[j] = L[order[j]]
    out = bytearray(); j = p
    for _ in range(n):
        j = order[j]; out.append(L[j])
    return bytes(out)

@reg("Textile Codec")
def textile(o, spec):
    card = o["archive-card.json"]; cal = o["codec-calibration.json"]
    chars = cal["possible_characters"]; table = [None]*len(chars)
    for w in cal["witnesses"]:
        (v, k), = Counter(w["observations"]).most_common(1); assert k >= 3
        table[w["index"]] = v
    assert sorted(table) == sorted(chars), "MTF table incomplete"
    blocks = set()
    for k, raw in o.items():
        if not k.startswith("weaves/"): continue
        crc, size, tag = struct.unpack(">IHB", raw[:7]); rs = raw[7:]
        if len(rs) % 2: continue
        idx = []; ok = True
        for i in range(0, len(rs), 2):
            if rs[i] == 0: ok = False; break
            idx += [rs[i+1]]*rs[i]
        if not ok or len(idx) != size or max(idx) >= len(table): continue
        t = table[:]; L = bytearray()
        for i in idx: c = t.pop(i); L.append(c); t.insert(0, c)
        L = bytes(L)
        for p in range(size):
            pt = _ibwt(L, p)
            if zlib.crc32(pt) == crc and pt[2:3] == b"|" and pt[:2].isdigit():
                blocks.add((tag, int(pt[:2]), crc, pt))
    blocks = list(blocks)
    ch = _chain(blocks, card["parts"], 0, lambda b: b[2] & 255, lambda b, pos: True,
                card["terminal_crc32"], card["archive_sha256"], body=lambda b: b[3][3:])  # hash covers messages only
    # chunk indices: check they are in order (0- or 1-based)
    idxs = [b[1] for b in ch]
    assert idxs == list(range(idxs[0], idxs[0]+len(idxs))), idxs
    return "".join(b[3][3:].decode() for b in ch)

def gf2_all(rows, rhs, n, limit=64):
    """All solutions over GF(2) (rows are n-bit masks)."""
    M = [r | (b << n) for r, b in zip(rows, rhs)]; piv = []; r = 0
    for c in range(n):
        k = next((i for i in range(r, len(M)) if (M[i] >> c) & 1), None)
        if k is None: continue
        M[r], M[k] = M[k], M[r]
        for i in range(len(M)):
            if i != r and (M[i] >> c) & 1: M[i] ^= M[r]
        piv.append(c); r += 1
    if any(v >> n for v in M[r:]): return []
    free = [c for c in range(n) if c not in piv]; sols = []
    for fv in range(min(1 << len(free), limit)):
        x = sum(((fv >> i) & 1) << c for i, c in enumerate(free))
        for i, c in enumerate(piv):
            b = (M[i] >> n) & 1
            b ^= bin(M[i] & x & ((1 << n) - 1)).count("1") & 1
            x |= b << c
        sols.append(x)
    return sols

@reg("Parity-Coupled Permutation")
def paritycoupled(o, spec):
    import random
    from solvers import gf2_solve
    J = o["observations.json"]; T = J["probes"]; n = 32; rnd = random.Random(5)
    res = []
    for direction in (0, 1):  # probe = [x, y] or [y, x]
        TT = [(p[0], p[1]) if direction == 0 else (p[1], p[0]) for p in T]
        masks, consts = [], []
        for j in range(n):
            best = None
            for _ in range(3000):
                sm = rnd.sample(TT, n + 6)
                sol = gf2_solve([x | (1 << n) for x, _ in sm], [(y >> j) & 1 for _, y in sm], n + 1)
                if sol is None: continue
                m, c = sol & ((1 << n) - 1), sol >> n
                bad = sum((bin(x & m).count("1") & 1) ^ c != (y >> j) & 1 for x, y in TT)
                if bad <= 17: best = (m, c); break
            if best is None: break
            masks.append(best[0]); consts.append(best[1])
        if len(masks) < n: continue
        for w in [[]]:
            pass
        words = []
        for y in J["target"]:
            words.append(gf2_all(masks, [((y >> j) & 1) ^ consts[j] for j in range(n)], n))
        import itertools
        for combo in itertools.product(*words):
            s = b"".join(x.to_bytes(4, "little") for x in combo)
            try: res.append(s.decode("ascii"))
            except UnicodeDecodeError: pass
            if len(res) > 5000: break
    return res

@reg("Latent Channel")
def latent(o, spec):
    J = o["automaton.json"]; st = J["states"]; T = J["transition_cost"]; E = J["emission_cost"]
    obs = J["observations"]; N = len(st); L = len(obs); INF = float("inf")
    # g[t][j]: min cost from assigning state j at t through the end (incl. emission at t)
    g = [[INF]*N for _ in range(L)]
    for j in range(N): g[L-1][j] = E[j][obs[L-1]] if j == J["terminal"] else INF
    for t in range(L-2, -1, -1):
        for j in range(N):
            g[t][j] = E[j][obs[t]] + min(T[j][k] + g[t+1][k] for k in range(N))
    prev = J["start"]; tot = min(T[prev][j] + g[0][j] for j in range(N)); rem = tot; path = []
    for t in range(L):
        j = next(j for j in range(N) if T[prev][j] + g[t][j] == rem)
        rem -= T[prev][j] + E[j][obs[t]]; path.append(st[j]); prev = j
    return f"{tot}|{''.join(path)}"

@reg("Feedback Alphabet")
def feedback(o, spec):
    J = o["observations.json"]; Q = 251; res = []
    for d in (0, 1):
        pr = [(p[0], p[1]) if d == 0 else (p[1], p[0]) for p in J["probes"]]  # (m, c)
        votes = Counter()
        for i in range(1, len(pr[0][0])):
            for u in range(len(pr)):
                for v in range(u+1, len(pr)):
                    (m1, c1), (m2, c2) = pr[u], pr[v]
                    dc = (c1[i-1] - c2[i-1]) % Q
                    if dc: votes[((c1[i]-m1[i]) - (c2[i]-m2[i])) * pow(dc, Q-2, Q) % Q] += 1
        a = votes.most_common(1)[0][0]
        e = []
        for i in range(len(pr[0][0])):
            vs = Counter((c[i] - m[i] - (a*c[i-1] if i else 0)) % Q for m, c in pr)
            e.append(vs.most_common(1)[0][0])
        t = J["target"]; m = bytes((t[i] - e[i] - (a*t[i-1] if i else 0)) % Q for i in range(len(t)))
        try: res.append(m.decode("ascii"))
        except UnicodeDecodeError: pass
    return res

@reg("Column Cipher")
def column(o, spec):
    import itertools
    J = o["observations.json"]; res = []
    for d in (0, 1):
        pr = [(p[0], p[1]) if d == 0 else (p[1], p[0]) for p in J["probes"]]
        for perm in itertools.permutations(range(7)):
            S_ = {}; ok = True
            for pt, ct in pr:
                for b in range(0, len(pt), 7):
                    for j in range(7):
                        x, y = pt[b+perm[j]], ct[b+j]
                        if S_.setdefault(x, y) != y: ok = False; break
                    if not ok: break
                if not ok: break
            if not ok: continue
            Si = {v: k for k, v in S_.items()}
            if len(Si) != len(S_): continue
            t = J["target"]; out = [""]*len(t)
            for b in range(0, len(t), 7):
                for j in range(7):
                    out[b+perm[j]] = Si.get(t[b+j], "?")
            s = "".join(out)
            res += [s[:J["length"]], s]
    return res

def _modsolve(M, p):
    """Gauss-Jordan on augmented rows mod p; return solution rows or None if singular."""
    M = [r[:] for r in M]; n = len(M)
    for c in range(n):
        k = next((i for i in range(c, n) if M[i][c] % p), None)
        if k is None: return None
        M[c], M[k] = M[k], M[c]; iv = pow(M[c][c], p-2, p); M[c] = [v*iv % p for v in M[c]]
        for i in range(n):
            if i != c and M[i][c]: f = M[i][c]; M[i] = [(a - f*b) % p for a, b in zip(M[i], M[c])]
    return [r[n:] for r in M]

@reg("Prism Matrix")
def prism(o, spec):
    import random
    J = o["calibration.json"]; C = o["capture.json"]; q = J["modulus"]; n = 6
    perms = Counter(tuple(lab["canonical"].index(v) for v in lab["exported"]) for lab in J["channel_labels"])
    (pi, cnt), = perms.most_common(1); assert cnt == len(J["channel_labels"]) - J["label_faults"], perms
    unperm = lambda e: [e[pi.index(k)] for k in range(n)]  # exported[i] = canonical[pi[i]]
    S_ = [(s["id"], s["stimulus"], unperm(s["exported"])) for s in J["samples"]]
    rnd = random.Random(9)
    for _ in range(20000):
        sm = rnd.sample(S_, n + 1)
        sol = _modsolve([x + [1] + y for _, x, y in sm], q)  # rows: [x,1] -> y ; sol is (n+1) x n = [A^T; b]
        if sol is None: continue
        f = lambda x: [sum(x[i]*sol[i][j] for i in range(n)) + sol[n][j] for j in range(n)]
        bad = [i for i, x, y in S_ if [v % q for v in f(x)] != y]
        if len(bad) == J["sample_faults"]: break
    else: raise ValueError("prism ransac")
    AT = [r for r in sol[:n]]; b = sol[n]
    # invert: y = A x + b  -> x = A^{-1}(y-b); A[j][i] = AT[i][j]
    A = [[AT[i][j] for i in range(n)] for j in range(n)]
    Ai = _modsolve([A[r] + [int(r == c) for c in range(n)] for r in range(n)], q)
    prev = C["initial_feedback"]; out = []
    for blk in C["blocks"]:
        y = unperm(blk); d = [(y[j] - b[j]) % q for j in range(n)]
        x = [sum(Ai[i][j]*d[j] for j in range(n)) % q for i in range(n)]
        out += [(x[i] - prev[i]) % q for i in range(n)]; prev = y
    s = "".join(C["alphabet"][v] for v in out)
    cands = [s[:k] for k in range(len(s), 0, -1) if zlib.crc32(s[:k].encode()) == C["crc32"]]
    assert cands, "crc " + s
    return f"{cands[0]}|{','.join(sorted(bad))}"

@reg("Root Register")
def rootreg(o, spec):
    import numpy as np
    J = o["observations.json"]; p = J["p"]; co = J["coefficients"]
    x = np.arange(p, dtype=np.int64); acc = np.zeros(p, dtype=np.int64)
    for c in reversed(co): acc = (acc * x + c) % p
    roots = [int(r) for r in np.nonzero(acc == 0)[0]]
    assert len(roots) == 9, roots
    return ",".join(map(str, roots))

@reg("Anonymous Erasure Rows")
def erasure(o, spec):
    from common import interp, ev
    J = o["observations.json"]; p = J["p"]; X = dict(J["lane_calibration"])
    st = {}
    for s, lane, v in J["packets"]: st.setdefault(s, []).append((X[lane], v))
    lo, hi = [], []
    for s in sorted(st):
        pts = st[s]; co = interp(pts[:6]); assert all(ev(co, x) == y for x, y in pts), s
        assert len(co) == 6 and max(co) < 256
        lo.append(bytes(co)); hi.append(bytes(co[::-1]))
    out = []
    for blks in (lo, hi):
        try: out.append(b"".join(blks).decode("ascii"))
        except UnicodeDecodeError: pass
    return out

@reg("Phase Mesh")
def phasemesh(o, spec):
    J = o["phase-mesh.json"]; q = J["modulus"]; N = J["nodes"]; ix = {n: i for i, n in enumerate(N)}
    n = len(N); D = [[None]*n for _ in range(n)]
    for r in J["readings"]:
        a, b = ix[r["a"]], ix[r["b"]]; D[a][b] = r["delta"] % q; D[b][a] = (-r["delta"]) % q
    an = ix[J["anchor"][0]]; ph = [None]*n; ph[an] = J["anchor"][1] % q
    for v in range(n):
        if v == an: continue
        c = Counter({(ph[an] + D[an][v]) % q: 2})
        for w in range(n):
            if w not in (an, v): c[(ph[an] + D[an][w] + D[w][v]) % q] += 1
        ph[v] = c.most_common(1)[0][0]
    for _ in range(10):
        new = ph[:]
        for v in range(n):
            if v == an: continue
            new[v] = Counter((ph[u] + D[u][v]) % q for u in range(n) if u != v).most_common(1)[0][0]
        if new == ph: break
        ph = new
    bad = sorted(r["id"] for r in J["readings"] if (ph[ix[r["b"]]] - ph[ix[r["a"]]] - r["delta"]) % q)
    return ",".join(map(str, ph)) + "|" + ",".join(bad)

@reg("Carry Cipher")
def carry(o, spec):
    J = o["observations.json"]; q = J["p"]; res = []
    for d in (0, 1):
        pr = [(p[0], p[1]) if d == 0 else (p[1], p[0]) for p in J["probes"]]
        rows = []
        for xs, ys in pr:
            K = 0; c3 = 1  # S_i = c3*S0 + K
            for x, y in zip(xs, ys):
                rows.append(([x, 1, c3], (y - K) % q)); K = (3*K + 5*x + y) % q; c3 = 3*c3 % q
        sol = _modsolve([r + [v] for r, v in rows[:3]], q)
        if sol is None: sol = _modsolve([r + [v] for r, v in (rows[0], rows[1], rows[13])], q)
        a, b, S0 = (s[0] for s in sol)
        if not all((a*r[0] + b*r[1] + S0*r[2]) % q == v for r, v in rows) or a == 0: continue
        S = S0; out = []
        for y in J["target"]:
            x = (y - b - S) * pow(a, q-2, q) % q; out.append(x); S = (3*S + 5*x + y) % q
        if max(out) < 128: res.append(bytes(out).decode())
    return res

def _pinterp(pts, q):
    co = [0]*len(pts)
    for i, (xi, yi) in enumerate(pts):
        num = [1]; den = 1
        for j, (xj, _) in enumerate(pts):
            if j != i: num = [(a - xj*b) % q for a, b in zip([0]+num, num+[0])]; den = den*(xi-xj) % q
        f = yi*pow(den, q-2, q) % q; co = [(c + f*a) % q for c, a in zip(co, num)]
    return co
def _pev(co, x, q): return sum(c*pow(x, i, q) for i, c in enumerate(co)) % q

def _twin(pts, q, deg, nbad, rnd):
    """pts: [(x, (u, v))]. Recover two polys f<g (constant-first) and bad x list."""
    sp = [(x, (u+v) % q) for x, (u, v) in pts]
    for _ in range(50000):
        co = _pinterp(rnd.sample(sp, deg+1), q)
        ok = [i for i, (x, s) in enumerate(sp) if _pev(co, x, q) == s]
        if len(ok) == len(sp) - nbad: break
    else: raise ValueError("sum")
    s_co = co; cl = [pts[i] for i in ok]
    p_co = _pinterp([(x, u*v % q) for x, (u, v) in cl[:2*deg+1]], q)
    assert all(_pev(p_co, x, q) == u*v % q for x, (u, v) in cl)
    D = [0]*(2*deg+1)
    for i, a in enumerate(s_co):
        for j, b2 in enumerate(s_co): D[i+j] = (D[i+j] + a*b2) % q
    D = [(D[i] - 4*(p_co[i] if i < len(p_co) else 0)) % q for i in range(2*deg+1)]
    hl = next(r for r in range(1, q) if r*r % q == D[2*deg]); h = [0]*(deg+1); h[deg] = hl
    for k in range(deg-1, -1, -1):
        acc = sum(h[i]*h[deg+k-i] for i in range(k+1, deg) if k < deg+k-i < deg)
        h[k] = (D[deg+k] - acc) * pow(2*hl, q-2, q) % q
    i2 = pow(2, q-2, q)
    f = [(a + b2)*i2 % q for a, b2 in zip(s_co, h)]; g2 = [(a - b2)*i2 % q for a, b2 in zip(s_co, h)]
    assert all(sorted([_pev(f, x, q), _pev(g2, x, q)]) == sorted([u, v]) for x, (u, v) in cl)
    f, g2 = sorted([f, g2])
    return f, g2, sorted(pts[i][0] for i in range(len(pts)) if i not in ok)

@reg("Field of Mirrors")
def mirrors(o, spec):
    import random
    B = o["bench.json"]; M = o["mirrors.json"]; lo, hi = B["prime_interval"]
    isp = lambda n: n > 1 and all(n % k for k in range(2, int(n**.5)+1))
    T = B["register_tests"]
    good = [p for p in range(lo, hi+1) if isp(p) and sum((a*b+c) % p == r for a, b, c, r in T) == len(T) - B["register_faults"]]
    assert len(good) == 1, good
    q = good[0]; rnd = random.Random(4); TC = B["tag_calibration"]
    for _ in range(5000):
        (x1, t1), (x2, t2) = rnd.sample(TC, 2)
        if x1 == x2: continue
        g = (t1 - t2) * pow(x1 - x2, q-2, q) % q; bb = (t1 - g*x1) % q
        if g and sum((g*x + bb) % q == t for x, t in TC) == len(TC) - B["tag_faults"]: break
    else: raise ValueError("tag")
    gi = pow(g, q-2, q); deg = M["degree"]
    pts = [((r["tag"] - bb)*gi % q, r["pair"]) for r in M["rows"]]
    f, g2, badx = _twin(pts, q, deg, M["corrupted_pairs"], rnd)
    tail = "|" + ",".join(map(str, f)) + "|" + ",".join(map(str, g2)) + "|" + ",".join(map(str, badx))
    return [f"{q},{g},{bb}" + tail, f"{q},{gi},{(-bb*gi) % q}" + tail]

def _gmul(a, b):
    r = 0
    while b:
        if b & 1: r ^= a
        a <<= 1
        if a & 256: a ^= 0x11B
        b >>= 1
    return r
_GINV = [0] + [next(y for y in range(1, 256) if _gmul(x, y) == 1) for x in range(1, 256)]
def _gsolve(M):
    M = [r[:] for r in M]; n = len(M)
    for c in range(n):
        k = next((i for i in range(c, n) if M[i][c]), None)
        if k is None: return None
        M[c], M[k] = M[k], M[c]; iv = _GINV[M[c][c]]; M[c] = [_gmul(v, iv) for v in M[c]]
        for i in range(n):
            if i != c and M[i][c]: f = M[i][c]; M[i] = [a ^ _gmul(f, b) for a, b in zip(M[i], M[c])]
    return [r[n:] for r in M]

@reg("Extension Field Bus")
def extbus(o, spec):
    import random
    J = o["observations.json"]; n = len(J["target"][0]); rnd = random.Random(2); res = []
    for d in (0, 1):
        pr = [(p[0], p[1]) if d == 0 else (p[1], p[0]) for p in J["probes"]]
        A = []; b = []
        for j in range(n):
            for _ in range(4000):
                sm = rnd.sample(pr, n + 1)
                sol = _gsolve([x + [1, y[j]] for x, y in sm])
                if sol is None: continue
                co = [s[0] for s in sol]
                good = 0
                for x, y in pr:
                    v = co[n]
                    for k in range(n): v ^= _gmul(co[k], x[k])
                    good += v == y[j]
                if good >= len(pr) - 11: A.append(co[:n]); b.append(co[n]); break
            else: break
        if len(A) < n: continue
        Ai = _gsolve([A[r] + [int(r == c) for c in range(n)] for r in range(n)])
        out = []
        for y in J["target"]:
            dd = [y[j] ^ b[j] for j in range(n)]
            for i in range(n):
                v = 0
                for j in range(n): v ^= _gmul(Ai[i][j], dd[j])
                out.append(v)
        s = bytes(out).rstrip(b"\0")
        try: res.append(s.decode("ascii"))
        except UnicodeDecodeError: pass
    return res

@reg("Broken Telegraph: Lost Codebook")
def telegraph(o, spec):
    import itertools
    J = o["telegraph.json"]; pl = J["partial_lengths"]; miss = sorted(k for k, v in pl.items() if v is None)
    T = [int(c) for c in J["transmitted_bits"]]; n = len(T); L = J["lanes"]
    lane_len = [(n - k + L - 1)//L for k in range(L)]
    # transmitted index -> raw index
    mp = []
    for k in range(L): mp += [k + L*i for i in range(lane_len[k])]
    def bursts(w):
        s0, e0 = w
        for ln in J["burst_lengths"]:
            for s in range(s0, e0 - ln + 1): yield (s, ln)
    sols = []
    for perm in set(itertools.permutations(J["erased_length_multiset"])):
        lens = dict(pl); lens.update(zip(miss, perm))
        syms = sorted(lens, key=lambda c: (lens[c], c)); code = 0; prevl = lens[syms[0]]; dec = {}
        for c in syms:
            code <<= lens[c] - prevl; prevl = lens[c]; dec[(lens[c], code)] = c; code += 1
        if code > (1 << prevl): continue
        for b1 in bursts(J["burst_windows"][0]):
            for b2 in bursts(J["burst_windows"][1]):
                t = T[:]
                for s, ln in (b1, b2):
                    for i in range(s, s+ln): t[i] ^= 1
                raw = [0]*n
                for ti, ri in enumerate(mp): raw[ri] = t[ti]
                out = []; cur = 0; cl = 0; ok = True
                for bit in raw:
                    cur = cur*2 + bit; cl += 1
                    c = dec.get((cl, cur))
                    if c is not None:
                        out.append(c); cur = 0; cl = 0
                        if len(out) > J["plaintext_length"]: ok = False; break
                    elif cl > 9: ok = False; break
                if not ok or cl or len(out) != J["plaintext_length"]: continue
                s = "".join(out)
                if zlib.crc32(s.encode()) == J["crc32"]:
                    sols.append(f"{s}|{b1[0]}:{b1[1]},{b2[0]}:{b2[1]}|" + ",".join(f"{c}:{lens[c]}" for c in miss))
    return sols

@reg("Residue Chronicle")
def residue(o, spec):
    import itertools
    C = o["captures.json"]; K = o["channel-calibration.json"]; F = K["faults_per_channel"]
    cal = {}
    for ch in K["channels"]:
        p = ch["modulus"]; tv = ch["test_vectors"]; found = set()
        for (x1, y1), (x2, y2) in itertools.combinations(tv, 2):
            if (x1 - x2) % p == 0: continue
            g = (y1 - y2) * pow(x1 - x2, -1, p) % p; b = (y1 - g*x1) % p
            if g and b and sum((g*x + b) % p == y for x, y in tv) == len(tv) - F: found.add((g, b))
        assert len(found) == 1, (ch["channel"], found)
        cal[ch["channel"]] = (p, *found.pop())
    res = []
    for r in C["records"]:
        p, g, b = cal[r["channel"]]; res.append((r["channel"], p, (r["captured"] - b) * pow(g, -1, p) % p))
    sols = set()
    for bad in itertools.combinations(range(len(res)), C["faults"]):
        x, m = 0, 1
        for i, (_, p, v) in enumerate(res):
            if i in bad: continue
            x = x + m * ((v - x) * pow(m, -1, p) % p); m *= p
        if x < (1 << C["bit_limit"]) and hashlib.sha256(x.to_bytes(19, "big")).hexdigest() == C["sha256"]:
            sols.add(f"{x}|" + ",".join(sorted(res[i][0] for i in bad)))
    assert len(sols) == 1, sols
    return sols.pop()

@reg("Circular Multiplication")
def circmul(o, spec):
    J = o["observations.json"]; q = J["p"]; res = []
    for d in (0, 1):
        pr = [(p[0], p[1]) if d == 0 else (p[1], p[0]) for p in J["probes"]]
        n = len(pr[0][0]); ks = Counter()
        for x, y in pr:
            sol = _modsolve([[x[(i - j) % n] for j in range(n)] + [y[i]] for i in range(n)], q)
            if sol: ks[tuple(s[0] for s in sol)] += 1
        k, cnt = ks.most_common(1)[0]
        if cnt < 2: continue
        out = []
        for y in J["target"]:
            sol = _modsolve([[k[(i - j) % n] for j in range(n)] + [y[i]] for i in range(n)], q)  # y = x (*) k, symmetric
            out += [s[0] for s in sol]
        while out and out[-1] == 0: out.pop()
        if max(out) < 128: res.append(bytes(out).decode())
    return res

@reg("Weighted Syntax")
def wsyntax(o, spec):
    J = o["parse.json"]; t = J["terminals"]; n = len(t); res = []
    for leafmode in ("term", "zero", "idx"):
        best = {}
        for i in range(n):
            for s in J["symbols"]:
                lab = {"term": t[i], "zero": 0, "idx": i}[leafmode]
                best[(i, i+1, s)] = (J["leaf_costs"][s][t[i]], f"{s}({lab})")
        for ln in range(2, n+1):
            for i in range(n-ln+1):
                j = i + ln
                for P_, L_, R_, c in J["rules"]:
                    for k in range(i+1, j):
                        l = best.get((i, k, L_)); r = best.get((k, j, R_))
                        if l is None or r is None: continue
                        cand = (c + l[0] + r[0], f"{P_}({l[1]},{r[1]})")
                        cur = best.get((i, j, P_))
                        if cur is None or cand < cur: best[(i, j, P_)] = cand
        c, s = best[(0, n, J["root"])]; res.append(f"{c}|{s}")
    return res

@reg("Unwritten Parities")
def unwritten(o, spec):
    J = o["parity-card.json"]; W = J["width"]; N = W*W
    known = {int(k): v for k, v in J["known"].items()}; unk = [i for i in range(N) if i not in known]
    pos = {c: i for i, c in enumerate(unk)}; rows, rhs = [], []
    for pr in J["parities"]:
        m = 0; b = pr["parity"]
        for c in pr["cells"]:
            if c in known: b ^= known[c]
            else: m |= 1 << pos[c]
        rows.append(m); rhs.append(b)
    sols = gf2_all(rows, rhs, len(unk))
    assert len(sols) == 1, len(sols)
    full = dict(known); full.update({c: (sols[0] >> i) & 1 for i, c in enumerate(unk)})
    s = "".join(str(full[i]) for i in range(N)); assert zlib.crc32(s.encode()) == J["checksum"]
    return s

@reg("Triangular Function")
def triangular(o, spec):
    import itertools
    J = o["observations.json"]; W = J["width"]; pr = J["probes"]; model = []
    bit = lambda v, i: (v >> i) & 1
    for i in range(W):
        pairs = list(itertools.combinations(range(i), 2)) if i >= 2 else [None]
        found = []
        for pair in pairs:
            nv = i + 1 + (pair is not None)
            rows = []; rhs = []
            for x, y in pr:
                m = (x & ((1 << i) - 1)) | (1 << i)
                if pair: m |= (bit(x, pair[0]) & bit(x, pair[1])) << (i + 1)
                rows.append(m); rhs.append(bit(y, i) ^ bit(x, i))
            s = gf2_all(rows, rhs, nv)
            if len(s) == 1: found.append((pair, s[0]))
        assert len(found) == 1, (i, len(found))
        model.append(found[0])
    out = b""
    for y in J["target"]:
        x = 0
        for i, (pair, s) in enumerate(model):
            v = bit(y, i) ^ bit(s, i) ^ (bin(s & x & ((1 << i) - 1)).count("1") & 1)
            if pair: v ^= bit(s, i + 1) & bit(x, pair[0]) & bit(x, pair[1])
            x |= v << i
        out += x.to_bytes(3, "little")
    return out.rstrip(b"\0").decode("ascii")

def _ed(a, b):
    prev = list(range(len(b)+1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1): cur.append(min(prev[j]+1, cur[j-1]+1, prev[j-1]+(ca != cb)))
        prev = cur
    return prev[-1]

@reg("Scarred Inscription")
def scarred(o, spec):
    J = o["inscriptions.json"]; A = J["alphabet"]; L = J["original_length"]; out = []
    for rec in sorted(J["records"], key=lambda r: r["index"]):
        cps = rec["copies"]; base = sorted(cps, key=lambda c: -len(c))[0]
        if len(base) == L + 1: stage1 = {base[:k] + base[k+1:] for k in range(len(base))}
        elif len(base) == L - 1: stage1 = {base[:k] + ch + base[k:] for k in range(len(base)+1) for ch in A}
        else: stage1 = {base}
        sols = set()
        for s in stage1:
            for k in range(L):
                for ch in A:
                    t = s[:k] + ch + s[k+1:]
                    if t not in sols and zlib.crc32(t.encode()) == rec["crc32"] and all(_ed(t, c) <= 2 for c in cps):
                        sols.add(t)
        assert len(sols) == 1, (rec["index"], sols)
        out.append(sols.pop())
    return "".join(out)

@reg("Sequence Alignment")
def seqalign(o, spec):
    J = o["alignment.json"]; a = J["first"]; b = J["second"]; S_ = J["substitution"]; De = J["deletion"]; In = J["insertion"]
    n, m = len(a), len(b); INF = 10**9
    g = [[INF]*(m+1) for _ in range(n+1)]; g[n][m] = 0
    for i in range(n, -1, -1):
        for j in range(m, -1, -1):
            if i == n and j == m: continue
            v = INF
            if i < n: v = min(v, De[a[i]] + g[i+1][j])
            if j < m: v = min(v, In[b[j]] + g[i][j+1])
            if i < n and j < m: v = min(v, S_[a[i]][b[j]] + g[i+1][j+1])
            g[i][j] = v
    i = j = 0; ops = []
    while (i, j) != (n, m):
        if i < n and De[a[i]] + g[i+1][j] == g[i][j]: ops.append("D"); i += 1
        elif j < m and In[b[j]] + g[i][j+1] == g[i][j]: ops.append("I"); j += 1
        else: ops.append("M"); i += 1; j += 1
    return f"{g[0][0]}|{''.join(ops)}"

@reg("Stripe Morgue")
def morgue(o, spec):
    import itertools
    from common import interp, ev
    card = o["rack-card.json"]; q = card["field"]; k = card["degree"] + 1; T = card["classification_tag_bytes"]; V = card["value_columns"]
    groups = {}
    for name, raw in o.items():
        if not name.startswith("shards/"): continue
        sid = name[7:].rsplit(".", 1)[0]; tag = raw[:T]; x = raw[T]
        vals = struct.unpack(f">{V}H", raw[T+1:T+1+2*V]); groups.setdefault(tag, []).append((sid, x, vals))
    chunks = {}; bad = []
    for tag, sh in groups.items():
        found = None
        for drop in itertools.combinations(range(len(sh)), card["corrupt_per_group"]):
            keep = [s for i, s in enumerate(sh) if i not in drop]; cos = []
            for c in range(V):
                pts = [(x, v[c]) for _, x, v in keep]; co = interp(pts[:k])
                if not all(ev(co, x) == y for x, y in pts): break
                cos.append(co)
            else:
                found = (drop, cos); break
        assert found, tag
        drop, cos = found; bad += [sh[i][0] for i in drop]
        data = bytes(cos[c][r] for r in range(k) for c in range(V))
        idx, ln = data[0], data[1]; txt = data[2:2+ln]
        assert zlib.crc32(data[:2+ln]) == struct.unpack(">I", data[2+ln:6+ln])[0], tag
        chunks[idx] = txt.decode()
    return "".join(chunks[i] for i in sorted(chunks)) + "|" + ",".join(sorted(bad))

@reg("Parity Cathedral: Twin Choirs")
def twinchoirs(o, spec):
    import random
    J = o["paired-shares.json"]; q = J["modulus"]
    pts = [(r["x"], tuple(r["unordered_pair"])) for r in J["rows"] if r["unordered_pair"] is not None]
    f, g, bad = _twin(pts, q, J["degree_each"], J["bad_pairs"], random.Random(6))
    return ",".join(map(str, f)) + "|" + ",".join(map(str, g)) + "|" + ",".join(map(str, bad))

@reg("Fractional Press")
def fpress(o, spec):
    from fractions import Fraction
    J = o["press.json"]; w = J["weights"]; A = J["alphabet"]; W = sum(w)
    t = Fraction(int(J["tag_hex"], 16), 1 << J["denominator_power"]); lo, wd = Fraction(0), Fraction(1); out = []
    cum = [0]
    for x in w: cum.append(cum[-1] + x)
    for _ in range(J["length"]):
        r = (t - lo) / wd * W
        k = max(i for i in range(len(w)) if cum[i] <= r)
        out.append(A[k]); lo += wd * Fraction(cum[k], W); wd = wd * Fraction(w[k], W)
    s = "".join(out); assert zlib.crc32(s.encode()) == J["crc32"]
    return s

@reg("Resonance Kernel")
def resonance(o, spec):
    import random
    C = o["impulse-calibration.json"]; R = o["shuffled-ring.json"]; n = C["kernel_length"]; Q = 1000003
    tr = C["trials"]; rnd = random.Random(8); lo, hi = C["coefficient_range"]; blo, bhi = C["bias_range"]
    sgn = lambda v: v - Q if v > Q//2 else v
    for _ in range(20000):
        sm = rnd.sample(tr, n)
        sol = _modsolve([[x % Q for x in s[1:]] + [1, (y - s[0]) % Q] for s, y in sm], Q)
        if sol is None: continue
        h = [1] + [sgn(v[0]) for v in sol[:n-1]]; b = sgn(sol[n-1][0])
        if not all(lo <= v <= hi for v in h) or not blo <= b <= bhi: continue
        if sum(sum(a*c for a, c in zip(h, s)) + b == y for s, y in tr) == len(tr) - C["faults"]: break
    else: raise ValueError("kernel")
    S_ = R["samples"]; sols = []
    for r in range(len(S_)):
        ys = S_[r:] + S_[:r]; m = list(R["history_oldest_first"]); out = []
        for y in ys:
            v = y - b - sum(h[k]*m[-k] for k in range(1, n))
            if not 32 <= v < 127: break
            m.append(v); out.append(v)
        else:
            s = bytes(out).decode()
            if zlib.crc32(s.encode()) == R["message_crc32"]: sols.append(s)
    assert len(sols) == 1, sols
    return sols[0] + "|" + ",".join(map(str, h + [b]))

@reg("Frozen Recurrence")
def frozen(o, spec):
    import random
    J = o["recurrence.json"]; q = J["modulus"]; d = J["order"]; rnd = random.Random(10)
    eqs = [([t[d-1-k] for k in range(d)], t[d]) for t in J["traces"]]  # newest-first
    for _ in range(20000):
        sol = _modsolve([r + [y] for r, y in rnd.sample(eqs, d)], q)
        if sol is None: continue
        c = [v[0] for v in sol]
        good = sum(sum(a*b for a, b in zip(c, r)) % q == y for r, y in eqs)
        if good >= len(eqs) * 3 // 4: break
    else: raise ValueError("rec")
    # full check: each trace, true evolution from seed differs from log in exactly one post-seed slot
    for t in J["traces"]:
        x = t[:d]
        for _ in range(len(t) - d): x.append(sum(c[k]*x[-1-k] for k in range(d)) % q)
        assert sum(a != b for a, b in zip(x[d:], t[d:])) == 1
    x = list(J["terminal_seed"])
    for _ in range(J["forecast_count"]): x.append(sum(c[k]*x[-1-k] for k in range(d)) % q)
    return ",".join(map(str, c)) + "|" + ",".join(map(str, x[d:]))

@reg("Numbered Shares")
def numshares(o, spec):
    import random
    J = o["observations.json"]; q = J["p"]; pts = []
    for a, b, y in J["shares"]:
        xs = [x for x in range(1, 101) if (x*x + 17*x + 9) % q == a and (x**3 + 3*x) % q == b]
        if len(xs) == 1: pts.append((xs[0], y))
    rnd = random.Random(12); res = set()
    for _ in range(40000):
        co = _pinterp(rnd.sample(pts, 12), q)
        if sum(_pev(co, x, q) == y for x, y in pts) >= len(pts) - 9:
            res.add(",".join(map(str, co)))
            if len(res) >= 1: break
    return list(res)

@reg("Mixed Radix")
def mixedradix(o, spec):
    J = o["observations.json"]; B = J["bases"]; n = len(B)
    def digits(N):
        out = []
        for b in B: out.append(N % b); N //= b
        return out
    D = [(digits(N), e) for N, e in J["probes"]]
    # exported[i] = digits[pi[i]]
    cand = [[k for k in range(n) if all(e[i] == d[k] for d, e in D)] for i in range(n)]
    assert all(len(c) == 1 for c in cand), cand
    pi = [c[0] for c in cand]; d = [0]*n
    for i, v in enumerate(J["target"]): d[pi[i]] = v
    N = 0
    for k in range(n-1, -1, -1): N = N*B[k] + d[k]
    return str(N)
