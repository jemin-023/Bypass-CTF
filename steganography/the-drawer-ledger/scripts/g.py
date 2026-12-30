import sys,json,hashlib,time
from collections import defaultdict
from pysat.solvers import Solver
O=sys.argv[1];name=sys.argv[2];b=open(O+'/inner.bin','rb').read();l=int.from_bytes(b[4:6],'big');J=json.loads(b[6:6+l]);rest=b[6+l:]
rec=[]
for i in range(256):
    q=rest[9*i:9*i+9];g=int.from_bytes(q[:2],'big');rec.append((g>>8&15,g>>4&15,g&15,*(int.from_bytes(q[k:k+2],'big') for k in(2,4,6)),q[8]))
B=lambda m:[v for v in range(16) if m>>v&1]
nv=0
def new():
    global nv;nv+=1;return nv
cl=[];X={};PR=defaultdict(list);GR=defaultdict(list)
for i,r in enumerate(rec):
    R,C=divmod(i,16);ts=[(x,y,z) for x in B(r[3]) for y in B(r[4]) for z in B(r[5]) if (3*x+5*y+7*z+x*y+y*z+z*x)%13==r[6]]
    for n in range(3):
        for v in {t[n] for t in ts}:
            X[i,n,v]=w=new()
            for k in(('r',n,R,v),('c',n,C,v),('g',n,r[n],v)):GR[k].append(w)
    sup=defaultdict(list);tv=[]
    for t in ts:
        w=new();tv.append(w)
        for n in range(3):cl.append([-w,X[i,n,t[n]]]);sup[n,t[n]].append(w)
        for m,n in((0,1),(0,2),(1,2)):sup[m,n,t[m],t[n]].append(w)
    cl.append(tv)
    for k,s in sup.items():
        if len(k)==2:cl.append([-X[i,k[0],k[1]]]+s)
        else:
            p=new();PR[k].append(p);cl.append([-p]+s)
            for w in s:cl.append([-w,p])
            cl.append([p,-X[i,k[0],k[2]],-X[i,k[1],k[3]]])
    for n in range(3):GR['cell',i,n]=[X[i,n,v] for v in {t[n] for t in ts}]
for D in(GR,PR):
    for v in D.values():
        cl.append(v)
        cl+=[[-v[a],-v[b]] for a in range(len(v)) for b in range(a)]
print(nv,len(cl),flush=True);t0=time.time()
s=Solver(name=name,bootstrap_with=cl);print(s.solve(),time.time()-t0,flush=True);M=set(x for x in s.get_model() if x>0)
G=[[[next(v for v in range(16) if X.get((r*16+c,n,v)) in M) for c in range(16)] for r in range(16)] for n in range(3)]
print(hashlib.sha256(json.dumps(G,separators=(',',':')).encode()).hexdigest()==J['grid_sha256']);json.dump(G,open(O+'/grid.json','w'))
