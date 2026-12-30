from lib import *
from fractions import Fraction
d=D(7);p=d['input_true_numerators'];n=len(p);tot=0
f={'AND':lambda a,b:a&b,'OR':lambda a,b:a|b,'XOR':lambda a,b:a^b,'NAND':lambda a,b:1-(a&b),'NOR':lambda a,b:1-(a|b),'XNOR':lambda a,b:1-(a^b)}
for x in itertools.product((0,1),repeat=n):
    w=list(x);q=1
    for b,k in zip(x,p):q*=k if b else 10-k
    for (a,b),o in zip(d['edges'],d['operations']):w.append(f[o](w[a],w[b]))
    tot+=q*w[-1]
F=Fraction(tot,10**n);ans(7,[F.numerator,F.denominator])
