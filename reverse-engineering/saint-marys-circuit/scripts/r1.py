import sys,json,itertools,zlib
import numpy as np
O=sys.argv[1]
J=json.load(open(O+'/r1_1_DATA'))[0]['json']
rol=lambda a,b:((a<<(b%8))|(a>>(8-b%8)))&255
F={'ADD':lambda a,b:(a+b)&255,'SUB':lambda a,b:(a-b)&255,'MUL':lambda a,b:a*b&255,'XOR':lambda a,b:a^b,'ROL':rol,'MIX':lambda a,b:(3*a+5*b)&255}
def ev(e,m):
    s=[]
    for t in e:
        if isinstance(t,int): s.append(t)
        else: b=s.pop();a=s.pop();s.append(F[m[t]](a,b))
    return s[0]
r=[]
for p in itertools.permutations(F):
    m=dict(zip(J['operators'],p)); r.append((sum(ev(c['expression'],m)==c['result'] for c in J['calibration']),p))
r.sort(reverse=True);print(r[:2],len(J['calibration']))
m=dict(zip(J['operators'],r[0][1]))
b=bytes(ev(e,m) for e in J['program']);print(b,zlib.crc32(b)==J['crc32'])
a1=b.decode()+'|'+','.join(f'{k}:{m[k]}' for k in sorted(m))
d=json.load(open(O+'/r1_3_DATA'));K=d[0]['json'];R=d[1]['json']
X=np.array([t[0]+[1] for t in K['trials']]);y=np.array([t[1] for t in K['trials']])
# LAD-style robust: random subsets, c0=1
rng=np.random.default_rng(1);best=(0,)
Y=y-X[:,0];Z=X[:,1:]
for _ in range(200000):
    i=rng.choice(len(Y),9,replace=False)
    try:w=np.linalg.solve(Z[i],Y[i])
    except Exception: continue
    w=np.rint(w)
    c=int((Z@w==Y).sum())
    if c>best[0]: best=(c,w.astype(int));print(best)
    if c>=len(Y)-9:break
w=[1]+list(map(int,best[1]));k=w[:9];bias=w[9]
s=R['samples'];n=len(s)
for rot in range(n):
    h=list(R['history_oldest_first'])
    for v in s[rot:]+s[:rot]:
        x=v-bias-sum(k[j]*h[-j] for j in range(1,9))
        if not 0<=x<256:break
        h.append(x)
    else:
        msg=bytes(h[8:]);print(rot,msg,zlib.crc32(msg)==R['message_crc32'])
        if zlib.crc32(msg)==R['message_crc32']: a2=msg.decode()+'|'+','.join(map(str,w))
open(O+'/a1','w').write(a1+'\n'+a2);print(a1);print(a2)
