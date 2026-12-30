from lib import *
O=sys.argv[1]
d=load(O,8,1)[0]['json'];w=d['width'];MK=(1<<w)-1
rr=lambda x,r:((x>>r)|(x<<(w-r)))&MK if r else x
def F(x,rule):
    l=rr(x,w-1);r=rr(x,1);o=0   # cell i: left=bit i-1, right=bit i+1
    for k in range(8):
        if rule>>k&1: o|=(l if k&4 else ~l)&(x if k&2 else ~x)&(r if k&1 else ~r)
    return o&MK
sol=[]
for rule in range(256):
    rots=set(range(w))
    for c in d['calibration']:
        A,B=c['initial']
        for _ in range(c['steps']):A,B=B,A^F(B,rule)
        rots={r for r in rots if [rr(A,r),rr(B,r)]==c['exported']}
        if not rots:break
    for r in rots:sol.append((rule,r))
print(sol);C1=[]
for rule,r in sol:
    A,B=[rr(x,(w-r)%w) for x in d['exported_terminal']]
    for _ in range(d['main_steps']):A,B=B^F(A,rule),A
    C1+=[f'{rule},{q},{A},{B}' for q in(r,(w-r)%w)]
print(C1)
D=load(O,8,3);K=D[0]['json'];C=D[1]['json'];p=K['modulus']
best=max(itertools.permutations(range(6)),key=lambda q:sum([l['canonical'][i] for i in q]==l['exported'] for l in K['channel_labels']))
print(best,sum([l['canonical'][i] for i in best]==l['exported'] for l in K['channel_labels']))
def canon(e):
    v=[0]*6
    for s,i in enumerate(best):v[i]=e[s]
    return v
X=[s['stimulus']+[1] for s in K['samples']];Y=[canon(s['exported']) for s in K['samples']]
while 1:
    ix=random.sample(range(len(X)),7);s=solvep([X[i] for i in ix],[Y[i] for i in ix],p)
    if not s:continue
    bad=[i for i in range(len(X)) if [sum(X[i][k]*s[k][c] for k in range(7))%p for c in range(6)]!=Y[i]]
    if len(bad)<=K['sample_faults']:break
ids=sorted(K['samples'][i]['id'] for i in bad);print(ids)
prev=C['initial_feedback'];out=[]
for b in C['blocks']:
    y=canon(b)
    x=[v[0] for v in solvep([[s[k][c] for k in range(6)] for c in range(6)],[[(y[c]-s[6][c])%p] for c in range(6)],p)]
    out+=[(a-q)%p for a,q in zip(x,prev)];prev=y
m=''.join(C['alphabet'][i] for i in out);print(m,zlib.crc32(m.encode())==C['crc32'])
tryopen(O,8,C1,[m+'|'+','.join(ids)])
