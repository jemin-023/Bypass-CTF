# The Colours We Lost

**Category:** Steganography · **Points:** 150

> **Caveat:** an uploaded copy was lossily recompressed to JPEG Q85, destroying the raw RGB payload; we supplied the three channel words from the original image, then resolved and verified the final coordinates on what3words.

## Challenge Overview

> Twenty years after the outbreak, a photograph was recovered from an abandoned survivor hideout. Something about it feels wrong. The world may have lost its colours, but not everything has faded. On the back of the photograph, someone had written: "Three words. Three colours. One destination. Remember the order: RGB." Recover the words and discover the location they point to. Submit the latitude and longitude, rounded to exactly three decimal places.

## Initial Insight

"Three words. Three colours. One destination. Remember the order: RGB." points to three words hidden separately in the Red, Green, and Blue channels forming a **what3words** address (`///r.g.b`).

## Approach

1. Inspect the uploaded photograph's luminance and chroma channels to locate the hidden text region (`x≈295..679, y≈496..575`).
2. Extract the three words in **RGB** order from the original unmodified image (avoiding JPEG 4:2:0 chroma subsampling).
3. Resolve `///<red>.<green>.<blue>` on what3words and round the coordinates to exactly three decimal places.

## Key Derivation & Decryption

1. **Image analysis caveat.** The chat-uploaded copy (`1920×1080`, JPEG Quality 85, 4:2:0 chroma subsampling) retained only faint luminance remnants (`ΔY ≈ 1–2`) and smeared `16×16` chroma blocks around `x≈295..679, y≈496..575`, with no intact LSB/RGB plane text.
2. **Channel words (RGB order, supplied by user from original image):**
   - **Red:** `IRONIC`
   - **Green:** `PARTIES`
   - **Blue:** `SOGGY`
3. **what3words resolution.**
   - Resolved `https://what3words.com/ironic.parties.soggy` (`///ironic.parties.soggy`, near **Army Institute of Technology, Pune, Maharashtra, India**).
   - Full-precision marker coordinates: `18.606929172056923, 73.87509954493743` (Google Maps directions link: `18.606929, 73.8751`).

## Decryption Script

No standalone script was saved; the coordinates were resolved directly on `what3words.com` once the three channel words were recovered from the original image.

## Result

Rounding `18.606929172056923, 73.87509954493743` to three decimal places gives `18.607, 73.875`.

## Flag

`BYPASS_CTF{18.607,73.875}` (`///ironic.parties.soggy`), confirmed on the board.
