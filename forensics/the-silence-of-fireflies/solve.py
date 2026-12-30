"""Usage: python -I solve.py extracted reference/hylian_botw output
Decodes the Morse decoy, renders the hidden text, and matches each glyph to the BotW Hylian alphabet."""
import itertools, sys, wave
import numpy as np
from PIL import Image, ImageFilter
D, REF, OUT = sys.argv[1:4]
x = np.concatenate([np.frombuffer(wave.open(f"{D}/Transmission_0{i}.wav").readframes(10**7), "<i2") for i in (1, 2, 3)]).astype("float32")

# audible layer: 703 Hz Morse
e = np.array([abs(np.dot(x[i:i+240], np.exp(-2j*np.pi*703.125*np.arange(240)/24000))) for i in range(0, len(x)-240, 120)])
runs = [(k, len(list(g))) for k, g in itertools.groupby(e > e.max()*.5)]
MC = dict(zip(".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --.. ----- .---- ..--- ...-- ....- ..... -.... --... ---.. ----. ..--.- -.--. -.--.-".split(), "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_{}"))
s = "".join((("-" if n > 28 else ".") if k else (" " if n > 28 else "")) for k, n in runs)
print("Morse (decoy):", "".join(MC.get(c, "?") for c in s.split()))

# visible layer: spectrogram 2.5-9.5 kHz
N = 1024
m = np.array([np.abs(np.fft.rfft(x[i:i+N]*np.hanning(N))) for i in range(0, len(x)-N, 240)]).T
f = np.arange(m.shape[0])*24000/N
b = 20*np.log10(m+1)[(f > 1500) & (f < 9500)][::-1]
lo, hi = np.percentile(b, [40, 99.5])
im = Image.fromarray((np.clip((b-lo)/(hi-lo), 0, 1)*255).astype("uint8")).resize((1900, 800), 3)
im.save(OUT + "/hidden_text.png")
a = np.array(im.filter(ImageFilter.GaussianBlur(3))) > 115

def norm(g):
    r = np.where(g.sum(1) > 3)[0]; c = np.where(g.sum(0) > 3)[0]
    g = g[r[0]:r[-1]+1, c[0]:c[-1]+1]
    return np.array(Image.fromarray((g*255).astype("uint8")).resize((60, 90))) > 127
ref = {}
for c in range(65, 91):
    r = Image.open(f"{REF}/{c}.png").convert("RGBA"); w = Image.new("RGBA", r.size, "white"); w.alpha_composite(r)
    ref[chr(c)] = norm(np.array(w.convert("L").resize((r.width*4, r.height*4), 3)) < 128)
txt = []
for (y0, y1), n in (((125, 418), 16), ((440, 755), 11)):
    for i in range(n):
        g = norm(a[y0:y1, int(33+i*115.4):int(33+(i+1)*115.4)-2])
        sc = {k: (g & v).sum()/(g | v).sum() for k, v in ref.items()}
        top = max(sc.values()); txt.append(("".join(k for k in sc if sc[k] > top-.012), round(float(top), 2)))
print("Glyph matches :", " ".join(t for t, _ in txt)); print("Lowest match score:", min(v for _, v in txt))
