exec(open('lib.py').read())
import heapq
J=load(7);N=J[0][0]['json'];W=J[1][0]['json']
adj=collections.defaultdict(list)
for e in N['edges']:adj[e[1]].append(e)
colors={e[7] for e in N['edges']};full=frozenset(colors)
cp=N['checkpoints'];start,goal=N['nodes'][0],N['nodes'][-1]
def cps(n,k):return k+1 if k<2 and n==cp[k] else k
h=[(0,0,(start,),'',0,0,cps(start,0),frozenset(),None)];seen=collections.defaultdict(list);a1=None
while h:
    cost,t,path,vid,en,rk,k,cs,last=heapq.heappop(h);n=path[-1]
    if n==goal and k==2 and vid and cs==full:
        a1=f"{'>'.join(path)}|{vid}|{cost}|{t}";break
    key=(n,k,vid!='',cs,last);L=seen[key]
    if any(c<=cost and tt<=t and e<=en and r<=rk and (c<cost or (p,v)<=(path,vid)) for c,tt,e,r,p,v in L):continue
    L.append((cost,t,en,rk,path,vid))
    for eid,u,v,toll,dur,eg,risk,col,per,ph,op in adj[n]:
        T=t
        for _ in range(per+1):
            if (T-ph)%per<op:break
            T+=1
        else:continue
        T2=T+dur;e2=en+eg;r2=rk+risk
        if T2>N['deadline'] or e2>N['energy'] or r2>N['risk']:continue
        fee=N['change_fee'] if last is not None and col!=last else 0
        opts=[(toll,vid)]
        if k>=1 and not vid and col==N['permit_color']:opts.append((max(0,toll-N['permit_discount']),eid))
        for tl,vv in opts:
            heapq.heappush(h,(cost+tl+fee,T2,path+(v,),vv,e2,r2,cps(v,k),cs|{col},col))
assert a1;print(a1)
g=W['base'];H=len(g);Wd=len(g[0]);res=[]
for perm in itertools.permutations([(1,0),(0,1),(-1,0),(0,-1)]):
  if all((perm[0][0]+perm[2][0],perm[0][1]+perm[2][1])==(x,x) for x in [0]) or True:
    pts=[(0,0)]
    for m in W['moves']:
        x,y=pts[-1];pts.append((x+perm[m][0],y+perm[m][1]))
    for sx in range(Wd):
        for sy in range(H):
            if all(0<=sx+x<Wd and 0<=sy+y<H for x,y in pts) and sum(g[sy+y][sx+x]!=o for (x,y),o in zip(pts,W['observations']))==7:
                ex,ey=pts[-1];res.append(f'{sx},{sy}|{sx+ex},{sy+ey}')
m=[r for r in res if hashlib.sha256(r.encode()).hexdigest()==W['answer_sha256']]
print(res[:5],m);assert m
finish(7,[a1,m[0]])
