import sys,json,hashlib,hmac,itertools
from collections import defaultdict
from ortools.sat.python import cp_model
O=sys.argv[1];b=open(O+'/inner.bin','rb').read();l=int.from_bytes(b[4:6],'big');J=json.loads(b[6:6+l]);rest=b[6+l:]
print({k:(v if len(str(v))<300 else len(str(v))) for k,v in J.items() if k not in('layout','transversal')},J['sealed'].keys(),len(rest),rest[2304:2340])
rec=[]
for i in range(256):
    q=rest[9*i:9*i+9];g=int.from_bytes(q[:2],'big');rec.append((g>>8&15,g>>4&15,g&15,*(int.from_bytes(q[k:k+2],'big') for k in(2,4,6)),q[8]))
B=lambda m:[v for v in range(16) if m>>v&1]
T=[[(x,y,z) for x in B(r[3]) for y in B(r[4]) for z in B(r[5]) if (3*x+5*y+7*z+x*y+y*z+z*x)%13==r[6]] for r in rec]
print('triples',sum(map(len,T)),min(map(len,T)),max(map(len,T)))
def cover(T):
    D=defaultdict(list)
    for i,ts in enumerate(T):
        r,c=divmod(i,16);g=rec[i]
        for t in ts:
            k=(i,t);D['cell',i].append(k)
            for n in range(3):D['r',n,r,t[n]].append(k);D['c',n,c,t[n]].append(k);D['g',n,g[n],t[n]].append(k)
            for m,n in((0,1),(0,2),(1,2)):D['p',m,n,t[m],t[n]].append(k)
    return D
m=cp_model.CpModel();V={(i,t):m.NewBoolVar('') for i,ts in enumerate(T) for t in ts}
D=cover(T);print(len(D),256+9*256+3*256)
for v in D.values():m.AddExactlyOne(V[k] for k in v)
s=cp_model.CpSolver();s.parameters.num_workers=10;s.parameters.max_time_in_seconds=500
st=s.Solve(m);print('grid',s.StatusName(st),s.WallTime())
if st not in(2,4):sys.exit()
sol=[next(t for t in T[i] if s.Value(V[i,t])) for i in range(256)]
G=[[[sol[r*16+c][n] for c in range(16)] for r in range(16)] for n in range(3)]
cj=lambda o:json.dumps(o,separators=(',',':')).encode()
print('grid sha',hashlib.sha256(cj(G)).hexdigest(),J['grid_sha256'])
m=cp_model.CpModel();x=[m.NewBoolVar('') for _ in range(256)];cost=[];K=defaultdict(list)
for i in range(256):
    r,c=divmod(i,16);gA,gB,gC,mA,mB,mC,_=rec[i];A,Bb,C=sol[i]
    cost.append(((mA*131+mB*137+mC*149+gA*73+gB*193+gC*211)^(r*257+c*19+A*37+Bb*41+C*43))%65521)
    for n,v in enumerate((r,c,gA,gB,gC,A,Bb,C)):K[n,v].append(x[i])
for v in K.values():m.AddExactlyOne(v)
m.Minimize(sum(a*b for a,b in zip(cost,x)));s=cp_model.CpSolver();s.parameters.num_workers=10;s.parameters.max_time_in_seconds=400
st=s.Solve(m);print('transversal',s.StatusName(st),s.ObjectiveValue(),J['minimum_cost'])
W=[[*divmod(i,16),*sol[i],*rec[i][:3]] for i in range(256) if s.Value(x[i])]
mat=cj([G[0],G[1],G[2],W]);key=hashlib.sha256(mat).digest();ct=bytes.fromhex(J['sealed']['ciphertext'])
ks=b''.join(hmac.new(key,i.to_bytes(4,'big'),hashlib.sha256).digest() for i in range(len(ct)//32+1))
pt=bytes(a^b for a,b in zip(ct,ks));print(hashlib.sha256(pt).hexdigest(),[v for k,v in J['sealed'].items() if k!='ciphertext']);print(pt[:3000]);open(O+'/plain.bin','wb').write(pt)
