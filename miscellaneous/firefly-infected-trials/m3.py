from lib2 import *
o=obs(3,0);T=o[0]['compound_traces'];PR=o[1];NM=['XOR','ADD','ROL','SWAP','MIX','MUL','XORMIX'];REG={'SWAP','MIX','XORMIX'}
def ex(op,r,a,b,inv=0):
    if op in('XOR','XORMIX'):r[a]^=b if op=='XOR' else r[b]
    elif op=='ADD':r[a]=(r[a]+(-b if inv else b))&255
    elif op=='MIX':r[a]=(r[a]+(-r[b] if inv else r[b]))&255
    elif op=='ROL':
        k=(-b if inv else b)%8;r[a]=((r[a]<<k)|(r[a]>>(8-k)))&255
    elif op=='SWAP':r[a],r[b]=r[b],r[a]
    else:
        m=b|1;r[a]=r[a]*(pow(m,-1,256) if inv else m)&255
allI=[i for t in T for i in t['instructions']]+PR['instructions']
ops=sorted({i[0] for i in allI});big={i[0] for i in allI if i[2]>=20 or i[1]==i[2]}
C=[]
for p in itertools.permutations(NM):
    M=dict(zip(ops,p))
    if any(M[x] in REG for x in big):continue
    cand=[set(range(20)) for _ in range(20)]
    for t in T:
        r=list(bytes.fromhex(t['before']));e=bytes.fromhex(t['exported_after'])
        for x,a,b in t['instructions']:ex(M[x],r,a,b)
        for s in range(20):cand[s]={k for k in cand[s] if r[k]==e[s]}
        if not all(cand):break
    else:
        print(M,cand);pm=[min(c) for c in cand]
        r=[0]*20
        for s,b in enumerate(bytes.fromhex(PR['exported_terminal'])):r[pm[s]]=b
        for x,a,b in reversed(PR['instructions']):ex(M[x],r,a,b,1)
        C.append(bytes(r).hex()+'|'+','.join(map(str,pm))+'|'+','.join(f'{k}:{M[k]}' for k in ops))
d=obs(3,1)[0];ops=sorted({i[0] for i in d['program']});C2=[]
def st(r,i,M,inv):
    x,a,b,c=i;m=M[x]
    if r[b]%m<r[c]%m:r[a]=(r[a]+(-r[b] if inv else r[b]))&255
    else:r[a]^=r[c]
for p in itertools.permutations((3,5,7,11)):
    M=dict(zip(ops,p))
    for s,I,e in d['probes']:
        r=s[:]
        for i in I:st(r,i,M,0)
        if r!=e:break
    else:
        r=d['terminal'][:]
        for i in reversed(d['program']):st(r,i,M,1)
        h=bytes(r).hex();print(M,h,[hashlib.sha256(z).hexdigest()==d['answer_sha256'] for z in(bytes(r),h.encode())]);C2.append(h)
multi(3,C,C2)
