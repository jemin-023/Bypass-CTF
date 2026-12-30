# Dead Air II

**Category:** Miscellaneous · **Points:** 250

## Challenge Overview

A chain of eight puzzles inside a mock operating system (author jasuskixd), ending in a live tracking game and a 15-letter cipher. It is a different challenge from Dead Air.

## Initial Insight

Rules for one puzzle are often hidden in another app, so read all eight apps first.

## Approach

Brute-force the small search spaces in Python instead of guessing, and keep every answer, because later puzzles index into them.

## Key Derivation & Decryption

1. **Power:** six switches apply six unknown operations to a ring of five digits mod 7. Trying all 720 assignments against three sample rows leaves one: A=5, B=6, C=2, D=4, E=3, F=1. Result `333225152133636`.
2. **Dispatch:** callers in arrival slots 1, 6 and 7 are replays and answer backwards. Testing all 8! orders against the 18 answers gives `FBAHGDCE`.
3. **Radio:** pulse n starts on F and walks the order backwards (F, E, C, D, G, H, A, B), drift 6 marks per pulse, head (Power digit + 6n) mod 7, replayed callers' tapes read backwards. Result `545663403336412`.
4. **Floor plan:** breadth-first search over both runners, the dial, the bars and Dev's echoed command finds `NESWSWSSESENW` for the East exit (13 moves). The choice is permanent and fixes later rules: normal plates, clockwise film, add both pads.
5. **Console:** nine plates tile a 6×6 rack with only rotation free. The only tiling reads `DDIIIEDCIHHEDCCHEEBBCHGGBBAFGGAAAFFF`.
6. **Memory:** fifteen beads on a circle, replayed callers have endpoints swapped. Backtracking gives `AMDGBELHJCPKNQF`.
7. **Isolation:** six of lines A-Y are HOT; (hot lines in group + pad I + pad II) mod 36 equals the meter. Checking every 6-line set leaves `BJMOUW`.
8. **Live lock:** a hand-eye game, passed by hand. It unlocks the final cipher.

### Final sequence

Film positions are numbered from 0, and the hand starts at 0 moving forward. For each beat n from 0 to 14: take the next caller in check-in order (a replayed caller flips direction, and it stays flipped); hop radio digit n + 1 beads; turn the bead letter into its value, add n, mod 25, to pick a line; from rack socket position + 1 move forward by the hop if the line is HOT, backward if not, wrapping on 36; record the letter.

## Decryption Script

The team's final-sequence code, as sent. Scripts for circuits 1 to 7 were not sent.

```python
order, radio = 'FBAHGDCE', '545663403336412'
film = 'AMDGBELHJCPKNQF'
rack = 'DDIIIEDCIHHEDCCHEEBBCHGGBBAFGGAAAFFF'
p, d, out = 0, 1, ''
for n in range(15):
    if order[n % 8] in 'FDC':
        d = -d
    h = int(radio[n]) + 1
    p = (p + d * h) % 15
    line = 'ABCDEFGHIJKLMNOPQRSTUVWXY'[(int(film[p], 36) + n) % 25]
    out += rack[(p + (h if line in 'BJMOUW' else -h)) % 36]
print(out)  # HHCFCFIEFDCADII
```

## Result

The game shows the first two beats, a useful check. Entering `HHCFCFIEFDCADII` takes the broadcast off air and shows the flag.

## Flag

`BYPASS_CTF{l00k_f0r_th3_l1ght_9585a3be8211f2f6b279474331ee765f035392fc4ca721c9}`
