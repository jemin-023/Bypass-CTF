# Winter Protocol

**Category:** Miscellaneous · **Points:** 200

## Challenge Overview

A text file. Line 1 is a JSON header, and the other 55 lines are `sequence|base85 ciphertext`.

## Initial Insight

The header contains a layered graph. The route through it that maximises reward under a cost budget of 228 spells out the first key:

`DISPATCH-F9079D285EC075D731C6DBD159CC7C484DFD95E70E09F47C`

Every record then depends on the answers to the one before it, so the records have to be solved strictly in order.

## Approach (budgeted longest path, chained puzzles)

1. Solve the header graph (budget 228) and read the glyphs along the best route.
2. Decrypt record 1 with that string.
3. Solve both puzzle cases in each record, then use the two answers to open the next one.
4. Keep every solver reusable, because puzzle types repeat.

## Key Derivation & Decryption

```
keystream = SHAKE256("WP" || u32be(seq) || previous)
plain     = zlib.inflate(base85decode(record) XOR keystream)
```

`previous` is the dispatch key for record 1. For record N it is record N-1's canonical answers, one per case and in order, joined by a line feed.

## Decryption Script

The code below is the saved solving code, copied byte for byte. Paths such as `/tmp/...` are the ones used while solving.

The starting dispatch key came from our own earlier work on the header graph, so there is no script for that step here.

**[`wp.py`](wp.py)**: record decryption

```python
import sys;sys.path.insert(0,'/tmp/s')
from g import *
from g import summ
import base64
LN=open('Winter_Protocol.txt').read().split('\n');HD=json.loads(LN[0]);C={int(l.split('|',1)[0]):l.split('|',1)[1] for l in LN[1:] if '|' in l}
def wop(n,prev):
  for dec in (base64.b85decode,base64.a85decode):
    try:c=dec(C[n])
    except ValueError:continue
    k=hashlib.shake_256(b'WP'+struct.pack('>I',n)+prev.encode()).digest(len(c));return zlib.decompress(bytes(x^y for x,y in zip(c,k)))
```

**[`w_log.py`](w_log.py)**: representative solver: two clock-skewed logs

```python
#Last Logbook: Anonymous Media
from g import *
def solve(o):
  q={x['name']:x['json'] for x in o};H=q['headers.json'];F={}
  for m in('amber','obsidian'):
    of=collections.Counter(c['raw']-c['trusted'] for c in H['clock_calibration'] if c['medium']==m).most_common(1)[0][0]
    F[m]=[(f['raw_time']-of,f['fragment']) for f in q[m+'.json']['fragments']]
  V=collections.defaultdict(set)
  for h in H['headers']:
    A,B=({f for t,f in F[m] if abs(t-h['time'])<=2} for m in('amber','obsidian'))
    for a in A:
      p=hashlib.sha256(f"{h['id']}|{h['sequence']}|{h['time']}|{a}".encode())
      for b in B:
        z=p.copy();z.update(f"{b}|{h['parent']}".encode())
        if z.hexdigest()==h['digest']:V[h['digest']].add((h['id'],h['sequence'],h['parent'],a+b))
  cur=H['terminal'];ch=[];print(len(V))
  for s in range(H['records']-1,-1,-1):
    l=[v for v in V[cur] if v[1]==s];assert len(l)==1,(s,l);ch.append(l[0]);cur=l[0][2]
  assert cur==H['genesis'];ch.reverse();return ','.join(c[0] for c in ch)+'|'+sha(''.join(c[3] for c in ch))
```

**[`w_lab.py`](w_lab.py)**: representative solver: labyrinth with keys and timed gates

```python
#Locked Circuit: Clockwork Labyrinth
from g import *
import heapq
def solve(o):
  j=o[0]['json'];G=j['rows'];out=[]
  pos={c:(y,x) for y,r in enumerate(G) for x,c in enumerate(r) if c in 'SX'}
  for pm in (0b0101,0b1010):
    def nxt(s):
      y,x,k,d,w,t=s;r=[]
      for ch,dy,dx in(('D',1,0),('L',0,-1),('R',0,1),('U',-1,0),('W',0,0)):
        if ch=='W':r.append((ch,1,(y,x,k,d,w,(t+1)%5)));continue
        Y,X=y+dy,x+dx;c=G[Y][X]
        if c=='#':continue
        co=3 if c=='~' else 1;T=(t+co)%5;K,D,W=k,d,w
        if c in 'abc':K|=1<<'abc'.index(c)
        elif c in 'ABC':
          b=1<<'ABC'.index(c)
          if not d&b:
            if not k&b:continue
            D|=b
        elif c in '1234':W^=1<<int(c)-1
        elif c=='!' and w!=15:continue
        elif c=='%' and w&pm!=pm:continue
        elif c=='?' and T>1:continue
        elif c=='X' and not(k==7 and d==7 and w==15):continue
        r.append((ch,co,(Y,X,K,D,W,T)))
      return r
    s0=(*pos['S'],0,0,0,0);seen={s0};st=[s0];rev=collections.defaultdict(list);goal=[]
    while st:
      s=st.pop()
      if s[:2]==pos['X']:goal.append(s);continue
      for ch,co,n in nxt(s):
        rev[n].append((co,s))
        if n not in seen:seen.add(n);st.append(n)
    di={g_:0 for g_ in goal};Q=[(0,g_) for g_ in goal];heapq.heapify(Q)
    while Q:
      d,s=heapq.heappop(Q)
      if d>di[s]:continue
      for co,p in rev[s]:
        if d+co<di.get(p,1e9):di[p]=d+co;heapq.heappush(Q,(d+co,p))
    if s0 not in di:continue
    s=s0;m=''
    while di[s]:
      ch,co,n=next(z for z in nxt(s) if di.get(z[2],1e9)+z[1]==di[s]);m+=ch;s=n
    out.append(f'{di[s0]}|{m}');print(len(seen),di[s0])
  return out
```

**[`w_quad.py`](w_quad.py)**: representative solver: sparse quadratic fit

```python
#Sparse Quadratic Instrument
from g import *
def solve(o):
  j=o[0]['json'];E=[([1]+x+[x[a]*x[b]%257 for a,b in itertools.combinations(range(7),2)],y) for x,y in j['probes']]
  return ','.join(map(str,rob(E,257,29,len(E)-18)))
```

Also in the scripts folder:

- [`wauto.py`](wauto.py): chain driver: tries answer combinations until the next record opens

## Puzzle Types

| Puzzle type | Method |
|---|---|
| Carry cipher, mixed radix, differential stream | algebraic inversion |
| Road time audit, itineraries, curfew transit route | constrained search |
| Clockwork labyrinth (keys, doors, timed gates) | shortest path over the full state |
| Glass Orchard (bitmap lattices with decoys) | CRC32 filtering of candidate frames |
| Weighted syntax | CKY parsing |
| Job shop, bin packing, graph colouring | exact search |
| Mosaic reconstruction, signed seating | constraint solving |
| Sparse quadratic instrument, quadratic residues | robust fitting, modular roots |
| Clock drift, payments ledger | consistency checking |

## Result

Records 1 to 54 are all solved. Record 55 holds only the flag. Because each record opens only with the right answers to the one before it, the final flag confirms the whole chain. A few answers, such as graph colouring and bin packing, had no hash of their own and were confirmed only by the next record decrypting.

## Flag

`BYPASS_CTF{winter_protocol_ab5a310c75cfd31b3c68c296e79018fb}`
