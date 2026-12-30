import sys;sys.path.insert(0,'/root')
from lib import *
from collections import Counter
import glob
b=load(23,0,'bench.json');m=load(23,0,'mirrors.json')
print({k:(v if not isinstance(v,list) or len(v)<4 else len(v)) for k,v in b.items()},{k:v for k,v in m.items() if k!='rows'},len(m['rows']))
iv=[v for k,v in b.items() if 'interval' in k or 'bounds' in k or 'range' in k] or [[max(r[3] for r in b['register_tests'])+1,1<<18]]
isp=lambda n:n>1 and all(n%i for i in range(2,int(n**.5)+1))
c=[(sum((x*y+z-r)%p==0 for x,y,z,r in b['register_tests']),p) for p in range(iv[0][0],iv[0][1]+1)];c=[t for t in sorted(c,reverse=True)[:50] if isp(t[1])];print(c[:3]);p=c[0][1]
T=b['tag_calibration'];best=(0,)
for i in range(len(T)):
    for j in range(i):
        (x1,y1),(x2,y2)=T[i],T[j]
        if (x1-x2)%p:
            g=(y1-y2)*pow(x1-x2,-1,p)%p;h=(y1-g*x1)%p;best=max(best,(sum((g*x+h-y)%p==0 for x,y in T),g,h))
print(best,len(T));_,g,h=best;gi=pow(g,-1,p)
d=[v for k,v in list(m.items())+list(b.items()) if 'degree' in k][0]
X=[((r['tag']-h)*gi%p,r['pair']) for r in m['rows']];n=len(X)
e=min((n-2*d-1)//2,99);print(d,n,e)
def fit(pts,k):
    for e_ in range((n-k)//2,-1,-1):
        q=bw(pts,k,e_,p)
        if q: return q
S=fit([(x,sum(q)%p) for x,q in X],d+1);Pd=fit([(x,q[0]*q[1]%p) for x,q in X],2*d+1)
ev=lambda c,x:sum(v*pow(x,i,p) for i,v in enumerate(c))%p
D=[-4*v%p for v in Pd]
for i in range(d+1):
    for j in range(d+1): D[i+j]=(D[i+j]+S[i]*S[j])%p
lead=next((r for r in range(p) if r*r%p==D[2*d]));s=[0]*(d+1);s[d]=lead;inv=pow(2*lead,-1,p)
for k in range(d-1,-1,-1): s[k]=(D[d+k]-sum(s[i]*s[d+k-i] for i in range(k+1,d) ))*inv%p
h2=pow(2,-1,p);f=[(a+c)*h2%p for a,c in zip(S,s)];g2=[(a-c)*h2%p for a,c in zip(S,s)]
bad=sorted(x for x,q in X if sorted((ev(f,x),ev(g2,x)))!=sorted(v%p for v in q));print(len(bad),bad)
J=lambda v:','.join(map(str,v));f,g2=sorted((f,g2));r=f'{p},{g},{h}|{J(f)}|{J(g2)}|{J(bad)}';print(r)
o=load(23,1,'card.json');L=[open(B+f'pages/23/rec1_lanes_{i}.bin','rb').read() for i in range(8)];cal=[(bytes.fromhex(a),bytes.fromhex(b)) for a,b in o['calibration']]
W=[None]*8
for i in range(8):
    j,(k,ct)=max(((j,Counter(a[j]^b[i] for a,b in cal).most_common(1)[0]) for j in range(8)),key=lambda t:t[1][1]);print(i,j,k,ct,len(cal));W[j]=bytes(v^k for v in L[i])
out=bytes(W[j][t] for t in range(len(L[0])) for j in range(8))[:o['size']];print(hashlib.sha256(out).hexdigest()==o['archive_sha256'])
trysave(23,[r,out[256:304].decode()])
