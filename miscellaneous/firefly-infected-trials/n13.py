from lib import *
d=D(13);M=d['modulus'];K=d['kernel'];n=M.bit_length()-1
def mul(a,b):
    r=0
    while b:
        if b&1:r^=a
        b>>=1;a<<=1
        if a>>n&1:a^=M
    return r
def dm(a,b):
    q=0
    while a.bit_length()>=b.bit_length():
        s=a.bit_length()-b.bit_length();q^=1<<s;a^=b<<s
    return q,a
def cl(a,b):
    r=0
    while b:
        if b&1:r^=a
        a<<=1;b>>=1
    return r
r0,r1,s0,s1=M,K,0,1
while r1:
    q,r=dm(r0,r1);r0,r1=r1,r;s0,s1=s1,s0^cl(q,s1)
inv=dm(s0,M)[1];print(mul(inv,K))
ans(13,[mul(inv,o) for o in d['outputs']])
