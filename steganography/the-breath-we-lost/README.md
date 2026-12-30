# The Breath We Lost

**Category:** Steganography · **Points:** 100

## Challenge Overview

A zip with four 1024×1024 PNG "radiographs" and a `SHA256SUMS.txt`. The PNGs hold only standard chunks, with no text metadata and nothing after `IEND`. R, G and B are identical in every pixel, so each plate is effectively one grayscale image.

## Initial Insight

The note gives it away: "ignore what the eye can see" (the X-rays are a distraction), "the smallest traces" (least significant bits), "cancel one another out" (XOR), "not on any single plate" (all plates together).

## Approach

XOR the LSB planes. Pairs and triples stayed at about 50% ones, like random noise. With all four, only 3.5% of the bits were ones, so a real image was underneath. This works like 4-of-4 secret sharing.

## Key Derivation & Decryption

The XOR image is a page titled "QUARANTINE FIELD LEXICON", which maps each three-letter word to one case-sensitive character (lowercase and capitals use different word sets; `rut` = `_`, `den` = `{`, `lid` = `}`).

```
bat yak pin ape sun sun      -> BYPASS
rut                          -> _
cup tin fin                  -> CTF
den                          -> {
elm net dew urn rag elm      -> endure
rut                          -> _
ash net dew                  -> and
rut                          -> _
sap urn rag vet ivy vet elm  -> survive
lid                          -> }
```

## Decryption Script

```python
import numpy as np
from PIL import Image

p = [np.array(Image.open(f"Patient_0{i}.png")) for i in range(1, 5)]
x = (p[0] ^ p[1] ^ p[2] ^ p[3]) & 1
Image.fromarray(x * 255).save("lexicon.png")
```

## Result

Takeaway: several near-identical images and a hint about cancelling means XOR their LSB planes before trying heavier tools.

## Flag

`BYPASS_CTF{endure_and_survive}`
