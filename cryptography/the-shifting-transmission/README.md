# The Shifting Transmission

**Category:** Cryptography · **Points:** 150

**Flag:** `BYPASS_CTF{ashes_remember_every_footstep_through_the_snow}`

## Challenge Overview

A 65-second AVI (720x405, 12 fps) shows a recovery protocol, ten damaged 5x5 plates and a 40-letter ciphertext. We have to rebuild the changing key and decrypt it.

## 1. Extracting the data

```bash
mkdir frames
ffmpeg -i The_Shifting_Transmission.avi -fps_mode passthrough frames/f%05d.png

# contact sheet, one tile per second
ffmpeg -i The_Shifting_Transmission.avi \
  -vf "select='not(mod(n\,12))',scale=360:-1,tile=5x13:padding=4:color=red" \
  -frames:v 1 sheet.png
```

The plate letters were transcribed by hand from full-resolution frames. U has a flat bottom and V a pointed one. The only U on the plates is in D8.

### Rules given in the video

- 10 exposures, of which 8 are genuine states and 2 are corrupted.
- One 5x5 master square, I and J sharing a cell. Each symbol appears once.
- Blank cells are erased letters. Visible letters must not be altered.
- The amber notch marks the original top-left. If it is lost, the orientation has to be inferred.
- The first row walks down four times by swapping with the row directly below. Then the new top row walks down three times. Columns never move.
- Each state enciphers five letters: one row down, one column right, wrapping at the edges.

### Ciphertext

```
QYUOY XOFOF ROXOG FXPSK NFYFO IFWCN KEUFU OVAKN
word lengths: 5-8-5-8-7-3-4
```

## 2. The math

### Key schedule

Let `M(r, c)` be the unknown master square, with `r, c` from 0 to 4. State `i` is a row permutation `σ_i` of it:

    G_i(r, c) = M(σ_i(r), c)

Starting from the identity, apply adjacent swaps at positions (0,1), (1,2), (2,3), (3,4), then (0,1), (1,2), (2,3).

| State | Swap | Master rows, top to bottom |
|---|---|---|
| 1 | none | 0 1 2 3 4 |
| 2 | (0,1) | 1 0 2 3 4 |
| 3 | (1,2) | 1 2 0 3 4 |
| 4 | (2,3) | 1 2 3 0 4 |
| 5 | (3,4) | 1 2 3 4 0 |
| 6 | (0,1) | 2 1 3 4 0 |
| 7 | (1,2) | 2 3 1 4 0 |
| 8 | (2,3) | 2 3 4 1 0 |

### Rotation

One clockwise quarter turn of a 5x5 grid is

    R(r, c) = (c, 4 - r)

A notch at the top-left means no turn. A notch at the bottom-left needs one turn (G9, Q3, F2), because `R(4, 0) = (0, 0)`. Plates with no notch can take any of k = 0, 1, 2, 3.

### Constraints

If plate `P` with rotation `k` is state `i`, every visible letter `v` at `(r, c)` in `R^k(P)` forces

    M(σ_i(r), c) = v

A placement is valid only if:
1. no master cell receives two different letters, and
2. no letter is assigned to two different cells.

We need an injective assignment of 8 of the 10 plates to the 8 states that satisfies both. Backtracking over states, and rejecting a branch at its first conflict, finds **exactly one** solution.

### Decryption

For ciphertext letter number `j` (from 0), the state is `floor(j / 5) mod 8`. If the letter sits at `(r, c)` in that state's grid, the plaintext is

    p = G_i((r - 1) mod 5, (c - 1) mod 5)

Worked example with state 1 (the master square):

| Cipher | Position | Minus (1,1) | Plain |
|---|---|---|---|
| Q | (3,2) | (2,1) | A |
| Y | (0,1) | (4,0) | S |
| U | (3,4) | (2,3) | H |

## 3. Solver

Rows and columns are zero-based. `'Z00'` means letter Z at row 0, column 0, as the plate appears on screen.

```python
import itertools
def g(s): return {(int(c[1]),int(c[2])):c[0] for c in s.split()}
P={'G9':g('Z00 W03 E11 G20 C24 B41'),'M1':g('B02 R11 C20 I30 H34'),'W2':g('N14 L34 X42 V43 K44'),
'Q3':g('O03 T13 X21 V23 P31 L40'),'H5':g('B02 A13 C20 G23 T31 M34 Z43'),'K6':g('N03 C23 E31 Z42 F43'),
'F2':g('Z01 Q23 P24 D33 B43'),'B7':g('M10 I13 S30 B42 V44'),'C3':g('O00 E11 Z20 V33 Y43 N44'),
'D8':g('Z04 U14 V21 S30 F44')}
def rot(d,k):  # k quarter turns clockwise
    for _ in range(k): d={(c,4-r):v for (r,c),v in d.items()}
    return d
rots={n:[0,1,2,3] for n in P}
for n in ('G9','Q3','F2'): rots[n]=[1]   # notch bottom-left
rots['D8']=[0]                            # notch top-left
# states: row i of state = master row order[i]
order=list(range(5));S=[order[:]];p=0
for n in (4,3):
    p=0
    for _ in range(n):
        order[p],order[p+1]=order[p+1],order[p];p+=1;S.append(order[:])
assert len(S)==8
sols=[]
def bt(i,m,inv,used):
    if i==8: sols.append((dict(m),dict(used)));return
    # choose plate/rotation for state i
    for n in P:
        if n in used: continue
        for k in rots[n]:
            m2=dict(m);inv2=dict(inv);ok=True
            for (r,c),v in rot(P[n],k).items():
                q=(S[i][r],c)
                if m2.get(q,v)!=v or inv2.get(v,q)!=q: ok=False;break
                m2[q]=v;inv2[v]=q
            if ok: used[n]=(i,k);bt(i+1,m2,inv2,used);del used[n]
bt(0,{},{},{})
ct="QYUOYXOFOFROXOGFXPSKNFYFOIFWCNKEUFUOVAKN"
print(S);print(len(sols))
seen=set()
for m,u in sols:
    inv={v:q for q,v in m.items()}
    pt=''
    for j,ch in enumerate(ct):
        o=S[(j//5)%8]
        if ch not in inv: pt+='?';continue
        r,c=inv[ch];vr=o.index(r)
        v=m.get((o[(vr-1)%5],(c-1)%5),'.');pt+=v
    w=[];x=0
    for l in (5,8,5,8,7,3,4): w.append(pt[x:x+l]);x+=l
    sq=''.join(m.get((r,c),'.') for r in range(5) for c in range(5))
    if (sq,pt) not in seen:
        seen.add((sq,pt));print(' '.join(w),'|',sq,u)
```

Run it with `python3 solve.py`. It prints the eight row orders, the number of solutions, then the plaintext, the master square (row by row) and `{plate: (state index, quarter turns)}`.

## 4. Result

Master square:

```
N Y C I F
K V X M W
L A G H Z
B D Q E U
S R P T O
```

| State | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Plate | C3 | K6 | F2 | W2 | H5 | M1 | D8 | G9 |
| Clockwise rotation | 180° | 270° | 90° | 180° | 270° | 270° | 0° | 90° |

Q3 and B7 are the corrupted exposures.

Plaintext: **ASHES REMEMBER EVERY FOOTSTEP THROUGH THE SNOW**

`BYPASS_CTF{ashes_remember_every_footstep_through_the_snow}`
