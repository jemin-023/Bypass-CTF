# Usage: python3 -I analyze.py <file.webp>
# Lists RIFF chunks, splits the strip into 16 tiles (8 pairs, 39 px pitch,
# black separator inside each pair) and checks pair similarity / XOR / diff.
import sys, struct
import numpy as np
from PIL import Image
d = open(sys.argv[1], 'rb').read()
i = 12
while i < len(d):
    t = d[i:i+4]; n = struct.unpack('<I', d[i+4:i+8])[0]
    print('chunk', t, n); i += 8 + n + (n & 1)
im = Image.open(sys.argv[1]); print('size', im.size)
g = np.asarray(im.convert('L')).astype(float)
pitch = 39; tw = 19
pairs = [(g[:, p*pitch:p*pitch+tw], g[:, p*pitch+tw+1:p*pitch+2*tw+1]) for p in range(g.shape[1] // pitch)]
for k, (a, b) in enumerate(pairs):
    print(k, 'corr %.3f' % np.corrcoef(a.ravel(), b.ravel())[0, 1], 'mean|diff| %.1f' % np.abs(a - b).mean())
