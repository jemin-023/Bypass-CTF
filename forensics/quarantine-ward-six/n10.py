import json,random,hashlib
from fractions import Fraction as F
D=json.load(open('note10.txt'))['evidence'][0]['json']; O=[(x,y,F(u),F(v)) for x,y,u,v in D['control']]; K=101
def solve(M):
    M=[r[:] for r in M]; n=len(M)
    for i in range(n):
        p=next((r for r in range(i,n) if M[r][i]!=0),None)
        if p is None: return None
        M[i],M[p]=M[p],M[i]; q=M[i][i]; M[i]=[a/q for a in M[i]]
        for r in range(n):
            if r!=i and M[r][i]!=0: f=M[r][i]; M[r]=[a-f*b for a,b in zip(M[r],M[i])]
    return [r[-1] for r in M]
random.seed(1)
for t in range(3000):
    R=[]
    for x,y,u,v in random.sample(O,4):
        R.append([F(k) for k in(x,y,1,0,0,0)]+[-u*x,-u*y,u*K]); R.append([F(k) for k in(0,0,0,x,y,1)]+[-v*x,-v*y,v*K])
    h=solve(R)
    if not h: continue
    a,b,c,d,e,f,g,k=h; m=lambda x,y:None if g*x+k*y+K==0 else ((a*x+b*y+c)/(g*x+k*y+K),(d*x+e*y+f)/(g*x+k*y+K))
    n=sum(m(x,y)==(u,v) for x,y,u,v in O)
    if n>=20:
        print('try',t,'inliers',n,[str(z) for z in h]); P=tuple(map(F,D['photograph']))
        s=[(x,y) for x in range(1,12) for y in range(1,12) if m(x,y)==P]; A=f"{s[0][0]},{s[0][1]}"
        print(s,hashlib.sha256(A.encode()).hexdigest()==D['answer_sha256']); open('a10.txt','w').write(A); break
