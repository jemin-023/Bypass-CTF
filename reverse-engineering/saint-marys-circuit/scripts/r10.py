from lib import *
O=sys.argv[1]
d=load(O,10,1)[0]['json'];tx=[int(c) for c in d['transmitted_bits']];N=len(tx);L=d['lanes']
pos=[i for l in range(L) for i in range(l,N,L)]  # tx index -> raw pos
miss=sorted(k for k,v in d['partial_lengths'].items() if v is None)
def book(q):
    ln=dict(d['partial_lengths']);ln.update(zip(miss,q));c=0;pl=None;B={}
    for l,ch in sorted((l,ch) for ch,l in ln.items()):
        if pl is not None:c=(c<<(l-pl))
        pl=l;B[l,c]=ch;c+=1
    print(q,sum(2.0**-l for l in ln.values()));return B
W=[[(s,l) for l in d['burst_lengths'] for s in range(a,b-l+1)] for a,b in d['burst_windows']]
C1=[]
for q in set(itertools.permutations(d['erased_length_multiset'])):
    B=book(q)
    for u in W[0]:
        for v in W[1]:
            t=tx[:]
            for s,l in(u,v):
                for i in range(s,s+l):t[i]^=1
            raw=[0]*N
            for i,p in enumerate(pos):raw[p]=t[i]
            c=l=0;o=[]
            for b in raw:
                c=c*2+b;l+=1
                if (l,c) in B:o.append(B[l,c]);c=l=0
                elif l>9:break
            if l==0 and len(o)==d['plaintext_length'] and zlib.crc32(''.join(o).encode())==d['crc32']:
                C1.append(''.join(o)+'|'+','.join(f'{s}:{l}' for s,l in(u,v))+'|'+','.join(f'{k}:{x}' for k,x in zip(miss,q)))
print(C1)
d=load(O,10,3)[0]['json'];p=d['p'];best=(0,)
for x,y in itertools.combinations(d['probes'],2):
    D=(x[0]*y[1]-x[1]*y[0])%p
    if not D:continue
    D=pow(D,-1,p);a=(x[2]*y[1]-x[1]*y[2])*D%p;b=(x[0]*y[2]-x[2]*y[0])*D%p
    best=max(best,(sum((a*s+b*i-z)%p==0 for s,i,z in d['probes']),a,b))
print(best);_,a,b=best;s=d['terminal'];ia=pow(a,-1,p)
for i in reversed(d['inputs']):s=(s-b*i)*ia%p
chk(str(s),d);tryopen(O,10,C1,[str(s)])
