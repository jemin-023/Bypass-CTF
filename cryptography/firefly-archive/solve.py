#!/usr/bin/env python3
"""Solve 'Palimpsest: The Jet Switch' (Firefly Archive). usage: python3 -I solve.py instance.json"""
import hashlib, hmac, itertools, json, math, random, struct, sys

P = 2147483647          # p = 3 mod 4, so F_p[i] is a field
D = 25

# ---- F_p[i] elements as tuples
def K(a, b=0): return (a % P, b % P)
ZERO, ONE = K(0), K(1)
def add(x, y): return ((x[0]+y[0]) % P, (x[1]+y[1]) % P)
def sub(x, y): return ((x[0]-y[0]) % P, (x[1]-y[1]) % P)
def mul(x, y): return ((x[0]*y[0]-x[1]*y[1]) % P, (x[0]*y[1]+x[1]*y[0]) % P)
def inv(x):
    n = pow(x[0]*x[0]+x[1]*x[1], -1, P)
    return (x[0]*n % P, -x[1]*n % P)
def div(x, y): return mul(x, inv(y))
def conj(x): return (x[0], -x[1] % P)

def rref(rows, ncols):
    """row reduce over F_p[i]; returns reduced rows and pivot columns"""
    rows = [r[:] for r in rows]; piv = []; r = 0
    for c in range(ncols):
        k = next((k for k in range(r, len(rows)) if rows[k][c] != ZERO), None)
        if k is None: continue
        rows[r], rows[k] = rows[k], rows[r]
        s = inv(rows[r][c]); rows[r] = [mul(s, v) for v in rows[r]]
        for k in range(len(rows)):
            f = rows[k][c]
            if k != r and f != ZERO:
                rows[k] = [sub(v, mul(f, w)) for v, w in zip(rows[k], rows[r])]
        piv.append(c); r += 1
    return rows[:r], piv

def kernel(rows, ncols):
    R, piv = rref(rows, ncols); out = []
    for f in (c for c in range(ncols) if c not in piv):
        v = [ZERO]*ncols; v[f] = ONE
        for row, c in zip(R, piv): v[c] = sub(ZERO, row[f])
        out.append(v)
    return out

def matmul(A, B):
    cols = list(zip(*B))
    return [[_dot(r, c) for c in cols] for r in A]
def _dot(r, c):
    a = b = 0
    for x, y in zip(r, c):
        a += x[0]*y[0]-x[1]*y[1]; b += x[0]*y[1]+x[1]*y[0]
    return (a % P, b % P)
def mv(A, v): return [_dot(r, v) for r in A]

# ---- polynomials over F_p[i], low degree first
def trim(f):
    while f and f[-1] == ZERO: f.pop()
    return f
def pmod(f, g):
    f = f[:]; q = [ZERO]*max(len(f)-len(g)+1, 0); s = inv(g[-1])
    for k in range(len(f)-len(g), -1, -1):
        c = mul(f[k+len(g)-1], s); q[k] = c
        for j, gj in enumerate(g): f[k+j] = sub(f[k+j], mul(c, gj))
    return trim(q), trim(f[:len(g)-1])
def pmul(f, g):
    if not f or not g: return []
    out = [ZERO]*(len(f)+len(g)-1)
    for i, a in enumerate(f):
        for j, b in enumerate(g): out[i+j] = add(out[i+j], mul(a, b))
    return trim(out)
def pgcd(f, g):
    while g: f, g = g, pmod(f, g)[1]
    s = inv(f[-1]); return [mul(s, c) for c in f]
def ppow(f, e, m):
    r = [ONE]
    while e:
        if e & 1: r = pmod(pmul(r, f), m)[1]
        f = pmod(pmul(f, f), m)[1]; e >>= 1
    return r
def roots(f):
    if len(f) == 2: return [div(sub(ZERO, f[0]), f[1])]
    while True:
        r = [K(random.randrange(P), random.randrange(P)) for _ in range(len(f)-1)]
        h = ppow(trim(r), (P*P-1)//2, f) or [ZERO]
        h = trim([sub(h[0], ONE)] + h[1:])
        if not h: continue
        g = pgcd(f, h)
        if 1 < len(g) < len(f): return roots(g) + roots(pmod(f, g)[0])

def charpoly(A):
    n = len(A)                      # Krylov on a random vector
    v = [K(random.randrange(P)) for _ in range(n)]; kr = [v]
    for _ in range(n): kr.append(mv(A, kr[-1]))
    ker = kernel([list(r) for r in zip(*kr)], n+1)
    assert len(ker) == 1
    return trim(ker[0])

# ---- step 1: apolarity -> the 21 curvilinear (length-3) points and their jets
def monos(d): return [(a, t-a) for t in range(d+1) for a in range(t+1)]

def recover(coeffs):
    m = {(a, b): K(c*pow(math.comb(D, a)*math.comb(D-a, b), -1, P)) for a, b, c in coeffs}
    rows, cand = monos(12), monos(12)
    H = lambda r, c, dx=0, dy=0: m[r[0]+c[0]+dx, r[1]+c[1]+dy]
    low = monos(11)
    _, piv = rref([[H(r, c) for c in low] for r in rows], len(low))
    B = [low[i] for i in piv]; n = len(B); assert n == 63, n
    _, rp = rref([[H(r, c) for r in rows] for c in B], len(rows))
    R = [rows[i] for i in rp]
    aug = [[H(r, c) for c in B] + [H(r, c, 1, 0) for c in B] + [H(r, c, 0, 1) for c in B] for r in R]
    red, piv = rref(aug, 3*n); assert piv[:n] == list(range(n))
    Mx = [row[n:2*n] for row in red[:n]]; My = [row[2*n:] for row in red[:n]]
    f = charpoly(Mx)
    df = trim([mul(K(i), f[i]) for i in range(1, len(f))])
    sqf = pmod(f, pgcd(f, df))[0]; assert len(sqf) == 22
    out = []
    for x in roots(sqf):
        N = [[sub(Mx[i][j], x) if i == j else Mx[i][j] for j in range(n)] for i in range(n)]
        space = kernel(matmul(N, matmul(N, N)), n); assert len(space) == 3
        for v in space:
            v1 = mv(N, v); v2 = mv(N, v1)
            if any(c != ZERO for c in v2): break
        w = mv(My, v)
        # w = y v + s v1 + c v2
        red, piv = rref([[v[i], v1[i], v2[i], w[i]] for i in range(n)], 4)
        assert piv == [0, 1, 2]
        y, s, c = (red[k][3] for k in range(3))
        out.append((x, y, s, c))
    return out

# ---- step 2: the quadratic map q = T . (x^2, xy, y^2, x, y, 1)
def sp(a, b):
    return [mul(a[0], b[0]), add(mul(a[0], b[1]), mul(a[1], b[0])),
            add(add(mul(a[0], b[2]), mul(a[1], b[1])), mul(a[2], b[0]))]
def terms(j):
    x, y, s, c = j
    u = [x, ONE, ZERO]; v = [y, s, c]
    return [sp(u, u), sp(u, v), sp(v, v), u, v, [ONE, ZERO, ZERO]]

def equations(p, q):
    """3 linear conditions on T (18 unknowns): image point and tangent match."""
    t = terms(p); X, Y, S = q[0], q[1], q[2]
    t0 = [r[0] for r in t]; t1 = [r[1] for r in t]; z = [ZERO]*6
    neg = lambda k, v: [sub(ZERO, mul(k, a)) for a in v]
    e1 = t0 + z + neg(X, t0)                      # Nx - X*Den = 0
    e2 = z + t0 + neg(Y, t0)                      # Ny - Y*Den = 0
    # y' = S x'  :  (Ny' - Y Den') - S (Nx' - X Den') = 0
    e3 = neg(S, t1) + t1[:] + [mul(sub(mul(S, X), Y), a) for a in t1]
    return [e1, e2, e3]

def image(T, p):
    t = terms(p)
    N = []
    for r in range(3):
        acc = [ZERO]*3
        for k in range(6):
            for d in range(3): acc[d] = add(acc[d], mul(T[6*r+k], t[k][d]))
        N.append(acc)
    def sdiv(n, d):
        a = div(n[0], d[0]); b = div(sub(n[1], mul(a, d[1])), d[0])
        c = div(sub(sub(n[2], mul(a, d[2])), mul(b, d[1])), d[0])
        return a, b, c
    x0, x1, x2 = sdiv(N[0], N[2]); y0, y1, y2 = sdiv(N[1], N[2])
    s = div(y1, x1)
    return x0, y0, s, div(sub(y2, mul(s, x2)), mul(x1, x1))

def find_map(A, G):
    rat = lambda j: j[0][1] == 0 and j[1][1] == 0
    ra = [j for j in A if rat(j)]; rg = [j for j in G if rat(j)]
    ca = [j for j in A if not rat(j)]; cg = [j for j in G if not rat(j)]
    assert len(ra) == len(rg) == 3
    cj = lambda j: tuple(map(conj, j))
    a1 = ca[0]; a2 = next(j for j in ca if j[:2] not in (a1[:2], cj(a1)[:2]))
    gindex = {j[:2]: j for j in G}
    for perm in itertools.permutations(rg):
        base = [e for p, q in zip(ra, perm) for e in equations(p, q)]
        for g1 in cg:
            eq1 = base + equations(a1, g1) + equations(cj(a1), cj(g1))
            for g2 in cg:
                if g2[:2] in (g1[:2], cj(g1)[:2]): continue
                ker = kernel(eq1 + equations(a2, g2) + equations(cj(a2), cj(g2)), 18)
                for T in ker:
                    try:
                        im = [image(T, p) for p in A]
                    except ValueError:
                        continue
                    if all(i[:2] in gindex and i[2] == gindex[i[:2]][2] for i in im):
                        return T, gindex
    raise SystemExit("no map found")

def main():
    data = json.load(open(sys.argv[1]))
    A = recover(data["vellum"]); print("vellum jets recovered:", len(A))
    G = recover(data["glass"]);  print("glass jets recovered:", len(G))
    T, gindex = find_map(A, G);  print("quadratic map found; all 21 points and tangents match")
    records = []
    for x, y, s, ca in A:
        c0 = image(T, (x, y, s, ZERO)); c1 = image(T, (x, y, s, ONE))
        g = gindex[c0[:2]]
        cb = div(sub(g[3], c0[3]), sub(c1[3], c0[3]))   # image curvature is affine in c
        records.append((x, y, sub(cb, ca)))
    records.sort(key=lambda r: (r[0], r[1]))
    key = hashlib.sha256(b'jet-switch/v1/key/' +
                         b''.join(struct.pack('>II', *v) for r in records for v in r)).digest()
    ct = bytes.fromhex(data["seal"]["ciphertext"])
    mac = hmac.digest(key, b'jet-switch/v1/mac/' + ct, 'sha256')
    assert mac.hex() == data["seal"]["mac"], "MAC mismatch"
    pad = hashlib.shake_256(b'jet-switch/v1/pad/' + key).digest(len(ct))
    print("MAC verified"); print(bytes(a ^ b for a, b in zip(ct, pad)).decode())

if __name__ == "__main__":
    main()
