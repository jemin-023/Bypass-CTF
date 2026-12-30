import numpy as np
from fractions import Fraction
from itertools import combinations
from fit import inst_freq, fit
def mode_for(meta,bank):
    for m in meta['sweep_registry']['modes']:
        if m['bank_range'][0]<=bank<=m['bank_range'][1]: return m
def bank_coeffs(S,mode,lattice):
    deg=mode['degree']
    data=[inst_freq(S[s]) for s in range(8)]
    cands=[]
    for clock in range(-3,4):
        for rho in mode['rho_quarters']:
            fits=[fit(n,f,w,clock,rho,deg) for n,f,w in data]
            tot=sum(r for _,r in fits)
            coefs=[]; maxdev=0
            for c,_ in fits:
                q=[int(round(ck/lattice[k]))*lattice[k] for k,ck in enumerate(c)]
                maxdev=max(maxdev,max(abs(ck-qk)/lattice[k] for k,(ck,qk) in enumerate(zip(c,q))))
                coefs.append(q)
            cands.append((maxdev,tot/8,clock,rho,coefs))
    cands.sort(key=lambda t:t[0])
    maxdev,res,clock,rho,coefs=cands[0]
    # require a clear winner: best lattice fit well inside, runner-up far off
    assert maxdev<0.1 and cands[1][0]>0.2, (maxdev,cands[1][0])
    return clock,rho,coefs,maxdev,res
def polymul(a,b):
    out=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b): out[i+j]+=x*y
    return out
def pint(p,a,b):
    return sum(Fraction(c,k+1)*(Fraction(b)**(k+1)-Fraction(a)**(k+1)) for k,c in enumerate(p))
def match_pair(ca,cb,mode,reg,lattice):
    deg=mode['degree']
    d=[x-y for x,y in zip(ca,cb)]
    e=[]
    for k,dk in enumerate(d):
        if dk%(16**k): return None
        e.append(dk//16**k)
    while e and e[-1]==0: e.pop()
    spec=reg['Q'] if mode['mode']=='Q' else reg['C_and_R']
    ranges=spec['roots']
    if len(e)-1!=len(ranges): return None
    g=abs(e[-1]); sign=1 if e[-1]>0 else -1
    if not (spec['g'][0]<=g<=spec['g'][1]): return None
    roots=[]
    for lo,hi in ranges:
        rs=[r for r in range(lo,hi+1) if sum(c*r**k for k,c in enumerate(e))==0]
        if len(rs)!=1: return None
        roots.append(rs[0])
    p=[sign*g]
    for r in roots: p=polymul(p,[-r,1])
    if p!=e: return None
    D=[g]
    for r in roots: D=polymul(D,[-r,1])
    area=12*sum(abs(pint(D,roots[i],roots[i+1])) for i in range(len(roots)-1))
    assert area.denominator==1
    tag=g-3 if mode['mode']=='Q' else roots[1]-5
    return roots,g,int(area),tag
def bank_edges(bank,mode,rho,coefs,reg,lattice):
    edges=[]
    for i,j in combinations(range(8),2):
        m=match_pair(coefs[i],coefs[j],mode,reg,lattice)
        if m is None: continue
        roots,g,area,tag=m
        a,b=sorted([coefs[i],coefs[j]])
        edges.append([bank,mode['mode'],rho,a,b,roots[0]-1,roots[-1]-12,tag,g,area])
    return edges
