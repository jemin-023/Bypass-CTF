def clmul(a,b):
    r=0
    while b:
        if b&1: r^=a
        a<<=1; b>>=1
    return r
def gmod(a,m):
    dm=m.bit_length()-1
    while a.bit_length()-1>=dm: a^=m<<(a.bit_length()-1-dm)
    return a
class GF:
    def __init__(s,m): s.m=m; s.n=m.bit_length()-1
    def mul(s,a,b): return gmod(clmul(a,b),s.m)
    def pow(s,a,e):
        r=1
        while e:
            if e&1: r=s.mul(r,a)
            a=s.mul(a,a); e>>=1
        return r
    def inv(s,a): return s.pow(a,(1<<s.n)-2)
