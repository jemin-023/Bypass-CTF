import base64, hashlib, json, random, zlib, binascii
P = 257
def interp(pts):
    co = [0]*len(pts)
    for i, (xi, yi) in enumerate(pts):
        num = [1]; den = 1
        for j, (xj, _) in enumerate(pts):
            if j != i: num = [(a - xj*b) % P for a, b in zip([0]+num, num+[0])]; den = den*(xi-xj) % P
        f = yi*pow(den, P-2, P) % P; co = [(c + f*a) % P for c, a in zip(co, num)]
    return co
def ev(co, x): return sum(c*pow(x, i, P) for i, c in enumerate(co)) % P
def rs(rows, k, errs):
    pts = [(x, y) for x, y in rows if y is not None]; rnd = random.Random(7)
    for _ in range(20000):
        co = interp(rnd.sample(pts, k))
        if sum(ev(co, x) == y for x, y in pts) == len(pts) - errs: return co
    raise ValueError("rs failed")
def load(path):
    A = json.load(open(path)); C = A["configuration"]
    co = sum((rs(b, A["degree"]+1, 5) for b in A["blocks"]), [])
    assert max(co) < 256
    disp = bytes(co)[:C["dispatch_bytes"]]
    assert binascii.crc32(disp) == C["dispatch_crc"], "crc"
    return A, C, disp
def unseal(C, A, seq, prev):
    ct = base64.b64decode(A["archive"][seq-1])
    ks = hashlib.shake_256(C["domain"].encode() + seq.to_bytes(4, "big") + prev).digest(len(ct))
    return json.loads(zlib.decompress(bytes(a ^ b for a, b in zip(ct, ks))))
