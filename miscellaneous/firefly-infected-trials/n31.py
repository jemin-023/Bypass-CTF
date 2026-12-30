from lib import *
d=D(31);T=d['transition'];v=[1]+[0]*(len(T)-1);R=[]
for _ in range(45):
    w=[0]*len(T)
    for s,c in enumerate(v):
        for t in T[s]:w[t]=(w[t]+c)%1000000007
    v=w;R.append(sum(v[a] for a in d['accepting'])%1000000007)
ans(31,R)
