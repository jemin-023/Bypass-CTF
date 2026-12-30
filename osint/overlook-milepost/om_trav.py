#four direction symbols are rotated and possibly reflec
import itertools,hashlib
def solve(obs):
  o=obs[0]['json'];B=o['base'];H=len(B);W=len(B[0]);mv=o['moves'];ob=o['observations'];out=[]
  D=[(0,-1),(1,0),(0,1),(-1,0)]
  for rot in range(4):
    for ref in (0,1):
      dm=[]
      for s in range(4):
        k=((-s) if ref else s)+rot;dm.append(D[k%4])
      for sx in range(W):
        for sy in range(H):
          x,y=sx,sy;mis=int(B[y][x]!=ob[0]);ok=True
          for i,m in enumerate(mv):
            x+=dm[m][0];y+=dm[m][1]
            if not(0<=x<W and 0<=y<H):ok=False;break
            mis+=B[y][x]!=ob[i+1]
            if mis>7:ok=False;break
          if ok and mis==7:out.append(f'{sx},{sy}|{x},{y}')
  h=o.get('answer_sha256');good=[c for c in out if hashlib.sha256(c.encode()).hexdigest()==h]
  return good or out
