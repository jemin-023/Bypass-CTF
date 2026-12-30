import json,itertools
E={e['name']:e['json'] for e in json.load(open('note4.json'))['evidence']}
T=[(bytes.fromhex(t['before']),t['instructions'],bytes.fromhex(t['exported_after'])) for t in E['calibration.json']['compound_traces']]
P=E['program.json'];N=E['calibration.json']['registers']
ops=sorted({i[0] for t in T for i in t[1]}|{i[0] for i in P['instructions']});print(ops)
names=['XOR','ADD','ROL','SWAP','MIX','MUL','XORMIX']
rol=lambda x,k:((x<<k)|(x>>(8-k)))&255 if k else x
def run(r,ins,m,inv=False):
    r=list(r)
    for o,a,b in (reversed(ins) if inv else ins):
        n=m[o]
        if n=='XOR':r[a]^=b
        elif n=='ADD':r[a]=(r[a]+(-b if inv else b))&255
        elif n=='ROL':r[a]=rol(r[a],(-b if inv else b)%8)
        elif n=='SWAP':r[a],r[b]=r[b],r[a]
        elif n=='MIX':r[a]=(r[a]+(-r[b] if inv else r[b]))&255
        elif n=='MUL':r[a]=r[a]*(pow(b|1,-1,256) if inv else b|1)&255
        else:r[a]^=r[b]
    return r
T.sort(key=lambda t:len(t[1]))
sols=[]
for p in itertools.permutations(names):
    m=dict(zip(ops,p))
    if any(m[o] in('SWAP','MIX','XORMIX') and (b>=N or a==b) for t in T for o,a,b in t[1]):continue
    cand=[set(range(N)) for _ in range(N)];ok=True
    for b,ins,x in T:
        s=run(b,ins,m)
        if sorted(s)!=sorted(x):ok=False;break
        for k in range(N):cand[k]={c for c in cand[k] if s[c]==x[k]}
        if not all(cand):ok=False;break
    if ok:sols.append((m,cand))
print(len(sols),[(m,[len(c) for c in cs]) for m,cs in sols])
m,c=sols[0];perm=[next(iter(x)) for x in c];assert sorted(perm)==list(range(N))
x=bytes.fromhex(P['exported_terminal']);r=[0]*N
for k,i in enumerate(perm):r[i]=x[k]
init=run(r,P['instructions'],m,True);assert run(init,P['instructions'],m)==r
open('a4.txt','w').write(bytes(init).hex()+'|'+','.join(map(str,perm))+'|'+','.join(f'{o}:{m[o]}' for o in ops))
