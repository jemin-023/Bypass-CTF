from lib2 import *
d=obs(11,0)[0];P=257;pr=list(itertools.combinations(range(7),2))
R=[[1]+x+[x[i]*x[j]%P for i,j in pr]+[y] for x,y in d['probes']];n=29;rnd=random.Random(1);t=0;IV=[0]+[pow(i,-1,P) for i in range(1,P)]
def solve(M):
    M=[r[:] for r in M]
    for i in range(n):
        p=next((r for r in range(i,n) if M[r][i]),None)
        if p is None:return
        M[i],M[p]=M[p],M[i];k=IV[M[i][i]];a=M[i]=[v*k%P for v in M[i]]
        for r in range(n):
            if r!=i and M[r][i]:
                f=M[r][i];M[r]=[(x-f*y)%P for x,y in zip(M[r],a)]
    return [r[-1] for r in M]
while 1:
    t+=1;s=solve(rnd.sample(R,n))
    if s and sum(sum(a*b for a,b in zip(s,r))%P!=r[-1] for r in R)<=18:break
c1=','.join(map(str,s));print(t,s,hashlib.sha256(c1.encode()).hexdigest()==d['answer_sha256'])
d=obs(11,1)[0];T=d['terminals'];N=len(T);C2=[]
for pos in(0,1):
    B={}
    for i,x in enumerate(T):B[i,i+1]={s:(d['leaf_costs'][s][x],f'{s}({i if pos else x})') for s in d['symbols']}
    for L in range(2,N+1):
        for i in range(N-L+1):
            c={}
            for k in range(i+1,i+L):
                for p,l,r,w in d['rules']:
                    if l in B[i,k] and r in B[k,i+L]:
                        a,b=B[i,k][l],B[k,i+L][r];v=(a[0]+b[0]+w,f'{p}({a[1]},{b[1]})')
                        if p not in c or v<c[p]:c[p]=v
            B[i,i+L]=c
    C2.append('%d|%s'%B[0,N][d['root']])
multi(11,[c1],C2)
