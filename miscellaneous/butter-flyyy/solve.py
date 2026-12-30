"""Usage: python -I solve.py ../butterflyy.zip"""
import io, re, sys, zipfile
import numpy as np
from PIL import Image

ORDER = "i am a good boy".split()

with zipfile.ZipFile(sys.argv[1]) as z:
    strips = [np.array(Image.open(io.BytesIO(z.read(f"handout/{w}.png"))).convert("RGB")) for w in ORDER]
img = np.hstack(strips)
data = np.packbits((img & 1).reshape(-1)).tobytes()   # row-major, R,G,B, MSB first
hits = list(re.finditer(rb"BYPASS_CTF\{[ -~]+?\}", data))
if not hits:
    sys.exit("flag not found")
for m in hits:
    px = m.start() * 8 // 3
    print(m.group().decode(), f"(byte {m.start()}, pixel x={px % img.shape[1]} y={px // img.shape[1]})")
