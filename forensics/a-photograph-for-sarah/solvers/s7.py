import sys,os,json,itertools,zlib
from collections import defaultdict
D=sys.argv[1]; card=json.load(open(D+'/rack-card.json')); P=card['field']; K=card['degree']+1
G=defaultdict(list)
for f in os.listdir(D+'/shards'):
    d=open(D+'/shards/'+f,'rb').read()
    tag=d[:10]; x=d[10]; v=[int.from_bytes(d[11+2*i:13+2*i],'big') for i in range(20)]
    G[tag].append((f[:-4],x,v))
def interp(pts):
    # returns coefficients of poly through pts (x,y) mod P
    n=len(pts); coef=[0]*n
    for i,(xi,yi) in enumerate(pts):
        num=[1]; den=1
        for j,(xj,_) in enumerate(pts):
            if j==i: continue
            num=[(a-xj*b)%P for a,b in zip([0]+num,num+[0])]  # multiply by (x - xj)
            den=den*(xi-xj)%P
        f=yi*pow(den,-1,P)%P
        for k in range(n): coef[k]=(coef[k]+f*num[k])%P
    return coef
ev=lambda c,x:sum(a*pow(x,k,P) for k,a in enumerate(c))%P
chunks={}; bad=[]
for tag,sh in sorted(G.items()):
    print(tag,len(sh),sorted(s[1] for s in sh))
    found=None
    for sub in itertools.combinations(range(len(sh)),K):
        cols=[interp([(sh[i][1],sh[i][2][c]) for i in sub]) for c in range(20)]
        if any(v>255 for col in cols for v in col): continue
        b=[s[0] for s in sh if any(ev(cols[c],s[1])!=s[2][c] for c in range(20))]
        if len(b)==card['corrupt_per_group']:
            found=(cols,b); break
    cols,b=found; bad+=b
    data=bytes(cols[c][r] for r in range(K) for c in range(20))
    idx,L=data[0],data[1]; txt=data[2:2+L]; crc=int.from_bytes(data[2+L:6+L],'big')
    print(idx,L,txt,crc==zlib.crc32(data[:2+L]),b)
    chunks[idx]=txt.decode()
ans=''.join(chunks[i] for i in sorted(chunks))+'|'+','.join(sorted(bad)); print(ans); open('/root/w/a7.txt','w').write(ans)
