import sys,json,itertools,hashlib
O=sys.argv[1]
d=json.load(open(O+'/r2_1_DATA'));T=d[0]['json']['compound_traces'];P=d[1]['json']
rol=lambda a,b:((a<<(b%8))|(a>>(8-b%8)))&255
NM=['XOR','ADD','ROL','SWAP','MIX','MUL','XORMIX']
def step(r,op,a,b):
    if op=='XOR': r[a]^=b
    elif op=='ADD': r[a]=(r[a]+b)&255
    elif op=='ROL': r[a]=rol(r[a],b)
    elif op=='SWAP': r[a],r[b]=r[b],r[a]
    elif op=='MIX': r[a]=(r[a]+r[b])&255
    elif op=='MUL': r[a]=r[a]*(b|1)&255
    else: r[a]^=r[b]
ops=sorted({i[0] for t in T for i in t['instructions']});print(ops)
big=[o for o in ops if any(i[0]==o and i[2]>=20 for t in T for i in t['instructions'])];print('imm',big)
from collections import Counter
sols=[]
for p in itertools.permutations(NM):
    m=dict(zip(ops,p))
    if any(m[o] in('SWAP','MIX','XORMIX') for o in big): continue
    cand=[set(range(20)) for _ in range(20)];ok=1
    for t in T:
        r=list(bytes.fromhex(t['before']))
        for o,a,b in t['instructions']: step(r,m[o],a,b)
        e=bytes.fromhex(t['exported_after'])
        if sorted(r)!=sorted(e): ok=0;break
        for s in range(20): cand[s]={c for c in cand[s] if r[c]==e[s]}
        if not all(cand): ok=0;break
    if ok: sols.append((m,cand));print(m,cand)
m,cand=sols[0];bus=[min(c) for c in cand];assert len(sols)==1 and sorted(bus)==list(range(20))
r=[0]*20
for s,v in enumerate(bytes.fromhex(P['exported_terminal'])): r[bus[s]]=v
for o,a,b in reversed(P['instructions']):
    k=m[o]
    if k=='ADD': r[a]=(r[a]-b)&255
    elif k=='ROL': r[a]=rol(r[a],-b%8)
    elif k=='MIX': r[a]=(r[a]-r[b])&255
    elif k=='MUL': r[a]=r[a]*pow(b|1,-1,256)&255
    else: step(r,k,a,b)
a1=bytes(r).hex()+'|'+','.join(map(str,bus))+'|'+','.join(f'{o}:{m[o]}' for o in ops)
q=json.load(open(O+'/r2_3_DATA'))[0]['json']
D={(s,o):(i,n) for s,i,o,n in q['probes']};s=0;x=''
for o in q['target']: i,s=D[s,o];x+=str(i)
print(hashlib.sha256(x.encode()).hexdigest()==q['answer_sha256'])
open(O+'/a2','w').write(a1+'\n'+x);print(a1,x)
