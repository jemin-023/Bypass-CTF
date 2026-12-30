from lib import *
d=D(8);T=d['true_minterms'];ok=set(T)|set(d['dont_care']);C=[]
for c in itertools.product('-01',repeat=5):
    m={v for v in range(32) if all(a in('-',b) for a,b in zip(c,format(v,'05b')))}
    if m<=ok and m&set(T):C.append((''.join(c),sum(1<<T.index(v) for v in m if v in T),5-c.count('-')))
full=(1<<len(T))-1
for k in range(1,12):
    best=None
    def go(cov,ch,l):
        global best
        if cov==full:
            r=(l,sorted(ch))
            if len(ch)==k and (best is None or r<best):best=r
            return
        if len(ch)==k:return
        b=next(i for i in range(len(T)) if not cov>>i&1)
        for s,m,q in C:
            if m>>b&1:go(cov|m,ch+[s],l+q)
    go(0,[],0)
    if best:break
ans(8,[k,best[0],best[1]])
