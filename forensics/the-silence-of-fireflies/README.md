# The Silence of Fireflies

**Category:** Forensics · **Points:** 150

## Challenge Overview

Three mono 16-bit 24 kHz WAVs, 9.73 s each. They are consecutive cuts of one recording: glyphs and Morse
symbols run across the file boundaries, so join 01 + 02 + 03.

## Initial Insight

The audible Morse is a decoy: it reads `BYPASS_CTF{D0NT_TRUST_Y0UR_34RS}` and tells you not to trust what you hear. The real message has to be seen.

## Approach

1. Join the three WAVs.
2. Draw a spectrogram.
3. Read the symbols with the Hylian alphabet from Zelda: Breath of the Wild.

## Key Derivation & Decryption

1. **Audible layer = decoy.** A 703 Hz tone carries Morse: `BYPASS_CTF{D0NT_TRUST_Y0UR_34RS}`.
   It says not to trust what you hear. The story agrees: the operator who "reported success" died, and
   "They knew we were listening."
2. **Visible layer.** A spectrogram of the joined audio (about 2.5-9 kHz) shows two lines of symbols
   (`output/hidden_text.png`).
3. **Alphabet.** The symbols are Hylian from Zelda: Breath of the Wild
   (https://www.dcode.fr/hylian-language-breath-of-the-wild). Some letters share a glyph:
   F=R, T=J, E=W, O=Z (also D=G).
4. **Read it.** Line 1 `BYPASSCTFYOUCANT`, line 2 `RUSTSPECTRO`; the word TRUST wraps across the lines.
   Result: BYPASS CTF / YOU CAN TRUST SPECTRO (spectrogram), the answer to "don't trust your ears".

## Decryption Script

The scripts are the team's saved solving files, copied unchanged. Paths such as `/home/...` are the ones used while solving.

- [`notes/glyphs.py`](notes/glyphs.py)
- [`notes/join.py`](notes/join.py)
- [`notes/look.py`](notes/look.py)
- [`solve.py`](solve.py)

**Spectrogram and glyph matching** (from `solve.py`)

```python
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
```

## Result

Run with `python -I solve.py extracted reference/hylian_botw output` (needs numpy and Pillow). The reference glyph images are not copied here. Shared glyphs print as pairs such as `JT`.

**How sure:** the letters `BYPASSCTFYOUCANTRUSTSPECTRO` are solid. The underscores between words and the
upper case are inferred: the script used has no case, and no braces or underscores are drawn.
They follow the style of the decoy flag in the same files. If rejected, try `BYPASS_CTF{YOUCANTRUSTSPECTRO}`.

### Dead ends

- Each WAV alone: text and Morse are cut mid-symbol.
- Sample LSBs, extra RIFF chunks and trailing bytes: nothing.
- Genshin Impact scripts: no match.

## Flag

`BYPASS_CTF{YOU_CAN_TRUST_SPECTRO}`
