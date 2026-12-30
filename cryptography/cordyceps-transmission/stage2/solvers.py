import itertools, random, hashlib
import numpy as np
P = 257
inv = lambda a, p=P: pow(a, p-2, p)
S = {}
def reg(name):
    def d(f): S[name] = f; return f
    return d

def mob(m, x):
    a, b, c, d = m
    if x == P: return a*inv(c) % P if c else P
    den = (c*x + d) % P
    return P if den == 0 else (a*x + b)*inv(den) % P
def mob_from(pts):  # solve a x + b - c x y - d y = 0 for 3 points, nullspace mod p
    M = [[x, 1, (-x*y) % P, (-y) % P] for x, y in pts]
    return nullvec(M)
def nullvec(M, p=P):
    M = [r[:] for r in M]; n = len(M[0]); piv = []; r = 0
    for c in range(n):
        k = next((i for i in range(r, len(M)) if M[i][c] % p), None)
        if k is None: continue
        M[r], M[k] = M[k], M[r]; iv = inv(M[r][c], p); M[r] = [v*iv % p for v in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c]: f = M[i][c]; M[i] = [(a - f*b) % p for a, b in zip(M[i], M[r])]
        piv.append(c); r += 1
    free = [c for c in range(n) if c not in piv]
    if len(free) != 1: return None
    v = [0]*n; v[free[0]] = 1
    for i, c in enumerate(piv): v[c] = (-M[i][free[0]]) % p
    return v

@reg("Projective Alphabet")
def projective(o, spec):
    J = o["observations.json"]; pr = J["probes"]; rnd = random.Random(3)
    for _ in range(5000):
        m = mob_from(rnd.sample(pr, 3))
        if not m or (m[0]*m[3] - m[1]*m[2]) % P == 0: continue
        if sum(mob(m, x) == y for x, y in pr) == len(pr) - 9: break
    a, b, c, d = m; mi = (d, (-b) % P, (-c) % P, a)
    return bytes(mob(mi, t) for t in J["target"]).decode()

@reg("Interaction Ghost")
def ghost(o, spec):
    J = o["samples.json"]; R = J["rows"]; nf = J["features"]; B = J["bound"]; good = len(R) - J["corrupt_rows"]
    X0 = np.array([[1] + r["features"] for r in R], float); y = np.array([r["output"] for r in R], float)
    rnd = random.Random(5); found = set()
    for i, j in itertools.combinations(range(nf), 2):
        X = np.c_[X0, X0[:, 1+i]*X0[:, 1+j]]
        for _ in range(1500):
            idx = rnd.sample(range(len(R)), 8)
            try: w = np.linalg.solve(X[idx], y[idx])
            except np.linalg.LinAlgError: continue
            wi = np.round(w)
            if abs(w - wi).max() > 1e-6 or abs(wi).max() > B or wi[-1] == 0: continue
            ok = np.abs(X @ wi - y) < 1e-6
            if ok.sum() == good: found.add((i, j, tuple(int(v) for v in wi), tuple(r["id"] for r, g in zip(R, ok) if not g))); break
    assert len(found) == 1, found
    i, j, w, bad = found.pop()
    return f"{i},{j}|{','.join(map(str, w))}|{','.join(sorted(bad))}"

import binascii, sys
def _variants_check(cands, o):
    """Return the hash-verified candidate, or the full list if the puzzle has no hash (run.py then
    keeps the one that opens the next folio)."""
    want = next((v["answer_sha256"] for v in o.values() if isinstance(v, dict) and "answer_sha256" in v), None)
    if want is None: return list(dict.fromkeys(cands))
    for c in cands:
        if hashlib.sha256(c.encode()).hexdigest() == want: return c
    return cands[0]

@reg("Unglossed Register")
def unglossed(o, spec):
    ex = o["compound-lexicon.json"]["examples"]; L = o["long-inscription.json"]
    syms = []
    for e in ex:
        for g in e["gloss"]:
            if g not in syms: syms.append(g)
    def ok(d):
        for e in ex:
            s = e["encoded"]; pos = 0
            for g in e["gloss"]:
                if g not in d: break
                if not s.startswith(d[g], pos): return False
                pos += len(d[g])
            else:
                if pos != len(s): return False
                continue
            # suffix check
            pos = len(s)
            for g in reversed(e["gloss"]):
                if g not in d: break
                if not s[:pos].endswith(d[g]): return False
                pos -= len(d[g])
        vals = list(d.values())
        return len(set(vals)) == len(vals) and not any(a != b and b.startswith(a) for a in vals for b in vals)
    order = sorted(syms, key=lambda g: -sum(e["gloss"].count(g) for e in ex))
    sols = []
    def bt(d):
        if len(sols) > 1: return
        if len(d) == len(syms): sols.append(dict(d)); return
        # pick an example with exactly one unknown if possible -> forced
        for e in ex:
            unk = [g for g in e["gloss"] if g not in d]
            if len(set(unk)) == 1 and e["gloss"].count(unk[0]) == 1:
                g = unk[0]; s = e["encoded"]; i = e["gloss"].index(g)
                pre = "".join(d[x] for x in e["gloss"][:i]); suf = "".join(d[x] for x in e["gloss"][i+1:])
                if not (s.startswith(pre) and s.endswith(suf)) or not 2 <= len(s)-len(pre)-len(suf) <= 4: return
                d[g] = s[len(pre):len(s)-len(suf)]
                if ok(d): bt(d)
                del d[g]; return
        g = next(x for x in order if x not in d)
        e = next(e for e in ex if e["gloss"][0] == g) if any(e["gloss"][0] == g for e in ex) else None
        cands = [e["encoded"][:k] for k in (2, 3, 4)] if e else None
        if cands is None:
            e = next(e for e in ex if g in e["gloss"]); i = e["gloss"].index(g)
            pre = "".join(d.get(x, "?") for x in e["gloss"][:i])
            cands = [e["encoded"][len(pre):len(pre)+k] for k in (2, 3, 4)] if "?" not in pre else []
        for c in cands:
            d[g] = c
            if ok(d): bt(d)
            del d[g]
    bt({})
    assert len(sols) == 1, len(sols)
    d = sols[0]; rev = {v: k for k, v in d.items()}
    s = L["encoded"]; out = []; cur = ""
    for ch in s:
        cur += ch
        if cur in rev: out.append(rev[cur]); cur = ""
    assert cur == "" and len(out) == L["symbol_count"], (cur, len(out))
    msg = "".join(out)
    print("  crc ok:", binascii.crc32(msg.encode()) == L["crc32"], file=sys.stderr)
    firstmsg = list(dict.fromkeys(msg))
    cands = [msg + "|" + ",".join(d[g] for g in order_) for order_ in (sorted(syms, key=lambda g: (g.isdigit(), g)), syms, sorted(syms), firstmsg, sorted(d, key=lambda g: d[g]))]
    return _variants_check(cands, o)

@reg("Eight-Lane Stegogram")
def stego(o, spec):
    J = o["observations.json"]; pr = J["probes"]
    perm, mask = [], 0
    for j in range(8):
        best = max(((sum(((y >> j) & 1) == (((x >> i) & 1) ^ m) for x, y in pr), i, m) for i in range(8) for m in (0, 1)))
        perm.append(best[1]); mask |= best[2] << j
    def logical(y):
        x = 0
        for j in range(8): x |= ((((y >> j) & 1) ^ ((mask >> j) & 1)) << perm[j])
        return x
    def ham(w):
        b = [0] + [(w >> i) & 1 for i in range(7)]
        s = (b[1]^b[3]^b[5]^b[7]) | (b[2]^b[3]^b[6]^b[7]) << 1 | (b[4]^b[5]^b[6]^b[7]) << 2
        if s: b[s] ^= 1
        return b[3] << 3 | b[5] << 2 | b[6] << 1 | b[7]
    nib = [ham(logical(y)) for y in J["channel"]]
    cands = [bytes(a << 4 | b for a, b in zip(nib[::2], nib[1::2])), bytes(b << 4 | a for a, b in zip(nib[::2], nib[1::2]))]
    return _variants_check([c.decode("latin1") for c in cands], o)

def gf2_solve(rows, rhs, n):
    """Solve over GF(2): rows are n-bit masks, rhs bits. Unique solution int, or None."""
    M = [r | (b << n) for r, b in zip(rows, rhs)]; piv = []; r = 0
    for c in range(n):
        k = next((i for i in range(r, len(M)) if (M[i] >> c) & 1), None)
        if k is None: return None
        M[r], M[k] = M[k], M[r]
        for i in range(len(M)):
            if i != r and (M[i] >> c) & 1: M[i] ^= M[r]
        r += 1
    if any(v >> n for v in M[r:]): return None
    return sum(((M[c] >> n) & 1) << c for c in range(n))

@reg("Binary Lattice")
def lattice(o, spec):
    J = o["binary-calibration.json"]; n = J["width"]; T = J["traces"]; F = J["max_faults_per_output_bit"]
    rnd = random.Random(11); masks, consts = [], []
    for j in range(n):
        for _ in range(4000):
            sm = rnd.sample(T, n + 1 + 4)
            sol = gf2_solve([x | (1 << n) for x, _ in sm], [(y >> j) & 1 for _, y in sm], n + 1)
            if sol is None: continue
            m, c = sol & ((1 << n) - 1), sol >> n
            bad = sum((bin(x & m).count("1") & 1) ^ c != (y >> j) & 1 for x, y in T)
            if bad <= F: masks.append(m); consts.append(c); break
        else: raise ValueError(f"bit {j}")
    out = []
    for y in J["capture"]:
        x = gf2_solve(masks, [((y >> j) & 1) ^ consts[j] for j in range(n)], n)
        out.append(format(x, "05x"))
    return ",".join(out)

@reg("Affine Transport")
def affine(o, spec):
    J = o["card.json"]; cap = o["capture.bin"]; cal = J["calibration"]
    a, b = max(((sum((a*x + b) % 256 == y for x, y in cal), a, b) for a in range(1, 256, 2) for b in range(256)))[1:]
    ai = pow(a, -1, 256); fb = J["initial_feedback"]; orig = bytearray()
    for e in cap:
        orig.append(((ai*(e - b)) % 256) ^ fb); fb = e
    assert hashlib.sha256(orig).hexdigest() == J["archive_sha256"], "digest"
    return orig[256:304].decode()

def ham74(nib):
    p = [0]*8; p[3], p[5], p[6], p[7] = (nib >> 3) & 1, (nib >> 2) & 1, (nib >> 1) & 1, nib & 1
    p[1] = p[3] ^ p[5] ^ p[7]; p[2] = p[3] ^ p[6] ^ p[7]; p[4] = p[5] ^ p[6] ^ p[7]
    return p[1:]
def ham74_dec(c):
    b = [0] + list(c); s = (b[1]^b[3]^b[5]^b[7]) | (b[2]^b[3]^b[6]^b[7]) << 1 | (b[4]^b[5]^b[6]^b[7]) << 2
    if s: b[s] ^= 1
    return b[3] << 3 | b[5] << 2 | b[6] << 1 | b[7]

@reg("Sheared Codebook")
def sheared(o, spec):
    cap = o["capture.json"]; cal = o["codebook-calibration.json"]; tr = cal["training"]
    perm, pol = [], []
    for k in range(7):
        sc, i, m = max((sum(ham74(n)[i] ^ m == w[k] for n, w in tr), i, m) for i in range(7) for m in (0, 1))
        perm.append(i); pol.append(m)
    assert sorted(perm) == list(range(7)), perm
    W = cap["word_count"]; tagmap = {t["tag"]: t["actual_plane"] for t in cal["plane_tags"]}
    planes = {tagmap[t]: cap["bits"][s*W:(s+1)*W] for s, t in enumerate(cap["planes"])}
    nibs = []
    for w in range(W):
        canon = [0]*7
        for k in range(7): canon[perm[k]] = int(planes[k][w]) ^ pol[k]
        nibs.append(ham74_dec(canon))
    data = bytes(a << 4 | b for a, b in zip(nibs[::2], nibs[1::2]))
    msg, crc = data[:-4], int.from_bytes(data[-4:], "big")
    assert binascii.crc32(msg) == crc, "crc"
    return f"{msg.decode()}|{','.join(map(str, perm))}|{''.join(map(str, pol))}"

@reg("Projection Calc")
def projection(o, spec):
    J = o["projection.json"]; w, h = J["width"], J["height"]; Ms = J["measurements"]; F = J["faults"]
    T = []
    for r in range(h): T.append(([1 if i // w == r else 0 for i in range(w*h)], J["row_totals"][r]))
    for c in range(w): T.append(([1 if i % w == c else 0 for i in range(w*h)], J["column_totals"][c]))
    At = np.array([t[0] for t in T], float); bt = np.array([t[1] for t in T], float)
    Am = np.array([m["mask"] for m in Ms], float); bm = np.array([m["reading"] for m in Ms], float)
    rnd = random.Random(2); sols = set()
    for it in range(6000):
        idx = rnd.sample(range(len(Ms)), 27)
        A = np.r_[At, Am[idx]]; b = np.r_[bt, bm[idx]]
        x, res, rank, _ = np.linalg.lstsq(A, b, rcond=None)
        if rank < w*h: continue
        xi = np.round(x)
        if abs(x - xi).max() > 1e-6 or xi.min() < 0 or xi.max() > J["max_cell"]: continue
        if not np.allclose(At @ xi, bt): continue
        good = np.isclose(Am @ xi, bm)
        if good.sum() == len(Ms) - F:
            sols.add(("".join(str(int(v)) for v in xi), ",".join(sorted(m["id"] for m, g in zip(Ms, good) if not g))))
            if sols and it > 1500: break
    assert len(sols) == 1, sols
    g, bad = sols.pop()
    return f"{g}|{bad}"

@reg("Exponent Ledger")
def expledger(o, spec):
    J = o["observations.json"]; p = J["p"]; tab = {}; v = 1
    for k in range(p - 1): tab.setdefault(v, k); v = v * 3 % p
    out = []
    for j, t in enumerate(J["target"]):
        g, y = J["calibration"][j % 8]
        e = tab[y] if g == 3 else None
        c = [ch for ch in range(32, 127) if pow(ch, e, p) == t]
        out.append(chr(c[0]) if len(c) == 1 else "?")
    return "".join(out)

def bitbus(pr, nb):
    perm, mask = [], 0
    for j in range(nb):
        _, i, m = max((sum(((y >> j) & 1) == (((x >> i) & 1) ^ m) for x, y in pr), i, m) for i in range(nb) for m in (0, 1))
        perm.append(i); mask |= m << j
    return perm, mask

@reg("Rotated Bit Bus")
def rotbus(o, spec):
    J = o["observations.json"]; perm, mask = bitbus(J["probes"], 32)
    def back(y):
        x = 0
        for j in range(32): x |= (((y >> j) & 1) ^ ((mask >> j) & 1)) << perm[j]
        return x
    def fwd(x): return sum((((x >> perm[j]) & 1) ^ ((mask >> j) & 1)) << j for j in range(32))
    c = [b"".join(f(t).to_bytes(4, "little") for t in J["target"]).decode("latin1") for f in (back, fwd)]
    return _variants_check(c, o)
