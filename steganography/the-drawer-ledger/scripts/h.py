import sys,json,hashlib,hmac
from collections import defaultdict
from ortools.sat.python import cp_model
O=sys.argv[1];b=open(O+'/inner.bin','rb').read();l=int.from_bytes(b[4:6],'big');J=json.loads(b[6:6+l]);rest=b[6+l:];G=json.load(open(O+'/grid.json'))
m=cp_model.CpModel();x=[m.NewBoolVar('') for _ in range(256)];cost=[];K=defaultdict(list);rows=[]
for i in range(256):
    q=rest[9*i:9*i+9];g=int.from_bytes(q[:2],'big');gA,gB,gC=g>>8&15,g>>4&15,g&15;mA,mB,mC=(int.from_bytes(q[k:k+2],'big') for k in(2,4,6))
    r,c=divmod(i,16);A,B,C=(G[n][r][c] for n in range(3));rows.append([r,c,A,B,C,gA,gB,gC])
    cost.append(((mA*131+mB*137+mC*149+gA*73+gB*193+gC*211)^(r*257+c*19+A*37+B*41+C*43))%65521)
    for n,v in enumerate(rows[-1]):K[n,v].append(x[i])
for v in K.values():m.AddExactlyOne(v)
m.Minimize(sum(a*b for a,b in zip(cost,x)));s=cp_model.CpSolver();s.parameters.num_workers=10;s.parameters.max_time_in_seconds=60
st=s.Solve(m);print(s.StatusName(st),s.ObjectiveValue(),J['minimum_cost'],s.WallTime())
W=[rows[i] for i in range(256) if s.Value(x[i])]
key=hashlib.sha256(json.dumps([*G,W],separators=(',',':')).encode()).digest();E=J['sealed'];ct=bytes.fromhex(E['ciphertext'])
ks=b''.join(hmac.new(key,i.to_bytes(4,'big'),hashlib.sha256).digest() for i in range(len(ct)//32+1))
pt=bytes(a^b for a,b in zip(ct,ks));print(hashlib.sha256(pt).hexdigest(),{k:v for k,v in E.items() if k!='ciphertext'},len(pt));print(pt[:4000]);open(O+'/plain.bin','wb').write(pt)
