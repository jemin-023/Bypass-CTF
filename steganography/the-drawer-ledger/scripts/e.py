import sys,json,hashlib
from collections import defaultdict,Counter
O=sys.argv[1];b=open(O+'/inner.bin','rb').read();l=int.from_bytes(b[4:6],'big');J=json.loads(b[6:6+l]);rest=b[6+l:]
rec=[]
for i in range(256):
    q=rest[9*i:9*i+9];g=int.from_bytes(q[:2],'big');rec.append((g>>8&15,g>>4&15,g&15,*(int.from_bytes(q[k:k+2],'big') for k in(2,4,6)),q[8]))
B=lambda m:[v for v in range(16) if m>>v&1]
T=[{(x,y,z) for x in B(r[3]) for y in B(r[4]) for z in B(r[5]) if (3*x+5*y+7*z+x*y+y*z+z*x)%13==r[6]} for r in rec]
def keys(i,t):
    r,c=divmod(i,16);g=rec[i];o=[]
    for n in range(3):o+=[('r',n,r,t[n]),('c',n,c,t[n]),('g',n,g[n],t[n])]
    return o+[('p',m,n,t[m],t[n]) for m,n in((0,1),(0,2),(1,2))]
print('start',sum(map(len,T)),Counter(map(len,T)))
while 1:
    n0=sum(map(len,T));D=defaultdict(set)
    for i in range(256):
        for t in T[i]:
            for k in keys(i,t):D[k].add(i)
    # hidden: key only possible in one cell
    for k,s in D.items():
        if len(s)==1:
            i=next(iter(s));T[i]={t for t in T[i] if k in keys(i,t)}
    # each cell: keys common to all its triples are taken -> remove elsewhere
    for i in range(256):
        if not T[i]:print('contradiction',i);sys.exit()
        cm=set.intersection(*(set(keys(i,t)) for t in T[i]))
        for k in cm:
            for j in D[k]:
                if j!=i:T[j]={t for t in T[j] if k not in keys(j,t)}
    n=sum(map(len,T))
    if n==n0:break
print('end',n,'solved',sum(len(t)==1 for t in T))
if n==256:
    s=[next(iter(t)) for t in T];G=[[[s[r*16+c][k] for c in range(16)] for r in range(16)] for k in range(3)]
    print(hashlib.sha256(json.dumps(G,separators=(',',':')).encode()).hexdigest()==J['grid_sha256'])
