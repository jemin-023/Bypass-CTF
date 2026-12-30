# Butter+Flyyy

**Category:** Miscellaneous · **Points:** 150

## Challenge Overview

`butterflyy.zip` holds five 756 px tall RGB PNG strips: `a`, `am`, `boy`, `good`, `i`.

## Initial Insight

"Five voices, each owned a single word" points at the filenames, and "the way a man speaks when he vouches for himself" orders them as **i am a good boy**.

## Approach

1. Join the strips in that order.
2. Read the birds on the wires as a substitution alphabet.
3. Look below the visible image with LSB steganography.

## Key Derivation & Decryption

1. **Order the strips.** "Five voices, each owned a single word" = the filenames. "The way a man
   speaks when he vouches for himself" = **i am a good boy**. Joined left to right in that order they
   make one seamless 1344x756 photo of birds on two wires.
2. **Read the birds.** The poses are the "Birds on a Wire" substitution alphabet
   (reference: https://www.dcode.fr/birds-on-a-wire-cipher).
   Top wire: `BYPASSCTFYOUGOT`; bottom wire: `FLAG`. This gives the words, not the exact case or separators.
3. **Look below the visible.** "Never only what the eye can see" = LSB steganography. Take bit 0 of the
   joined image in row-major order, channels R,G,B, packed MSB first. The flag is null-terminated ASCII at:

   `BYPASS_CTF{YOu_GOt_FlaG} (byte 151302, pixel x=272 y=300)`

The strips must be joined first: the message sits in the sky mid-image, not at the start of the stream,
and rows only line up when the strip order is right. The bird text independently confirms the words.

## Decryption Script

The scripts are the team's saved solving files, copied unchanged. Paths such as `/home/...` are the ones used while solving.

- [`notes/an.py`](notes/an.py)
- [`notes/join.py`](notes/join.py)
- [`notes/lsb.py`](notes/lsb.py)
- [`notes/vis.py`](notes/vis.py)
- [`solve.py`](solve.py)

**The whole solve** (from `solve.py`)

```python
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
```

## Result

The flag is null-terminated ASCII in the least significant bits. Run with `python -I solve.py ../butterflyy.zip` (needs numpy and Pillow).

### Dead ends

- PNG metadata, extra chunks and trailing data: nothing there.
- Checking only the start of the LSB stream: noise. The whole stream has to be searched.
- LSB statistics and channel correlation: ordinary image structure, no useful signal.

## Flag

`BYPASS_CTF{YOu_GOt_FlaG}`
