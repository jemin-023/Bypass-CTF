#!/usr/bin/env python3
"""Jackson's Lost Patrol. Usage: python3 -I solve.py <image.png> <outdir>"""
import sys, json, struct, zlib, hashlib, hmac
from pathlib import Path
from PIL import Image

src, out = Path(sys.argv[1]), Path(sys.argv[2])
raw = src.read_bytes()
i, chunks = 8, {}
while i < len(raw):
    n = struct.unpack('>I', raw[i:i+4])[0]
    chunks[raw[i+4:i+8]] = raw[i+8:i+8+n]
    i += 12 + n
meta = json.loads(chunks[b'tEXt'].split(b'\0', 1)[1])
s, a = meta['survey'], meta['archive']
p = s['modulus']
im = Image.open(src).convert('RGB')
palette = [tuple(c) for c in s['palette']]
anchors = [tuple(c) for c in s['anchor_colors']]
centers = []
for panel in s['panels']:
    k = panel['panel']
    px = {(X, Y): im.getpixel((k*p+X, Y)) for X in range(p) for Y in range(p)}
    pos = [[q for q, c in px.items() if c == col] for col in anchors]
    assert all(len(q) == 1 for q in pos), pos
    pos = [q[0] for q in pos]
    b = pos[0]
    u = (pos[1][0]-b[0], pos[1][1]-b[1])
    v = (pos[2][0]-b[0], pos[2][1]-b[1])
    phys = lambda x, y: ((u[0]*x+v[0]*y+b[0]) % p, (u[1]*x+v[1]*y+b[1]) % p)
    for (x, y), q in zip(panel['anchors'], pos):
        assert phys(x, y) == q, 'affine check failed'
    grid = [[palette.index(px[phys(x, y)]) if px[phys(x, y)] in palette else -1
             for x in range(p)] for y in range(p)]
    for j, obs in enumerate(panel['sightings']):
        variants, m = [], obs
        for _ in range(4):
            m = [list(r) for r in zip(*m[::-1])]
            variants += [m, [r[::-1] for r in m]]
        hits = []
        for y in range(p-4):
            for x in range(p-4):
                best = min(sum(grid[y+r][x+c] != t[r][c] for r in range(5) for c in range(5)) for t in variants)
                hits.append((best, x+2, y+2))
        hits.sort()
        assert hits[0][0] <= 2 and hits[1][0] > 2, ('ambiguous', k, j, hits[:3])
        print(f'panel {k} sighting {j}: centre ({hits[0][1]},{hits[0][2]}) errors {hits[0][0]}, next best {hits[1][0]}')
        centers.append([k, hits[0][1], hits[0][2]])

token = hashlib.sha256(json.dumps(centers, separators=(',', ':')).encode()).hexdigest()
key = hashlib.sha256(token.encode()).digest()
ct, nonce = chunks[meta['archive_chunk'].encode()], bytes.fromhex(a['nonce'])
stream = b''.join(hmac.new(key, nonce+struct.pack('>I', c), hashlib.sha256).digest()
                  for c in range(len(ct)//32+1))
plain = zlib.decompress(bytes(x ^ y for x, y in zip(ct, stream)))
digest = hashlib.sha256(plain).hexdigest()
print('token', token)
print('sha256 match', digest == a['sha256'], 'length', len(plain))
assert digest == a['sha256']
out.mkdir(parents=True, exist_ok=True)
(out/'recovered.png').write_bytes(plain)
