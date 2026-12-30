"""Usage: python -I solve.py extracted/Cordyceps_Transmission.dat [outdir]"""
import hashlib, hmac, json, random, struct, sys, zlib
raw = open(sys.argv[1], "rb").read()
n = struct.unpack("<I", raw[4:8])[0]
J = json.loads(raw[8:8+n]); blob = raw[8+n:]
par = lambda x: bin(x).count("1") & 1
def clmul(a, b):
    r = 0
    while a:
        if a & 1: r ^= b
        a >>= 1; b <<= 1
    return r

def enc_hamming(m):
    d = [(m >> i) & 1 for i in range(4)]; p = [0]*9
    p[3], p[5], p[6], p[7] = d
    p[1] = p[3] ^ p[5] ^ p[7]; p[2] = p[3] ^ p[6] ^ p[7]; p[4] = p[5] ^ p[6] ^ p[7]
    p[8] = sum(p[1:8]) & 1
    return sum(p[i] << (i-1) for i in range(1, 9))
def enc_rm(m): return sum((par((m & 31) & x) ^ ((m >> 5) & 1)) << x for x in range(32))
def block(r):
    k = r["message_bits"]; mode = r["mode"]
    if mode == "Extended Hamming": E = enc_hamming
    elif "generator" in r: E = lambda m, g=r["generator"]: clmul(m, g)
    elif mode == "Reed Muller first order": E = enc_rm
    elif "basis" in r: E = lambda m, B=r["basis"]: __import__("functools").reduce(lambda a, i: a ^ (B[i] if m >> i & 1 else 0), range(len(B)), 0)
    else: raise ValueError(mode)
    table = [(E(m), m) for m in range(1 << k)]
    bits = ""
    for w in r["words"]:
        d, m = min((bin(c ^ w).count("1"), m) for c, m in table)
        assert d <= r["max_errors"], (mode, w, d)
        bits += format(m, f"0{k}b")
    if r["pad_bits"]: bits = bits[:-r["pad_bits"]]
    return bits

def conv(r):
    y = r["bits"]; L = len(y)//2; INF = 10**9
    out = lambda s, v: (par(((s << 1) | v) & 7), par(((s << 1) | v) & 5))
    cost = [[INF]*4 for _ in range(L+1)]; cost[L][0] = 0          # cost-to-go, must end in state 0
    for t in range(L-1, -1, -1):
        for s in range(4):
            for v in ((0,) if t >= L-2 else (0, 1)):
                z = ((s << 1) | v) & 7; o = out(s, v)
                c = (o[0] != y[2*t]) + (o[1] != y[2*t+1]) + cost[t+1][z & 3]
                cost[t][s] = min(cost[t][s], c)
    s, bits = 0, ""
    for t in range(L):
        for v in (0, 1):                                          # lexicographically smallest among optimal
            z = ((s << 1) | v) & 7; o = out(s, v)
            if t >= L-2 and v: continue
            if (o[0] != y[2*t]) + (o[1] != y[2*t+1]) + cost[t+1][z & 3] == cost[t][s]: break
        bits += str(v); s = z & 3
    return bits[:-2]

P = 257
def interp(pts):
    co = [0]*len(pts)
    for i, (xi, yi) in enumerate(pts):
        num = [1]; den = 1
        for j, (xj, _) in enumerate(pts):
            if j == i: continue
            num = [(a - xj*b) % P for a, b in zip([0]+num, num+[0])]; den = den*(xi-xj) % P
        f = yi*pow(den, P-2, P) % P
        co = [(c + f*a) % P for c, a in zip(co, num)]
    return co
def evalcode(r):
    pts = r["rows"]; rnd = random.Random(1); best = None
    for _ in range(4000):
        co = interp(rnd.sample(pts, 14))
        ok = sum(sum(c*pow(x, i, P) for i, c in enumerate(co)) % P == y for x, y in pts)
        if ok >= len(pts)-5 and max(co) < 256: best = co; break
    assert best, "no consistent polynomial"
    return "".join(format(c, "08b") for c in best)

def quat(r):
    dig = [max(range(4), key=w.count) for w in r["words"]]
    return "".join(format(d, "02b") for d in dig)
def tiles(r):
    out = ""
    for t in r["tiles"]:
        t = [row[:] for row in t]
        rr = [i for i in range(5) if sum(t[i]) & 1]; cc = [j for j in range(5) if sum(t[i][j] for i in range(5)) & 1]
        if rr and cc: t[rr[0]][cc[0]] ^= 1
        out += "".join(str(t[i][j]) for i in range(4) for j in range(4))
    return out
def canon(r):
    Ls = r["lengths"]; syms = sorted(range(16), key=lambda s: (Ls[s], s)); code = {}; c = 0; prev = Ls[syms[0]]
    for i, s in enumerate(syms):
        if i: c = (c + 1) << (Ls[s] - prev)
        prev = Ls[s]; code[format(c, f"0{Ls[s]}b")] = s
    out, cur = "", ""
    for b in r["bits"]:
        cur += b
        if cur in code: out += format(code[cur], "04b"); cur = ""
    assert cur == "", "leftover bits"
    return out
def punct(r):
    out = ""
    for row in r["rows"]:
        c = [b for b in range(256) if all(par(b & row["masks"][i]) == v for i, v in row["present"])]
        assert len(c) == 1, c
        out += format(c[0], "08b")
    return out

H = {"Convolutional transmission": conv, "Prime-field evaluation code": evalcode, "Quaternary majority": quat,
     "Product parity tiles": tiles, "Canonical prefix stream": canon, "Punctured parity projection": punct}
data = b""
for r in J["records"]:
    bits = H[r["mode"]](r) if r["mode"] in H else block(r)
    assert len(bits) % 8 == 0, (r["mode"], len(bits))
    b = int(bits, 2).to_bytes(len(bits)//8, "big"); data += b
    print(f"{r['mode']:32s} {b.hex()}  {b!r}", file=sys.stderr)
token = data.hex()
print("token:", token, file=sys.stderr)
A = J["archive"]; key = hashlib.sha256(token.encode()).digest(); nonce = bytes.fromhex(A["nonce"])
ks = b"".join(hmac.new(key, nonce + struct.pack(">I", i), hashlib.sha256).digest() for i in range(len(blob)//32 + 1))
plain = zlib.decompress(bytes(a ^ b for a, b in zip(blob, ks)))
ok = hashlib.sha256(plain).hexdigest() == A["sha256"]
print("archive:", len(plain), "bytes, sha256", "OK" if ok else "MISMATCH", file=sys.stderr)
if len(sys.argv) > 2: open(sys.argv[2] + "/archive.bin", "wb").write(plain)
print(plain[:600])
