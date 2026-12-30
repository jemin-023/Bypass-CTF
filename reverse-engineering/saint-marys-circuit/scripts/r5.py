from lib import *
O=sys.argv[1]
d=load(O,5,1);C=d[0]['json'];K=d[1]['json']
def enc(n):
    a,b,c,e=[n>>i&1 for i in(3,2,1,0)]
    w=[0]*8;w[3],w[5],w[6],w[7]=a,b,c,e
    for p in(1,2,4): w[p]=sum(w[q] for q in range(1,8) if q&p and q!=p)&1
    return w[1:]
E_={n:enc(n) for n in range(16)}
best=[]
for s in range(7):
    r=sorted(((sum((E_[n][c]^x)==o[s] for n,o in K['training']),c,x) for c in range(7) for x in(0,1)),reverse=True);print(r[:2]);best.append(r[0])
perm=[b[1] for b in best];pol=[b[2] for b in best];assert sorted(perm)==list(range(7))
W=C['word_count'];tag={t['tag']:t['actual_plane'] for t in K['plane_tags']}
pl={tag[t]:C['bits'][i*W:(i+1)*W] for i,t in enumerate(C['planes'])}
N=[]
for w in range(W):
    v=[0]*7
    for s in range(7): v[perm[s]]=int(pl[s][w])^pol[s]
    N.append(min(range(16),key=lambda n:sum(a!=b for a,b in zip(E_[n],v))))
B=bytes(N[i]<<4|N[i+1] for i in range(0,W,2));print(B,zlib.crc32(B[:-4])==int.from_bytes(B[-4:],'big'))
a1=B[:-4].decode()+'|'+','.join(map(str,perm))+'|'+''.join(map(str,pol))
d=load(O,5,3)[0]['json'];T=d['transition_cost'];Em=d['emission_cost'];ob=d['observations'];n=len(T)
# backward DP
f=[0 if j==d['terminal'] else 1e9 for j in range(n)]; nx=[]
for o in reversed(ob[1:]):
    c=[[T[i][j]+Em[j][o]+f[j] for j in range(n)] for i in range(n)]
    nx.append([r.index(min(r)) for r in c]);f=[min(r) for r in c]
nx.reverse()
c=[T[d['start']][j]+Em[j][ob[0]]+f[j] for j in range(n)];s=c.index(min(c));P=[s]
for t in nx: s=t[s];P.append(s)
a2=f"{min(c)}|"+''.join(d['states'][s] for s in P)
print(a1);print(a2);save(O,5,a1,a2)
