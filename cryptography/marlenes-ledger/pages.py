import base64, collections, hashlib, hmac, itertools, random, struct, zlib
from util import solve_mod

def opener(page, prev, salt):
    n = page["number"]; body = base64.b64decode(page["body"])
    key = hashlib.sha256(prev.encode() + salt).digest()
    stream = b""; ctr = 0
    while len(stream) < len(body):
        stream += hmac.new(key, struct.pack(">HI", n, ctr), hashlib.sha256).digest(); ctr += 1
    plain = zlib.decompress(bytes(a ^ b for a, b in zip(body, stream)))
    assert hashlib.sha256(plain).hexdigest() == page["sha256"], f"page {n} hash mismatch"
    return plain.decode()

def ev(d, name):
    return next(e["json"] for e in d["evidence"] if e["name"] == name)

def page1(d):
    cal, cap = ev(d, "calibration.json"), ev(d, "capture.json")
    p = cal["modulus"]
    # exported[j] = canonical[perm[j]]: majority vote over the label comparisons
    votes = collections.Counter(tuple(c["canonical"].index(v) for v in c["exported"]) for c in cal["channel_labels"])
    perm, count = votes.most_common(1)[0]
    assert count >= len(cal["channel_labels"]) - cal["label_faults"]
    def unperm(e):
        y = [0] * 6
        for j, v in enumerate(e): y[perm[j]] = v
        return y
    S = [(s["id"], s["stimulus"] + [1], unperm(s["exported"])) for s in cal["samples"]]
    rng = random.Random(1)
    while True:
        T = rng.sample(S, 7)
        try:
            W = [solve_mod([t[1] for t in T], [t[2][r] for t in T], p) for r in range(6)]
        except AssertionError:
            continue
        bad = [i for i, x, y in S if [sum(a * b for a, b in zip(W[r], x)) % p for r in range(6)] != y]
        if len(bad) == cal["sample_faults"]: break
    A = [w[:6] for w in W]; b = [w[6] for w in W]
    prev = cap["initial_feedback"]; out = ""
    for block in cap["blocks"]:
        c = unperm(block)
        u = solve_mod(A, [(c[i] - b[i]) % p for i in range(6)], p)
        out += "".join(cap["alphabet"][(u[i] - prev[i]) % p] for i in range(6))
        prev = c
    print("page 1 crc32 check:", zlib.crc32(out.encode()) == cap["crc32"], out)
    assert zlib.crc32(out.encode()) == cap["crc32"]
    return out + "|" + ",".join(sorted(bad))

def page2(d):
    r = ev(d, "recurrence.json"); p = r["modulus"]; k = r["order"]; tr = r["traces"]
    rng = random.Random(1)
    first = [(t[k-1::-1], t[k]) for t in tr]   # first recorded equation of each trace
    while True:
        T = rng.sample(first, k)
        try:
            c = solve_mod([a for a, _ in T], [b for _, b in T], p)
        except AssertionError:
            continue
        ok = lambda x, y: sum(a * b for a, b in zip(c, x)) % p == y
        if sum(ok(a, b) for a, b in first) >= len(first) * 0.7: break
    # every trace must be explained by exactly one altered post-seed value
    for t in tr:
        x = t[:k]
        for _ in range(len(t) - k):
            x.append(sum(a * b for a, b in zip(c, x[::-1][:k])) % p)
        assert sum(a != b for a, b in zip(x, t)) == 1
    x = list(r["terminal_seed"])
    for _ in range(r["forecast_count"]):
        x.append(sum(a * b for a, b in zip(c, x[::-1][:k])) % p)
    return ",".join(map(str, c)) + "|" + ",".join(map(str, x[k:]))

def page3(d):
    c = ev(d, "binary-calibration.json"); w = c["width"]; tr = c["traces"]
    rng = random.Random(1)
    bits = lambda v: [v >> i & 1 for i in range(w)]
    W = []
    for o in range(w):
        eq = [(bits(x) + [1], y >> o & 1) for x, y in tr]
        while True:
            T = rng.sample(eq, w + 1)
            try:
                s = solve_mod([a for a, _ in T], [b for _, b in T], 2)
            except AssertionError:
                continue
            if sum(sum(i * j for i, j in zip(s, a)) % 2 != b for a, b in eq) <= c["max_faults_per_output_bit"]:
                break
        W.append(s)
    out = []
    for y in c["capture"]:
        x = solve_mod([s[:w] for s in W], [(y >> o ^ W[o][w]) & 1 for o in range(w)], 2)
        out.append("%05x" % sum(b << i for i, b in enumerate(x)))
    return ",".join(out)

def page4(d):
    bench, mir = ev(d, "bench.json"), ev(d, "mirrors.json")
    lo, hi = bench["prime_interval"]; reg = bench["register_tests"]
    p, = [q for q in range(lo, hi + 1) if all(q % f for f in range(2, int(q ** .5) + 1))
          and sum((a * b + c - r) % q == 0 for a, b, c, r in reg) >= len(reg) - bench["register_faults"]]
    tc = bench["tag_calibration"]
    fits = set()
    for (x1, t1), (x2, t2) in itertools.combinations(tc, 2):
        g = (t2 - t1) * pow(x2 - x1, -1, p) % p; h = (t1 - g * x1) % p
        if sum((g * x + h - t) % p == 0 for x, t in tc) >= len(tc) - bench["tag_faults"]:
            fits.add((g, h))
    (g, h), = fits
    n = mir["degree"]
    rows = [((r["tag"] - h) * pow(g, -1, p) % p, sum(r["pair"]) % p, r["pair"][0] * r["pair"][1] % p) for r in mir["rows"]]
    powv = lambda x, m: [pow(x, e, p) for e in range(m)]
    val = lambda c, x: sum(a * b for a, b in zip(c, powv(x, len(c)))) % p
    rng = random.Random(1)
    while True:   # consensus fit of the symmetric sum
        T = rng.sample(rows, n + 1)
        S = solve_mod([powv(x, n + 1) for x, _, _ in T], [s for _, s, _ in T], p)
        good = [r for r in rows if val(S, r[0]) == r[1]]
        if len(good) >= len(rows) - mir["corrupted_pairs"]: break
    bad = sorted(r[0] for r in rows if r not in good)
    assert len(bad) == mir["corrupted_pairs"]
    R = solve_mod([powv(r[0], 2 * n + 1) for r in good], [r[2] for r in good], p)
    D2 = [((sum(S[i] * S[k - i] for i in range(max(0, k - n), min(k, n) + 1))) - 4 * R[k]) % p for k in range(2 * n + 1)]
    lead = next(v for v in range(1, p) if v * v % p == D2[2 * n])
    D = [0] * n + [lead]
    for i in range(n - 1, -1, -1):
        k = n + i
        cross = sum(D[j] * D[k - j] for j in range(i + 1, n))
        D[i] = (D2[k] - cross) * pow(2 * lead, -1, p) % p
    assert [sum(D[i] * D[k - i] for i in range(max(0, k - n), min(k, n) + 1)) % p for k in range(2 * n + 1)] == D2
    half = pow(2, -1, p)
    P = [(a + b) * half % p for a, b in zip(S, D)]; Q = [(a - b) * half % p for a, b in zip(S, D)]
    P, Q = sorted([P, Q])
    j = lambda v: ",".join(map(str, v))
    return f"{p},{g},{h}|{j(P)}|{j(Q)}|{j(bad)}"

def page5(d):
    g = ev(d, "phase-mesh.json"); p = g["modulus"]; a0, v0 = g["anchor"]; nodes = g["nodes"]
    diff = {}
    for r in g["readings"]:
        diff[r["a"], r["b"]] = r["delta"]; diff[r["b"], r["a"]] = -r["delta"] % p
    # start from anchor -> w -> v paths, then re-vote every node against all others
    ph = {a0: v0}
    for v in nodes:
        if v != a0:
            ph[v] = collections.Counter((v0 + diff[a0, w] + diff[w, v]) % p for w in nodes if w not in (a0, v)).most_common(1)[0][0]
    for _ in range(50):
        old = dict(ph)
        for v in nodes:
            if v != a0:
                ph[v] = collections.Counter((ph[w] + diff[w, v]) % p for w in nodes if w != v).most_common(1)[0][0]
        if ph == old: break
    bad = sorted(r["id"] for r in g["readings"] if (ph[r["b"]] - ph[r["a"]] - r["delta"]) % p)
    support = min(sum((ph[v] - ph[w] - diff[w, v]) % p == 0 for w in nodes if w != v) for v in nodes)
    print(f"page 5: {len(bad)} altered edges of {len(g['readings'])}; weakest node agrees with {support}/{len(nodes)-1}")
    return ",".join(str(ph[v]) for v in nodes) + "|" + ",".join(bad)

SOLVERS = {1: page1, 2: page2, 3: page3, 4: page4, 5: page5}

def crt(rs, ms):
    x, M = 0, 1
    for r, m in zip(rs, ms):
        x += M * ((r - x) * pow(M, -1, m) % m); M *= m
    return x, M

def page6(d):
    cap, cal = ev(d, "captures.json"), ev(d, "channel-calibration.json")
    res = {}
    for c in cal["channels"]:
        m, tv = c["modulus"], c["test_vectors"]
        fits = set()
        for (x1, y1), (x2, y2) in itertools.combinations(tv, 2):
            if (x2 - x1) % m == 0: continue
            g = (y2 - y1) * pow(x2 - x1, -1, m) % m; b = (y1 - g * x1) % m
            if sum((g * x + b - y) % m == 0 for x, y in tv) >= len(tv) - cal["faults_per_channel"]:
                fits.add((g, b))
        (g, b), = fits
        res[c["channel"]] = (g, b, m)
    obs = {r["channel"]: r["captured"] for r in cap["records"]}
    rs = {k: (obs[k] - b) * pow(g, -1, m) % m for k, (g, b, m) in res.items()}
    for bad in itertools.combinations(sorted(obs), cap["faults"]):
        good = [k for k in obs if k not in bad]
        x, _ = crt([rs[k] for k in good], [res[k][2] for k in good])
        if x < 2 ** cap["bit_limit"] and hashlib.sha256(x.to_bytes(19, "big")).hexdigest() == cap["sha256"]:
            return f"{x}|{','.join(bad)}"

SOLVERS[6] = page6

def page7(d):
    g = ev(d, "parse.json"); sym = g["symbols"]; t = g["terminals"]; n = len(t)
    T = [[{} for _ in range(n + 1)] for _ in range(n + 1)]
    for i, o in enumerate(t):
        T[i][i + 1] = {a: (g["leaf_costs"][a][o], f"{a}({o})") for a in sym}
    for w in range(2, n + 1):
        for i in range(n - w + 1):
            best = T[i][i + w]
            for k in range(i + 1, i + w):
                for a, l, r, c in g["rules"]:
                    cand = (T[i][k][l][0] + T[k][i + w][r][0] + c, f"{a}({T[i][k][l][1]},{T[k][i + w][r][1]})") if l in T[i][k] and r in T[k][i + w] else None
                    if cand and (a not in best or cand < best[a]):
                        best[a] = cand
    cost, tree = T[0][n][g["root"]]
    return f"{cost}|{tree}"

SOLVERS[7] = page7

def page8(d):
    o = ev(d, "observations.json"); w = o["width"]; pr = o["probes"]
    models = []
    for i in range(w):
        fits = []
        for pair in (list(itertools.combinations(range(i), 2)) if i >= 2 else [None]):
            A = [[1] + [x >> j & 1 for j in range(i)] + ([x >> pair[0] & x >> pair[1] & 1] if pair else []) for x, _ in pr]
            try:
                sol = solve_mod(A, [(x ^ y) >> i & 1 for x, y in pr], 2)
            except AssertionError:
                continue
            if not pair or sol[-1]:
                fits.append((pair, sol))
        assert len(fits) == 1, (i, len(fits))
        models.append(fits[0])
    raw = b""
    for y in o["target"]:
        x = 0
        for i, (pair, sol) in enumerate(models):
            f = sol[0]
            for j in range(i): f ^= sol[1 + j] & (x >> j)
            if pair: f ^= x >> pair[0] & x >> pair[1]
            x |= ((y >> i ^ f) & 1) << i
        raw += x.to_bytes(3, "little")
    msg = raw.rstrip(b"\0").decode()
    assert hashlib.sha256(msg.encode()).hexdigest() == o["answer_sha256"]
    return msg

SOLVERS[8] = page8

def page9(d):
    o = ev(d, "observations.json"); w = o["weights"]; target = int(o["sum"]); n = len(w); h = n // 2
    def subsets(ix):
        out = [(0, 0, ())]
        for i in ix:
            out += [(s + w[i], c + (i + 1) ** 3, S + (i,)) for s, c, S in out]
        return out
    right = collections.defaultdict(list)
    for s, c, S in subsets(range(h, n)):
        right[s].append((c, S))
    for s, c, S in subsets(range(h)):
        for c2, S2 in right.get(target - s, []):
            sel = S + S2
            if len(sel) == 15 and c + c2 == int(o["check"]):
                ans = ",".join(map(str, sel))
                if hashlib.sha256(ans.encode()).hexdigest() == o["answer_sha256"]:
                    return ans

SOLVERS[9] = page9

def page10(d):
    o = ev(d, "observations.json"); p = 251
    found = []
    for a in range(p):
        for P in range(5, 11):
            keys = [collections.Counter() for _ in range(P)]; first = collections.Counter()
            for m, c in o["probes"]:
                first[(c[0] - m[0]) % p] += 1
                for i in range(1, len(c)):
                    keys[i % P][(c[i] - m[i] - a * c[i - 1]) % p] += 1
            miss = sum(sum(k.values()) - k.most_common(1)[0][1] for k in keys)
            if miss <= 2:
                k = [x.most_common(1)[0][0] for x in keys]; c = o["target"]
                m = [(c[0] - first.most_common(1)[0][0]) % p]
                m += [(c[i] - k[i % P] - a * c[i - 1]) % p for i in range(1, len(c))]
                msg = bytes(m).decode("latin1")
                if hashlib.sha256(msg.encode()).hexdigest() == o["answer_sha256"]:
                    found.append(msg)
    return found[0]

SOLVERS[10] = page10

def page11(d):
    o = ev(d, "observations.json")
    for hi_is_L in (True, False):
        split = lambda v: (v >> 4, v & 15) if hi_is_L else (v & 15, v >> 4)
        join = lambda L, R: L << 4 | R if hi_is_L else R << 4 | L
        F, G, ok = {}, {}, True
        for x, y in o["probes"]:
            (L, R), (L2, R2) = split(x), split(y)
            ok &= F.setdefault(R, L ^ L2) == L ^ L2 and G.setdefault(L2, R ^ R2) == R ^ R2
        if not ok: continue
        m = []
        for y in o["target"]:
            L2, R2 = split(y); R = R2 ^ G[L2]; m.append(join(L2 ^ F[R], R))
        msg = bytes(m).decode("latin1")
        if hashlib.sha256(msg.encode()).hexdigest() == o["answer_sha256"]:
            return msg

SOLVERS[11] = page11

def page12(d):
    o = ev(d, "observations.json"); per, mods = [], []
    for t in o["tables"]:
        p, rows = t["p"], t["rows"]; sols = set()
        for T in itertools.combinations(rows, 5):
            try:
                s = solve_mod([r[:5] for r in T], [r[5] for r in T], p)
            except AssertionError:
                continue
            if sum((sum(a * b for a, b in zip(r, s)) - r[5]) % p != 0 for r in rows) == 3:
                sols.add(tuple(s))
        assert len(sols) == 1, (p, len(sols))
        per.append(sols.pop()); mods.append(p)
    ans = ",".join(str(crt([s[i] for s in per], mods)[0]) for i in range(5))
    assert hashlib.sha256(ans.encode()).hexdigest() == o["answer_sha256"]
    return ans

SOLVERS[12] = page12

def page13(d):
    o = ev(d, "observations.json"); p = int(o["p"]); pr = o["probes"]
    def fits(a, b, s0):
        for xs, ys in pr:
            S = s0
            for x, y in zip(xs, ys):
                if (a * x + b + S - y) % p: return False
                S = (3 * S + 5 * x + y) % p
        return True
    for a in range(1, p):
        for b in range(1, p):
            s0 = (pr[0][1][0] - a * pr[0][0][0] - b) % p
            if fits(a, b, s0):
                S = s0; m = []
                for y in o["target"]:
                    x = (y - b - S) * pow(a, -1, p) % p; m.append(x); S = (3 * S + 5 * x + y) % p
                msg = bytes(m).decode("latin1")
                if hashlib.sha256(msg.encode()).hexdigest() == o["answer_sha256"]:
                    return msg

SOLVERS[13] = page13

def page14(d):
    o = ev(d, "observations.json"); p = int(o["p"]); obs = o["observations"]; rng = random.Random(1)
    val = lambda c, x: (pow(x, 9, p) + sum(v * pow(x, e, p) for e, v in enumerate(c))) % p
    while True:
        T = rng.sample(obs, 9)
        try:
            c = solve_mod([[pow(x, e, p) for e in range(9)] for x, _ in T], [(y - pow(x, 9, p)) % p for x, y in T], p)
        except AssertionError:
            continue
        if sum(val(c, x) != y for x, y in obs) == 5: break
    ans = ",".join(str(x) for x in range(p) if val(c, x) == 0)
    assert hashlib.sha256(ans.encode()).hexdigest() == o["answer_sha256"]
    return ans

SOLVERS[14] = page14

def gmul(a, b):
    r = 0
    while b:
        if b & 1: r ^= a
        a <<= 1
        if a & 256: a ^= 0x11b
        b >>= 1
    return r

GM = [[gmul(a, b) for b in range(256)] for a in range(256)]
GINV = [0] + [GM[a].index(1) for a in range(1, 256)]

def solve_gf(A, b):
    n = len(A[0]); M = [r[:] + [v] for r, v in zip(A, b)]
    for c in range(n):
        piv = next((i for i in range(c, len(M)) if M[i][c]), None)
        assert piv is not None, "underdetermined"
        M[c], M[piv] = M[piv], M[c]
        M[c] = [GM[x][GINV[M[c][c]]] for x in M[c]]
        for i in range(len(M)):
            if i != c and M[i][c]:
                M[i] = [x ^ GM[M[i][c]][y] for x, y in zip(M[i], M[c])]
    assert not any(r[n] for r in M[n:]), "inconsistent"
    return [M[i][n] for i in range(n)]

def page15(d):
    o = ev(d, "observations.json"); pr = o["probes"]; k = len(pr[0][0]); W = []
    rng = random.Random(1)
    for row in range(k):
        eq = [(x + [1], y[row]) for x, y in pr]
        while True:   # eleven probes each carry one false cell
            T = rng.sample(eq, k + 1)
            try:
                sol = solve_gf([a for a, _ in T], [b for _, b in T])
            except AssertionError:
                continue
            wrong = 0
            for a, b in eq:
                v = 0
                for x, c in zip(a, sol): v ^= GM[x][c]
                wrong += v != b
            if wrong <= 11: break
        W.append(sol)
    m = []
    for y in o["target"]:
        m += solve_gf([w[:k] for w in W], [y[i] ^ W[i][k] for i in range(k)])
    msg = bytes(m).rstrip(b"\0").decode("latin1")
    assert hashlib.sha256(msg.encode()).hexdigest() == o["answer_sha256"]
    return msg

SOLVERS[15] = page15

def page16(d):
    o = ev(d, "observations.json"); p = int(o["p"]); found = collections.Counter()
    for s in o["probes"]:
        try:
            found[tuple(solve_mod([s[i - 9:i][::-1] for i in range(9, len(s))], s[9:], p))] += 1
        except AssertionError:
            pass
    c, count = found.most_common(1)[0]
    assert count == 11
    seq = list(o["terminal"])
    while len(seq) < 120:   # run backwards from the final 24 values
        newest = seq[8]; older = seq[:8][::-1]   # x[n] and x[n-1..n-8]
        seq.insert(0, (newest - sum(a * b for a, b in zip(c[:8], older))) * pow(c[8], -1, p) % p)
    ans = ",".join(map(str, seq[:9]))
    assert hashlib.sha256(ans.encode()).hexdigest() == o["answer_sha256"]
    return ans

SOLVERS[16] = page16

def page17(d):
    o, li = ev(d, "compound-lexicon.json"), ev(d, "long-inscription.json")
    ex = [(e["gloss"], e["encoded"]) for e in o["examples"]]
    lo, hi = o["minimum_lexeme_length"], o["maximum_lexeme_length"]
    def options(e, D):
        g, s = e; out = []
        def go(i, pos, new):
            if i == len(g):
                if pos == len(s): out.append(new)
                return
            ch = g[i]; have = new.get(ch, D.get(ch))
            for n in ([len(have)] if have else range(lo, hi + 1)):
                w = s[pos:pos + n]
                if len(w) != n or (have and w != have): continue
                if not have and any(v.startswith(w) or w.startswith(v) for v in list(D.values()) + list(new.values())): continue
                go(i + 1, pos + n, new if have else {**new, ch: w})
        go(0, 0, {})
        return out
    def search(D, left):
        if not left:
            yield D; return
        best = None
        for e in left:
            opts = options(e, D)
            if best is None or len(opts) < len(best[1]): best = (e, opts)
            if len(opts) <= 1: break
        for new in best[1]:
            yield from search({**D, **new}, [e for e in left if e != best[0]])
    syms = o["symbols"]; s = li["encoded"]
    for D in search({}, ex):
        inv = {v: k for k, v in D.items()}; i = 0; out = ""
        while i < len(s):
            w = next((s[i:i + n] for n in range(lo, hi + 1) if s[i:i + n] in inv), None)
            if not w: break
            out += inv[w]; i += len(w)
        if i == len(s) and len(out) == li["symbol_count"] and zlib.crc32(out.encode()) == li["crc32"]:
            return out + "|" + ",".join(D[c] for c in syms)

SOLVERS[17] = page17

def page18(d):
    o = ev(d, "samples.json"); n = o["features"]; B = o["bound"]; rows = o["rows"]; rng = random.Random(1); p = 1000003
    while True:
        i, j = rng.choice(list(itertools.combinations(range(n), 2)))
        feat = lambda f: [1] + f + [f[i] * f[j]]
        T = rng.sample(rows, n + 2)
        try:
            c = solve_mod([feat(r["features"]) for r in T], [r["output"] for r in T], p)
        except AssertionError:
            continue
        c = [v if v <= p // 2 else v - p for v in c]
        if max(map(abs, c)) > B or not c[-1]: continue
        bad = sorted(r["id"] for r in rows if sum(a * b for a, b in zip(c, feat(r["features"]))) != r["output"])
        if len(bad) == o["corrupt_rows"]:
            return f"{i},{j}|{','.join(map(str, c))}|{','.join(bad)}"

SOLVERS[18] = page18

def page19(d):
    o = ev(d, "parity-card.json"); N = o["width"] ** 2
    known = {int(k): v for k, v in o["known"].items()}
    free = [i for i in range(N) if i not in known]
    A = [[int(i in par["cells"]) for i in free] for par in o["parities"]]
    b = [(par["parity"] - sum(known.get(i, 0) for i in par["cells"])) % 2 for par in o["parities"]]
    x = dict(zip(free, solve_mod(A, b, 2)))
    ans = "".join(str(known.get(i, x.get(i))) for i in range(N))
    assert zlib.crc32(ans.encode()) == o["checksum"]
    return ans

SOLVERS[19] = page19

def page20(d):
    o = ev(d, "observations.json"); p = int(o["p"])
    exps = [next(e for e in range(1, p - 1) if pow(g, e, p) == y) for g, y in o["calibration"]]
    msg = "".join(chr(pow(c, pow(exps[j % 8], -1, p - 1), p)) for j, c in enumerate(o["target"]))
    assert hashlib.sha256(msg.encode()).hexdigest() == o["answer_sha256"]
    return msg

SOLVERS[20] = page20

def page21(d):
    o = ev(d, "observations.json"); per = []; mods = []
    for p, s, pr, a, b, q, c in o["rows"]:
        per.append([v for v in range(p) if (v * v - s * v + pr) % p == 0
                    and (a * v * v + b * v - q) % p == 0 and (v ** 3 + 3 * v + 5 - c) % p == 0])
        mods.append(p)
    hits = set()
    for choice in itertools.product(*per):
        x, _ = crt(choice, mods)
        if x < 2 ** 105: hits.add(x)
    ans, = [str(x) for x in hits if hashlib.sha256(str(x).encode()).hexdigest() == o["answer_sha256"]]
    return ans

SOLVERS[21] = page21

def page22(d):
    o = ev(d, "observations.json"); p = int(o["p"]); c = o["coefficients"]   # constant first
    roots = []
    for x in range(p):
        v = 0
        for a in reversed(c): v = (v * x + a) % p
        if not v: roots.append(x)
    ans = ",".join(map(str, roots))
    assert len(roots) == 9 and hashlib.sha256(ans.encode()).hexdigest() == o["answer_sha256"]
    return ans

SOLVERS[22] = page22

def page23(d):
    o = ev(d, "observations.json"); pr = o["probes"]; rng = random.Random(1)
    vec = lambda x: [x >> i & 1 for i in range(32)] + [1]
    print("page 23 probes:", len(pr))
    W = []
    for bit in range(32):
        eq = [(vec(x), y >> bit & 1) for x, y in pr]
        while True:
            T = rng.sample(eq, min(len(eq), 45))
            try:
                s = solve_mod([a for a, _ in T], [b for _, b in T], 2)
            except AssertionError:
                continue
            if sum(sum(i & j for i, j in zip(s, a)) % 2 != b for a, b in eq) <= 17:
                break
        W.append(s)
    raw = b""
    for y in o["target"]:
        x = solve_mod([w[:32] for w in W], [(y >> i ^ W[i][32]) & 1 for i in range(32)], 2)
        raw += sum(v << i for i, v in enumerate(x)).to_bytes(4, "little")
    msg = raw.rstrip(b"\0").decode("latin1")
    assert hashlib.sha256(msg.encode()).hexdigest() == o["answer_sha256"]
    return msg

SOLVERS[23] = page23
