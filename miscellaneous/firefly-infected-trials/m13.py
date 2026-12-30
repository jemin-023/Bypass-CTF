from lib2 import *
d=obs(13,0)[0];L=d['left_preferences'];R=d['right_preferences'];C=d['costs'];n=9
lr=[[p.index(j) for j in range(n)] for p in L];rr=[[p.index(j) for j in range(n)] for p in R];best=None
def go(v,c):
    global best
    i=len(v)
    if i==n:
        if best is None or (c,v)<best:best=(c,v)
        return
    for j in range(n):
        if j in v:continue
        if any((lr[i][q]<lr[i][j] and rr[q][i]<rr[q][a]) or (lr[a][j]<lr[a][q] and rr[j][a]<rr[j][i]) for a,q in enumerate(v)):continue
        go(v+[j],c+C[i][j])
go([],0);print(best)
d=obs(13,1)[0];P=1000003;n=36;W=6
T=[[int(i//W==r) for i in range(n)]+[t] for r,t in enumerate(d['row_totals'])]+[[int(i%W==c) for i in range(n)]+[t] for c,t in enumerate(d['column_totals'])][:-1]
Q=[m['mask']+[m['reading']] for m in d['measurements']];rnd=random.Random(1)
def solve(M):
    M=[[v%P for v in r] for r in M]
    for i in range(n):
        p=next((r for r in range(i,n) if M[r][i]),None)
        if p is None:return
        M[i],M[p]=M[p],M[i];k=pow(M[i][i],-1,P);a=M[i]=[v*k%P for v in M[i]]
        for r in range(n):
            if r!=i and M[r][i]:f=M[r][i];M[r]=[(x-f*y)%P for x,y in zip(M[r],a)]
    return [r[-1] for r in M]
while 1:
    s=solve(T+rnd.sample(Q,25))
    if s and max(s)<=3:
        bad=[m['id'] for m,q in zip(d['measurements'],Q) if sum(a*b for a,b in zip(s,q))!=q[-1]]
        if len(bad)<=7:break
multi(13,[f'{best[0]}|'+','.join(map(str,best[1]))],[''.join(map(str,s))+'|'+','.join(sorted(bad))])
