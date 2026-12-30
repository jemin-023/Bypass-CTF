from lib import *
t=D(6)['truth'];S=[set() for _ in range(9)]
def r(s,l):
    if l==9:return
    h=len(s)//2
    if s[:h]!=s[h:]:S[l].add(s)
    r(s[:h],l+1);r(s[h:],l+1)
r(t,0);ans(6,[len(x) for x in S])
