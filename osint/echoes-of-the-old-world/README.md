# Echoes of the Old World

**Category:** OSINT · **Points:** 250

## Challenge Overview

A photo of a poster on a pole with a QR code, part of it hidden by a blocky patch, and a journal story. The clue "We never shared a wall, though we shared a neighbour" points to a shop, and the flag is its new name.

## Initial Insight

Normal scanners fail because the poster curves around the pole. After flattening it, the QR code reads `http://845145127.com/316744223127.jpg`. That domain belongs to the Cicada 3301 puzzle of January 2012 (509 × 503 × 3301 = 845145127), and the photo appears to be one of its real posters.

## Approach

1. **Cicada 3301:** its page told solvers to find the symbol nearest them and listed `52.216802, 21.018334` first. The Warsaw poster is listed as found and matches the photo. The blocky patch probably hides the cicada drawing.
2. **Street:** those coordinates are Oleandrów 6 in Warsaw.
3. **The photo's shop:** Street View from July 2011 shows the same "JUBILER" (jeweller) window across the road at Oleandrów 5.
4. **The neighbour clue:** it points to the shop two doors from the jeweller. In 2011 the row was the jeweller, a hearing-test clinic, then a blue-framed shop at the end.
5. **The new name:** in July 2026 that end shop has a yellow frame and "JOHN & MARY" on the window. Google Maps also lists John & Mary at Oleandrów 5.

The original Cicada puzzle does not need solving. The challenge only reuses the poster to set the street.

## Decryption Script

None. This was solved by hand with a QR reader, search and Street View.

## Flag

`BYPASS_CTF{John_&_Mary}`
