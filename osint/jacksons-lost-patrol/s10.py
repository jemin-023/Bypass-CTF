exec(open('lib.py').read())
import random
from fractions import Fraction as Fr
J=load(10);O=J[0][0]['json'];S=J[1][0]['json'];random.seed(1)
pts=[(x,y,Fr(u),Fr(v)) for x,y,u,v in O['control']]
def solve(M,n):
    r=0
    for c in range(n):
        p=next((i for i in range(r,len(M)) if M[i][c]),None)
        if p is None:return None
        M[r],M[p]=M[p],M[r];M[r]=[v/M[r][c] for v in M[r]]
        for i in range(len(M)):
            if i!=r and M[i][c]:M[i]=[a-M[i][c]*b for a,b in zip(M[i],M[r])]
        r+=1
    return [M[i][n] for i in range(n)]
def apply(h,x,y):
    a,b,c,d,e,f,g,k=h;w=g*x+k*y+101
    return ((a*x+b*y+c)/w,(d*x+e*y+f)/w) if w else None
while True:
    M=[]
    for x,y,u,v in random.sample(pts,4):
        M.append([Fr(q) for q in (x,y,1,0,0,0)]+[-u*x,-u*y,101*u]);M.append([Fr(q) for q in (0,0,0,x,y,1)]+[-v*x,-v*y,101*v])
    h=solve(M,8)
    if h and sum(apply(h,x,y)==(u,v) for x,y,u,v in pts)>=len(pts)-5:break
t=(Fr(O['photograph'][0]),Fr(O['photograph'][1]))
sol=[f'{x},{y}' for x in range(1,12) for y in range(1,12) if apply(h,x,y)==t]
print(sol);assert len(sol)==1 and hashlib.sha256(sol[0].encode()).hexdigest()==O['answer_sha256']
names=S['names'];C=[(names.index(c['a']),names.index(c['b']),c['kind'],c['value']) for c in S['constraints']]
print(collections.Counter(c[2:] for c in C if c[2]=='before'))
res=[]
for p in itertools.permutations(range(10)):
    for a,b,k,v in C:
        d=abs(p[a]-p[b])
        if k=='distance':ok=d==v
        elif k=='gap':ok=d>=v
        elif k=='parity':ok=d%2==v
        else:ok=p[a]<p[b]
        if not ok:break
    else:res.append(','.join(names[i] for i in sorted(range(10),key=lambda i:p[i])))
print(res);assert len(res)==1
finish(10,[sol[0],res[0]])
