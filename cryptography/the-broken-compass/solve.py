"""Usage: python -I solve.py ../The_Broken_Compass.html"""
import json, sys
s = open(sys.argv[1], encoding="utf8").read()
i = s.find('id="puzzle-data"')
D = json.loads(s[s.find(">", i)+1:s.find("</script>", i)])
DIR = [(-1, 0), (0, 1), (1, 0), (0, -1)]

def turn(p):
    return dict(id=p["id"], h=p["w"], w=p["h"], cells=[{**a, "r": a["c"], "c": p["h"]-1-a["r"], "e": [a["e"][3], *a["e"][:3]]} for a in p["cells"]])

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

def rot(r, c, k):
    for _ in range(k): r, c = c, 19-r
    return r, c

def scan(m):
    if m.startswith("spiral"):
        a = []
        for q in range(10):
            b = 19-q
            a += [(q, c) for c in range(q, b+1)] + [(r, b) for r in range(q+1, b+1)] + [(b, c) for c in range(b-1, q-1, -1)] + [(r, q) for r in range(b-1, q, -1)]
        return [(19-r, 19-c) for r, c in a] if m.endswith("se") else a
    a = []
    for i in range(20):
        for j in range(20):
            k = 19-j if "snake" in m and i % 2 else j
            r, c = (k, i) if m.startswith("col") else (i, k)
            a.append((19-r, 19-c) if m.endswith("se") else (r, c))
    return a

sols = list(pack({}, D["pieces"], []))
print("assemblies:", len(sols))
SCANS = "row-nw row-snake-nw row-snake-se col-nw col-snake-nw col-snake-se spiral-nw spiral-se".split()
for b, how in sols:
    print(how)
    g = {k: a["s"] for k, a in b.items()}; bad = 0
    for r in range(10):
        for c in range(10):
            f = [rot(r, c, k) for k in range(4)]; v = [g[x] for x in f]
            if v.count("?") > 1 or v.count("O") > 1 or ("?" not in v and v.count("O") != 1): bad += 1
            for x in f:
                if g[x] == "?": g[x] = "X" if "O" in v else "O"
    print("rule violations:", bad, "holes:", list(g.values()).count("O"))
    def read(n, start, step, m):
        t = ""
        for q in range(4):
            vis = {rot(r, c, (start+q*step) % 4) for (r, c), x in g.items() if x == "O"}
            t += "".join(D["grids"][n][r][c] for r, c in scan(m) if (r, c) in vis)
        return t.replace("·", " ")
    for name, st, step in (("WREN", 1, 1), ("MOTH", 3, -1)):
        print("I", name, read(0, st, step, "row-snake-nw"))
    # settings below come from the decoded text of the previous burst
    print("II ", read(1, 3, 1, "col-snake-se"))
    last = read(2, 2, -1, "spiral-nw").split("#")[0]
    print("III", last)
    import re
    lab = dict(re.findall(r"(NORTH|EAST|SOUTH|WEST)=(\w+)", last))
    print("BYPASS_CTF{" + "_".join(lab[k] for k in ("NORTH", "EAST", "SOUTH", "WEST")) + "}")
