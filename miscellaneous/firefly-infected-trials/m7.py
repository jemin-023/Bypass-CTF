from lib2 import *
from vm import *
o=obs(7,0);cal={c['channel']:c for c in o[1]['channels']};rs=[]
for r in o[0]['records']:
    c=cal[r['channel']];p=c['modulus'];V=c['test_vectors'];best=(0,)
    for (x,y),(u,v) in itertools.combinations(V,2):
        if (x-u)%p:
            g=(y-v)*pow(x-u,-1,p)%p;b=(y-g*x)%p
            best=max(best,(sum((g*s+b-t)%p==0 for s,t in V),g,b))
    assert best[0]==11
    rs.append((r['channel'],p,(r['captured']-best[2])*pow(best[1],-1,p)%p))
rnd=random.Random(3);L=1<<150
while 1:
    x,m=0,1
    for _,p,a in rnd.sample(rs,16):x+=m*((a-x)*pow(m,-1,p)%p);m*=p
    if x<L and sum(x%p==a for _,p,a in rs)==19:break
print(hashlib.sha256(x.to_bytes(19,'big')).hexdigest()==o[0]['sha256'])
c1=f'{x}|'+','.join(sorted(c for c,p,a in rs if x%p!=a))
O=note2(7)['cases'][1]['observations'];J1={q['name']:q for q in O}
F=J1['assembler-fixtures.json']['json']['fixtures'];src=[];mask=[]
for i in range(3):
    C=Counter((f,q['logical'][f]^bytes.fromhex(q['packed'])[i]) for q in F for f in range(3))
    print(C.most_common(2));(f,k),_=C.most_common(1)[0];src.append(f);mask.append(k)
def unpack(b):
    R=[]
    for i in range(0,len(b),3):
        l=[0]*3
        for j in range(3):l[src[j]]=b[i+j]^mask[j]
        R.append(l)
    return R
T=[(bytes.fromhex(t['before']),unpack(bytes.fromhex(t['packed_stream'])),bytes.fromhex(t['exported_after'])) for t in J1['compound-traces.json']['json']['traces']]
P=unpack(base64.b64decode(J1['program.bin']['base64']));E=bytes.fromhex(J1['terminal.json']['json']['exported']);n=16
allI=[i for t in T for i in t[1]]+P;ops=sorted({i[0] for i in allI});print(ops,len(P),max(i[1] for i in allI))
big={i[0] for i in allI if i[2]>=n or i[1]==i[2]};C2=[]
for p in itertools.permutations(NM):
    M=dict(zip(ops,p))
    if any(M[x] in REG for x in big):continue
    cand=[set(range(n)) for _ in range(n)]
    for s,I,e in T:
        r=list(s)
        for x,a,b in I:ex(M[x],r,a,b)
        for k in range(n):cand[k]={q for q in cand[k] if r[q]==e[k]}
        if not all(cand):break
    else:
        pm=[min(c) for c in cand];print(M,cand);r=[0]*n
        for k,b in enumerate(E):r[pm[k]]=b
        for x,a,b in reversed(P):ex(M[x],r,a,b,1)
        j=lambda v:','.join(map(str,v))
        C2.append('|'.join([bytes(r).hex(),j(src),j(mask),j(pm),j(f'{k}:{M[k]}' for k in ops)]))
multi(7,[c1],C2)
