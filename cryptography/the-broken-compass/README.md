# The Broken Compass

**Category:** Cryptography · **Points:** 150

## Challenge Overview

A self-contained HTML page (`The_Broken_Compass.html`). The JSON in `#puzzle-data` holds 7 stencil pieces and three 20x20 letter grids.

## Initial Insight

The pieces build a stencil for a turning-grille (Fleissner) cipher.

## Approach

1. Assemble the stencil from the 7 pieces.
2. Repair the 25 scarred cells using the grille rule (one hole in each family of four rotations).
3. Read the three bursts in turn. Each decoded burst gives the reading settings for the next.

## Key Derivation & Decryption

1. **Assemble the stencil.** Backtracking over positions and rotations: touching edges must carry the same
   mark, `F` edges must lie on the frame, and the rivet must be at the upper left. Exactly one assembly fits.
2. **Repair the 25 scars.** Each family of four cells (same cell under quarter-turns) has exactly one hole.
   At most one scar per family, so every scar is forced: 100 holes, no violations.
3. **Burst I.** Row snake from NW. Dial WREN (start east, clockwise) gives the handshake `CHECK/EMBER-27/`;
   dial MOTH does not, so WREN is the true dial. The text gives the settings for burst II.
4. **Burst II.** Start west (east + two quarters), clockwise, columns snaking from the SE corner.
   Begins `ACK/QUARRY-41/` as promised and gives the settings for burst III.
5. **Burst III.** Start south (west - one quarter), counterclockwise, spiral inward from NW. Begins `CACHE/9/`:
   NORTH=IT_WAS, EAST=TURNING_GRILLE, SOUTH=CIPHER, WEST=007. Joined N, E, S, W with underscores.

**Decoys:** GATE=STILL_ALIVE, RADIO=NO_SIGNAL, TUNNEL=ECHO_19 (the message calls them false).
Text after `#` in each burst is padding.

## Decryption Script

The scripts are the team's saved solving files, copied unchanged. Paths such as `/home/...` are the ones used while solving.

- [`solve.py`](solve.py)

**Placing and packing the stencil pieces** (from `solve.py`)

```python
def place(p, r0, c0, b):
    new = {}
    for a in p["cells"]:
        r, c = r0+a["r"], c0+a["c"]
        if not (0 <= r < 20 and 0 <= c < 20) or (r, c) in b: return None
        for d, (dr, dc) in enumerate(DIR):
            e, n = a["e"][d], (r+dr, c+dc)
            out = not (0 <= n[0] < 20 and 0 <= n[1] < 20)
            if (e == "F") != out: return None
            if n in b and b[n]["e"][(d+2) % 4] != e: return None
        if a.get("mark") and (r, c) != (0, 0): return None
        new[r, c] = a
    return new

def pack(b, left, how):
    free = next(((r, c) for r in range(20) for c in range(20) if (r, c) not in b), None)
    if free is None: yield b, how; return
    for p in left:
        q = p
        for k in range(4):
            c0 = min(a["c"] for a in q["cells"] if a["r"] == 0)
            n = place(q, free[0], free[1]-c0, b)
            if n: yield from pack({**b, **n}, [x for x in left if x is not p], how+[(p["id"], k*90, free)])
            q = turn(q)
```

**Reading a grid through the turning stencil** (from `solve.py`)

```python
    def read(n, start, step, m):
        t = ""
        for q in range(4):
            vis = {rot(r, c, (start+q*step) % 4) for (r, c), x in g.items() if x == "O"}
            t += "".join(D["grids"][n][r][c] for r, c in scan(m) if (r, c) in vis)
        return t.replace("·", " ")
```

## Result

The third burst begins `CACHE/9/` and gives NORTH=IT_WAS, EAST=TURNING_GRILLE, SOUTH=CIPHER, WEST=007. The GATE, RADIO and TUNNEL strings are decoys the message itself calls false.

Run with `python3 -I solve.py ../The_Broken_Compass.html`.

## Flag

`BYPASS_CTF{IT_WAS_TURNING_GRILLE_CIPHER_007}`
