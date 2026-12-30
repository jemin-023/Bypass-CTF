import json,numpy as np,hashlib
d=json.load(open('pages/page14.txt'));o=d['evidence'][0]['json'];N=o['nominal_samples'];al=o['alphabet']
P=np.array(o['pilot'],float);R=np.array(o['recording'],float)
import sys;mode=int(sys.argv[1])
def basis(s,L):
    n=np.arange(L)
    ph=2*np.pi*(14*n/L+s*n*n/(2*L*L)) if mode==2 else 2*np.pi*(14*n/N+s*n*n/(2*N*(N if mode==0 else L)))
    return np.stack([np.cos(ph),np.sin(ph)],1)
cache={}
def r2(seg,s,L):
    if (s,L) not in cache:
        B=basis(s,L);cache[(s,L)]=B@np.linalg.pinv(B)
    pr=cache[(s,L)]@seg;return pr@pr/(seg@seg)
# DP over pilot: 32 symbols in order, unknown s (distinct) and L each
pos=0;params=[]
# greedy with lookahead via DP on positions
INF=-1e18
# dp[k][pos]=best score
dp=[{0:(0,None)}]
for k in range(32):
    nd={}
    for p,(sc,_) in dp[-1].items():
        for L in range(79,98):
            if p+L>len(P): continue
            seg=P[p:p+L]
            bs=max((r2(seg,s,L),s) for s in range(-16,17))
            v=sc+bs[0]
            if p+L not in nd or nd[p+L][0]<v: nd[p+L]=(v,(p,L,bs[1],bs[0]))
    dp.append(nd)
assert len(P) in dp[-1]
p=len(P);ch=[]
for k in range(32,0,-1):
    v,(pp,L,s,q)=dp[k][p];ch.append((al[k-1],L,s,round(q,3)));p=pp
ch=ch[::-1];print(ch);print(len(set(c[2] for c in ch)))
json.dump([[c[0],c[1],c[2]] for c in ch],open('/root/work/p14_book.json','w'))
book={c[2]:c[0] for c in ch}
out=[];qs=[]
for k in range(len(R)//89):
    seg=R[89*k:89*k+89];q,s=max((r2(seg,s,89),s) for s in range(-16,17));out.append(book.get(s,'?'));qs.append(round(q,2))
m=''.join(out);print(m,qs);print(hashlib.sha256(m.encode()).hexdigest()==o['answer_sha256']);open('/root/work/a14.txt','w').write(m)
