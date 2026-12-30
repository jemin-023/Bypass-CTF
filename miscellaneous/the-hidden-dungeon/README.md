# The Hidden Dungeon

**Category:** Miscellaneous · **Points:** 200

## Challenge Overview

Find the coordinates and world seed of a hidden Minecraft dungeon. The pre-challenge banner photo was a decoy (cropped, desaturated Wikimedia Commons `File:Witch's_Castle_in_Forest_Park.jpg` — Stone House / "Witch's Castle", Portland, OR, `45.52829, -122.72507`, no EXIF GPS or seed data). Starting the challenge generated the real puzzle:

- **World Seed:** `5617016058293432750`
- **Version:** Minecraft **Java 26.4** (Overworld), Chunkbase Seed Map with `Terrain` (`biomes.hillshade`) and `Dungeons` enabled.
- **Map Fragment:** `583 × 962` PNG showing a `29 × 48` tile `Ocean` (`#000070`) / `Deep Ocean` (`#000030`) boundary (`4 × 4` blocks per tile), a bright `#60607E` hillshade bump, and a centered Zombie Dungeon icon.

## Initial Insight

Dark hillshaded `Ocean` tiles (`#00003F`–`#000055`) along the drop-off initially shifted 10 boundary rows by 1–2 tiles and hid the match. After re-extracting exact RGB boundaries, a north-up scan across `[-600,000, +600,000]` still returned zero matches — meaning the fragment was **transposed (`X ↔ Z`)**, the only other orientation that preserves NW→SE hillshade lighting.

## Approach

1. Rule out the decoy banner image and extract the exact `29 × 48` `Ocean` / `Deep Ocean` tile grid from the real Chunkbase fragment (verified with a 1:1 grid overlay).
2. Confirm `cubiomes` (`MC_1_21`) matches Chunkbase `Java 26.4` at `(0, 0)`, spawn `(128, 144)`, and nearby ocean coordinates.
3. Run a 16-core OpenMP hierarchical `cubiomes` scanner across `[-600,000, +600,000]` blocks using empirical `NP_TEMPERATURE` / `NP_CONTINENTALNESS` bounds (north-up yielded 0 matches across `1,305,195` crossings).
4. Repeat the scan transposed (`X ↔ Z`) and verify the exact match visually on Chunkbase.

## Key Derivation & Decryption

- The transposed (`X ↔ Z`) scan located a unique exact **`L1 = 0` match across all `48 × 29 = 1,392` tiles** centered at **`(47852, -80548)`** — matching the 3-tile jump at `r37→r38`, the 2-tile jump at `r46→r47`, and the darkened-Ocean edge tiles at `r9`, `r12`, and `r37`.
- Verified live on Chunkbase (`seed=5617016058293432750&platform=java_26_4&dimension=overworld&view=biomes.hillshade&x=47852&z=-80548&zoom=1.5` with `Terrain` and `Dungeons` enabled):
  - Transposed orientation aligns `Ocean` north, `Deep Ocean` south, the bright `#60607E` bump at `(47816, -80564)`, and both diagonal Deep Ocean ridges.
  - Marker popup reads **`Dungeon (Zombie)` (`POSSIBLE`)** at **`X: 47855, Y: -51, Z: -80546`** (surface: `Deep Ocean`, `Y: 40`).

## Decryption Script

No code was saved for this challenge; the steps above are the record of the solve.

## Result

Visual and tile-by-tile verification on Chunkbase confirm the Zombie Dungeon coordinates on seed `5617016058293432750`.

## Flag

`X: 47855, Z: -80546` (`Y: -51`, seed `5617016058293432750`)
