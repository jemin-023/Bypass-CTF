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
