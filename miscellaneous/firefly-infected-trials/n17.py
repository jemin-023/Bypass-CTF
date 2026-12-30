from lib import *
from fractions import Fraction as F
O=D(17)['calibration'];A=[x+[1] for x,_ in O];n=10
R=[];tot=0
# normal equations, exact
def solve(M,b):
    M=[[F(v) for v in r]+[F(c)] for r,c in zip(M,b)]
    for i in range(n):
        p=next(r for r in range(i,n) if M[r][i]);M[i],M[p]=M[p],M[i]
        M[i]=[v/M[i][i] for v in M[i]]
        for r in range(n):
            if r!=i and M[r][i]:M[r]=[x-M[r][i]*y for x,y in zip(M[r],M[i])]
    return [r[-1] for r in M]
N=[[sum(r[i]*r[j] for r in A) for j in range(n)] for i in range(n)]
for k in range(len(O[0][1])):
    y=[o[1][k] for o in O]
    w=[round(v) for v in solve(N,[sum(r[i]*t for r,t in zip(A,y)) for i in range(n)])]
    e=[t-sum(a*b for a,b in zip(r,w)) for r,t in zip(A,y)];print(w,[v for v in e if v]);tot+=sum(map(bool,e));R.append(w)
print(tot);ans(17,R)
