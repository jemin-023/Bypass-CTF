from nb import *
def route(j):
  adj=collections.defaultdict(list)
  for e in j['edges']:adj[e[1]].append(e)
  allc=0
  for e in j['edges']:allc|=1<<e[7]
  s=j['nodes'][0];g_=j['nodes'][-1];cps=j['checkpoints'];F=collections.defaultdict(list)
  Q=[(0,0,(s,),'',0,0,-1,0,0,0)];best=None
  while Q:
    c,t,sq,ve,en,rk,lc,mk,st,v=heapq.heappop(Q);u=sq[-1]
    if best and c>best[0]:break
    L=F[u,lc,mk,st,v];
    if any(a[0]<=c and a[1]<=t and a[4]<=en and a[5]<=rk and ((a[0]<c or a[1]<t) and 0 or (a[2],a[3])<=(sq,ve)) for a in L):continue
    if any(a[0]<c and a[1]<=t and a[4]<=en and a[5]<=rk for a in L):continue
    L.append((c,t,sq,ve,en,rk))
    if u==g_:
      if st==2 and v==2 and mk==allc:
        z=(c,t,sq,ve);best=z if best is None or z<best else best
      continue
    for i,_,w,toll,d,e,r,col,p,ph,op in adj[u]:
      dt=t
      while (dt-ph)%p>=op:dt+=1
      nt=dt+d
      if nt>j['deadline'] or en+e>j['energy'] or rk+r>j['risk']:continue
      fee=j['change_fee'] if lc not in(-1,col) else 0
      ns=st+1 if st<2 and w==cps[st] else st
      op_=[(toll,v,ve)]
      if v==1 and col==j['permit_color']:op_.append((max(0,toll-j['permit_discount']),2,i))
      for x,nv,nve in op_:
        if ns==1 and st==0:nv=1
        heapq.heappush(Q,(c+x+fee,nt,sq+(w,),nve,en+e,rk+r,col,mk|1<<col,ns,nv))
  return f"{'>'.join(best[2])}|{best[3]}|{best[0]}|{best[1]}"
if __name__=='__main__':
  a=route(NL(1)['evidence'][0]['json']);print(a);nsave(1,a)
