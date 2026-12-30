from lib2 import *
d=obs(6,0)[0];w=d['weights'];bad={frozenset(p) for p in d['incompatibilities']};n=len(w)
subs=[s for k in range(1,n+1) for s in itertools.combinations(range(n),k) if sum(w[i] for i in s)<=d['capacity'] and not any(frozenset(p) in bad for p in itertools.combinations(s,2))]
by=defaultdict(list)
for s in subs:by[s[0]].append(s)
for k in range(5,10):
    S=[]
    def go(rem,ch):
        if not rem:S.append(ch);return
        if len(ch)==k or sum(w[i] for i in rem)>(k-len(ch))*d['capacity']:return
        for s in by[min(rem)]:
            if rem.issuperset(s):go(rem-set(s),ch+(s,))
    go(frozenset(range(n)),())
    if S:break
fm=lambda s:f'{k}|'+';'.join(','.join(map(str,c)) for c in s)
print(k,len(S));C1=list(dict.fromkeys([fm(min(S)),fm(min(S,key=lambda s:sum(s,()))),min(map(fm,S))]));print(C1)
d=obs(6,1)[0];NM=['XOR','ADD','ROT','SWAP','MIX','MUL','ANDXOR'];Q=65535
def ex(o,r,a,b,inv=0):
    if o=='XOR':r[a]^=b
    elif o=='ADD':r[a]=r[a]+(-b if inv else b)&Q
    elif o=='ROT':
        s=(-b if inv else b)%16;r[a]=(r[a]<<s|r[a]>>16-s)&Q
    elif o=='SWAP':r[a],r[b]=r[b],r[a]
    elif o=='MIX':r[a]=r[a]+(-r[b] if inv else r[b])&Q
    elif o=='MUL':r[a]=r[a]*(pow(2*b+1,-1,65536) if inv else 2*b+1)&Q
    else:r[a]^=r[b]&0xfff0
ops=sorted({i[0] for i in d['program']});print(ops);C2=[]
for p in itertools.permutations(NM):
    M=dict(zip(ops,p))
    try:
        for s,I,e in d['probes']:
            r=s[:]
            for x,a,b in I:ex(M[x],r,a,b)
            if r!=e:break
        else:
            r=d['terminal'][:]
            for x,a,b in reversed(d['program']):ex(M[x],r,a,b,1)
            h=','.join(map(str,r));print(M,h,hashlib.sha256(h.encode()).hexdigest()==d['answer_sha256']);C2.append(h)
    except IndexError:pass
multi(6,C1,C2)
