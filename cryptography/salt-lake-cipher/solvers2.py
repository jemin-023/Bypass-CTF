import random
import hashlib, json, zlib
from itertools import combinations, permutations, product
from lib import *
from solvers import robust_lin
def sha(s): return hashlib.sha256(s.encode()).hexdigest()
def obs(c,name=None):
    if name is None: return c['observations'][0]['json']
    return next(o['json'] for o in c['observations'] if o['name']==name)
def affine_fit(pairs,p,nerr):
    """pairs (x,y); y = M x + c with at most nerr bad rows per output coordinate"""
    n=len(pairs[0][0]); m=len(pairs[0][1]); M=[];c=[]
    rows=[list(x)+[1] for x,_ in pairs]
    for i in range(m):
        sols=robust_lin(rows,[y[i] for _,y in pairs],nerr,p)
        assert len(sols)==1,len(sols)
        M.append(sols[0][:n]); c.append(sols[0][n])
    return M,c
def c_composite_register(c):
    o=obs(c); p=o['p']
    out=[]
    for order in (0,1):
        prs=[(a,b) if order==0 else (b,a) for a,b in o['probes']]
        try: M,cc=affine_fit(prs,p,5)
        except AssertionError: continue
        Mi=minv(M,p); msg=[]
        for t in o['target']:
            v=[(a-b)%p for a,b in zip(t,cc)]
            msg+= [sum(Mi[i][k]*v[k] for k in range(len(v)))%p for i in range(len(v))]
        while msg and msg[-1]==0: msg.pop()
        if all(32<=v<127 for v in msg): out.append(bytes(msg).decode())
    return out
def ham_encode(nib):
    d=[(nib>>3)&1,(nib>>2)&1,(nib>>1)&1,nib&1]
    p1=d[0]^d[1]^d[3]; p2=d[0]^d[2]^d[3]; p4=d[1]^d[2]^d[3]
    return [p1,p2,d[0],p4,d[1],d[2],d[3]]
def ham_decode(c):
    c=list(c); s=0
    for i in range(7):
        if c[i]: s^=(i+1)
    if s: c[s-1]^=1
    return (c[2]<<3)|(c[4]<<2)|(c[5]<<1)|c[6]
def c_sheared_codebook(c):
    cap=obs(c,'capture.json'); cal=obs(c,'codebook-calibration.json')
    tr=cal['training']; perm=[];pol=[]
    for j in range(7):
        best=max(((sum((ham_encode(n)[i]^b)==w[j] for n,w in tr),i,b) for i in range(7) for b in (0,1)))
        perm.append(best[1]); pol.append(best[2])
    assert sorted(perm)==list(range(7))
    W=cap['word_count']; bits=cap['bits']
    tag2act={t['tag']:t['actual_plane'] for t in cal['plane_tags']}
    planes={}
    for k,tag in enumerate(cap['planes']): planes[tag2act[tag]]=bits[k*W:(k+1)*W]
    nibs=[]
    for w in range(W):
        e=[int(planes[j][w]) for j in range(7)]
        canon=[0]*7
        for j in range(7): canon[perm[j]]=e[j]^pol[j]
        nibs.append(ham_decode(canon))
    by=bytes((nibs[i]<<4)|nibs[i+1] for i in range(0,W,2))
    msg,crc=by[:-4],int.from_bytes(by[-4:],'big')
    assert zlib.crc32(msg)==crc
    return [msg.decode()+'|'+','.join(map(str,perm))+'|'+''.join(map(str,pol))]
from collections import Counter
def affine1_robust(tv,p):
    cnt=Counter()
    for (x1,y1),(x2,y2) in combinations(tv,2):
        if (x1-x2)%p==0: continue
        g=(y1-y2)*pow(x1-x2,-1,p)%p; b=(y1-g*x1)%p; cnt[(g,b)]+=1
    return cnt.most_common(1)[0][0]
def c_residue_chronicle(c):
    cap=obs(c,'captures.json'); cal=obs(c,'channel-calibration.json')
    chans={ch['channel']:ch for ch in cal['channels']}
    res=[]
    for r in cap['records']:
        ch=chans[r['channel']]; p=ch['modulus']; g,b=affine1_robust(ch['test_vectors'],p)
        res.append((r['channel'],p,(r['captured']-b)*pow(g,-1,p)%p))
    out=[]
    for bad in combinations(range(len(res)),cap['faults']):
        keep=[x for i,x in enumerate(res) if i not in bad]
        N,_=crt([x[2] for x in keep],[x[1] for x in keep])
        if N<2**cap['bit_limit'] and hashlib.sha256(N.to_bytes(19,'big')).hexdigest()==cap['sha256']:
            out.append(f"{N}|"+','.join(sorted(res[i][0] for i in bad)))
    return out
def c_two_half_rounds(c):
    o=obs(c); out=[]
    for hi_is_L in (True,False):
        sp=(lambda v:(v>>4,v&15)) if hi_is_L else (lambda v:(v&15,v>>4))
        jn=(lambda L,R:(L<<4)|R) if hi_is_L else (lambda L,R:(R<<4)|L)
        F={};G={};ok=True
        for a,b in o['probes']:
            L,R=sp(a); L2,R2=sp(b)
            for T,k,v in ((F,R,L^L2),(G,L2,R^R2)):
                if T.setdefault(k,v)!=v: ok=False
        if not ok: continue
        try:
            msg=[]
            for t in o['target']:
                L2,R2=sp(t); R=R2^G[L2]; L=L2^F[R]; msg.append(jn(L,R))
        except KeyError: continue
        out.append(bytes(msg).decode('latin1'))
    return out
def c_unwritten_parities(c):
    o=obs(c); n=o['width']**2; known={int(k):v for k,v in o['known'].items()}
    unk=[i for i in range(n) if i not in known]; idx={u:k for k,u in enumerate(unk)}
    A=[];b=[]
    for pr in o['parities']:
        r=[0]*len(unk); v=pr['parity']
        for cell in pr['cells']:
            if cell in known: v^=known[cell]
            else: r[idx[cell]]^=1
        A.append(r); b.append(v)
    R,piv=rref([r+[v] for r,v in zip(A,b)],2); assert len(piv)==len(unk) and len(unk) not in piv
    x=[0]*len(unk)
    for i,cc in enumerate(piv): x[cc]=R[i][-1]
    full=[known[i] if i in known else x[idx[i]] for i in range(n)]
    s=''.join(map(str,full)); assert zlib.crc32(s.encode())==o['checksum']
    return [s]
def c_cipher_cages(c):
    o=obs(c); n=o['size']; N=n*n
    g=[0]*N
    for i,v in o['givens']: g[i]=v
    cage_of={}
    for k,cg in enumerate(o['cages']):
        for cell in cg['cells']: cage_of[cell]=k
    cages=o['cages']; sols=[]
    def ok_cage(k):
        cells=cages[k]['cells']; vals=[g[x] for x in cells]; s=sum(vals); m=vals.count(0)
        return s+m<=cages[k]['sum']<=s+n*m
    for i in range(N):
        if g[i] and not ok_cage(cage_of[i]): return []
    def cands(i):
        r,cc=divmod(i,n); used={g[r*n+j] for j in range(n)}|{g[j*n+cc] for j in range(n)}
        return [v for v in range(1,n+1) if v not in used]
    def rec():
        if len(sols)>1: return
        best=None
        for i in range(N):
            if not g[i]:
                cs=cands(i)
                if best is None or len(cs)<len(best[1]): best=(i,cs)
                if not cs: return
        if best is None: sols.append(''.join(map(str,g))); return
        i,cs=best
        for v in cs:
            g[i]=v
            if ok_cage(cage_of[i]): rec()
            g[i]=0
    rec(); assert len(sols)==1, len(sols)
    return sols
def c_binary_lattice(c):
    o=obs(c); w=o['width']; tr=o['traces']
    bits=lambda v:[(v>>i)&1 for i in range(w)]
    rows=[bits(x)+[1] for x,_ in tr]; M=[];cc=[]
    for j in range(w):
        sols=robust_lin(rows,[(y>>j)&1 for _,y in tr],o['max_faults_per_output_bit'],2,tries=50000,seed=j)
        assert len(sols)==1; M.append(sols[0][:w]); cc.append(sols[0][w])
    Mi=minv(M,2); out=[]
    for y in o['capture']:
        v=[((y>>j)&1)^cc[j] for j in range(w)]
        x=sum((sum(Mi[i][k]*v[k] for k in range(w))%2)<<i for i in range(w)); out.append(f'{x:05x}')
    return [','.join(out)]
def gf2_solve(rows,vals,n):
    """rows: int masks (n bits), vals bits; returns solution mask or None (requires full rank)."""
    piv={}
    for r,v in zip(rows,vals):
        r|=v<<n
        for b in range(n):
            if not (r>>b)&1: continue
            if b in piv: r^=piv[b]
            else:
                piv[b]=r; break
        else:
            if (r>>n)&1: return None
    if len(piv)<n: return None
    x=0
    for b in sorted(piv,reverse=True):
        r=piv[b]; v=(r>>n)&1
        rest=r&((1<<n)-1)&~(1<<b)
        v^=bin(rest&x).count('1')&1
        if v: x|=1<<b
    return x
def gf2_robust(rows,vals,n,maxerr,seed=0,tries=20000,k=None):
    rng=random.Random(seed); k=k or n+4; found=set()
    for t in range(tries):
        sub=rng.sample(range(len(rows)),k)
        x=gf2_solve([rows[i] for i in sub],[vals[i] for i in sub],n)
        if x is None: continue
        bad=sum((bin(r&x).count('1')&1)!=v for r,v in zip(rows,vals))
        if bad<=maxerr:
            found.add(x)
            if len(found)>1 or t>200: break
    return list(found)
def c_binary_lattice(c):
    o=obs(c); w=o['width']; tr=o['traces']
    rows=[x|(1<<w) for x,_ in tr]; M=[];cc=[]
    for j in range(w):
        sols=gf2_robust(rows,[(y>>j)&1 for _,y in tr],w+1,o['max_faults_per_output_bit'],seed=j)
        assert len(sols)==1; s=sols[0]
        M.append([(s>>i)&1 for i in range(w)]); cc.append((s>>w)&1)
    Mi=minv(M,2); out=[]
    for y in o['capture']:
        v=[((y>>j)&1)^cc[j] for j in range(w)]
        x=sum((sum(Mi[i][k]*v[k] for k in range(w))%2)<<i for i in range(w)); out.append(f'{x:05x}')
    return [','.join(out)]
def c_mixed_radix_permutation(c): return _mixed(c)
def _mixed(c):
    o=obs(c); B=o['bases']; n=len(B)
    def digs(N):
        d=[]
        for b in B: d.append(N%b); N//=b
        return d
    cand=[set(range(n)) for _ in range(n)]
    for N,e in o['probes']:
        d=digs(N)
        for j in range(n): cand[j]&={i for i in range(n) if d[i]==e[j]}
    outs=[]
    for perm in product(*[sorted(s) for s in cand]):
        if len(set(perm))<n: continue
        d=[0]*n
        for j in range(n): d[perm[j]]=o['target'][j]
        if any(d[i]>=B[i] for i in range(n)): continue
        N=0
        for i in reversed(range(n)): N=N*B[i]+d[i]
        outs.append(str(N))
    return outs
c_mixed_radix=_mixed
def c_split_codeword(c):
    o=obs(c); p=o['p']; pts=o['observations']
    f,bad=bw_decode([(x,(y-pow(x,9,p))%p) for x,y in pts],9,p); assert len(bad)==5
    F=f+[1]; r=[x for x in range(p) if peval(F,x,p)==0]; assert len(r)==9
    return [','.join(map(str,r))]
def c_adjacent_powers(c):
    o=obs(c); P={a:b for _,a,b in o['probes']}; inv={b:a for a,b in P.items()}
    return [','.join(str(inv[t]) for t in o['target'])]
def canon_huffman(lengths):
    items=sorted(lengths.items(),key=lambda kv:(kv[1],kv[0])); code=0; prev=items[0][1]; tab={}
    for i,(ch,l) in enumerate(items):
        if i: code+=1; code<<=(l-prev); prev=l
        tab[format(code,'0%db'%l)]=ch
    return tab
def huff_decode(bits,tab,maxlen):
    out=[]; cur=''
    for b in bits:
        cur+=b
        if cur in tab: out.append(tab[cur]); cur=''
        elif len(cur)>maxlen: return None
    return ''.join(out) if cur=='' else None
def deinterleave(t,lanes):
    L=len(t); lens=[(L-i+lanes-1)//lanes for i in range(lanes)]; pos=0; lanes_=[]
    for l in lens: lanes_.append(t[pos:pos+l]); pos+=l
    return ''.join(lanes_[i%lanes][i//lanes] for i in range(L))
def c_broken_telegraph_lost_codebook(c):
    o=obs(c); pl=o['partial_lengths']; miss=sorted(k for k,v in pl.items() if v is None); out=[]
    t=o['transmitted_bits']
    def flips(win):
        a,b=win
        for l in o['burst_lengths']:
            for s in range(a,b-l+1): yield s,l
    for perm in set(permutations(o['erased_length_multiset'])):
        L=dict(pl); L.update(zip(miss,perm))
        if sum(2**-v for v in L.values())>1: continue
        tab=canon_huffman(L); ml=max(L.values())
        for s1,l1 in flips(o['burst_windows'][0]):
            for s2,l2 in flips(o['burst_windows'][1]):
                tt=list(t)
                for s,l in ((s1,l1),(s2,l2)):
                    for i in range(s,s+l): tt[i]='1' if tt[i]=='0' else '0'
                m=huff_decode(deinterleave(''.join(tt),o['lanes']),tab,ml)
                if m and len(m)==o['plaintext_length'] and zlib.crc32(m.encode())==o['crc32']:
                    out.append(f"{m}|{s1}:{l1},{s2}:{l2}|"+','.join(f'{ch}:{L[ch]}' for ch in miss))
    return out
def ppowmod(base,e,mod,p):
    r=[1]; b=base
    while e:
        if e&1: r=pdivmod(pmul(r,b,p),mod,p)[1] or [0]
        b=pdivmod(pmul(b,b,p),mod,p)[1] or [0]; e>>=1
    return r
def roots_split(F,p,rng=None):
    """roots of squarefree split F over F_p via Cantor-Zassenhaus"""
    rng=rng or random.Random(7); F=ptrim(F)
    if len(F)==1: return []
    if len(F)==2: return [(-F[0])*pow(F[1],-1,p)%p]
    while True:
        a=rng.randrange(p); h=ppowmod([a,1],(p-1)//2,F,p); h=(h+[0])[:max(len(h),1)]
        h[0]=(h[0]-1)%p; g=pgcd(F,ptrim(h),p)
        if 1<len(g)<len(F):
            q,_=pdivmod(F,g,p); return roots_split(g,p,rng)+roots_split(q,p,rng)
def c_root_register(c):
    o=obs(c); p=o['p']; r=sorted(roots_split(o['coefficients'],p))
    assert all(peval(o['coefficients'],x,p)==0 for x in r) and len(r)==9
    return [','.join(map(str,r))]
def c_orphan_recurrence(c):
    o=obs(c); p=o['p']; d=9; Cs=[]
    for s in o['probes']:
        A=[s[i:i+d] for i in range(len(s)-d)]; b=[s[i+d] for i in range(len(s)-d)]
        x=solve_lin(A,b,p)
        if x is not None and x not in Cs: Cs.append(x)
    assert len(Cs)==1; cf=Cs[0]  # s[n+9]=sum cf[i] s[n+i]
    t=list(o['terminal']); seq=t[:]
    while len(seq)<120:
        # s[n] = (s[n+9]-sum_{i>=1} cf[i] s[n+i]) / cf[0]
        nv=(seq[d-1+1-1+0] if False else None)
        new=(seq[d-1+1-1] if False else None)
        v=(seq[8+1-1] if False else None)
        s9=seq[8]; rest=sum(cf[i]*seq[i-1] for i in range(1,d))
        val=(seq[d-1]-sum(cf[i]*seq[i-1] for i in range(1,d)))*pow(cf[0],-1,p)%p
        seq.insert(0,val)
    return [','.join(map(str,seq[:9])),','.join(map(str,t[:9]))]
def c_weighted_syntax(c):
    o=obs(c); T=o['terminals']; n=len(T); outs=[]
    for leafmode in ('t','0'):
        best={}
        for i,t in enumerate(T):
            for s in o['symbols']:
                best[(i,i+1,s)]=(o['leaf_costs'][s][t], f"{s}({t if leafmode=='t' else 0})")
        for L in range(2,n+1):
            for i in range(n-L+1):
                j=i+L
                for P,A,B,w in o['rules']:
                    for k in range(i+1,j):
                        a=best.get((i,k,A)); b=best.get((k,j,B))
                        if a is None or b is None: continue
                        cand=(a[0]+b[0]+w, f"{P}({a[1]},{b[1]})")
                        cur=best.get((i,j,P))
                        if cur is None or cand<cur: best[(i,j,P)]=cand
        r=best[(0,n,o['root'])]; outs.append(f"{r[0]}|{r[1]}")
    return outs
def c_unglossed_register(c):
    ex=obs(c,'compound-lexicon.json')['examples']; li=obs(c,'long-inscription.json')
    ex=[(e['gloss'],e['encoded']) for e in ex]
    syms=sorted({s for g,_ in ex for s in g},key=lambda s:-sum(g.count(s) for g,_ in ex))
    L={}; sols=[]
    def consistent():
        code={}
        for g,e in ex:
            ls=[L.get(s) for s in g]
            if None not in ls and sum(ls)!=len(e): return False
            # forward
            pos=0
            for s,l in zip(g,ls):
                if l is None: break
                sub=e[pos:pos+l]
                if code.setdefault(s,sub)!=sub: return False
                pos+=l
            pos=len(e)
            for s,l in zip(reversed(g),reversed(ls)):
                if l is None: break
                sub=e[pos-l:pos]
                if code.setdefault(s,sub)!=sub: return False
                pos-=l
            known=sum(l for l in ls if l); unk=ls.count(None)
            if not (known+2*unk<=len(e)<=known+4*unk): return False
        return code
    def rec(i):
        if len(sols)>1: return
        if i==len(syms):
            code=consistent()
            if code: sols.append(dict(code))
            return
        for l in (2,3,4):
            L[syms[i]]=l
            if consistent() is not False: rec(i+1)
            del L[syms[i]]
    rec(0)
    out=[]
    for code in sols:
        vals=list(code.values())
        if any(a!=b and b.startswith(a) for a in vals for b in vals): continue
        inv={v:k for k,v in code.items()}; s=li['encoded']; msg=''; cur=''
        for ch in s:
            cur+=ch
            if cur in inv: msg+=inv[cur]; cur=''
        if cur or len(msg)!=li['symbol_count'] or zlib.crc32(msg.encode())!=li['crc32']: continue
        order=obs(c,'compound-lexicon.json')['symbols']
        out.append(msg+'|'+','.join(code[s] for s in order))
        out.append(msg+'|'+','.join(code[s] for s in sorted(code)))
    return out
def gf2_affine_learn(pairs,w,maxerr):
    rows=[x|(1<<w) for x,_ in pairs]; M=[];cc=[]
    for j in range(w):
        sols=gf2_robust(rows,[(y>>j)&1 for _,y in pairs],w+1,maxerr,seed=j,tries=50000)
        assert len(sols)==1,(j,len(sols)); s=sols[0]
        M.append([(s>>i)&1 for i in range(w)]); cc.append((s>>w)&1)
    Mi=minv(M,2)
    def inv(y):
        v=[((y>>j)&1)^cc[j] for j in range(w)]
        return sum((sum(Mi[i][k]*v[k] for k in range(w))%2)<<i for i in range(w))
    return inv
def c_parity_coupled_permutation(c):
    o=obs(c); inv=gf2_affine_learn(o['probes'],32,17)
    return [b''.join(inv(t).to_bytes(4,'little') for t in o['target']).rstrip(b'\0').decode('latin1')]
def c_residue_mirror(c):
    o=obs(c); opts=[];ms=[]
    for p,s,pr,a,b,qt,ct in o['rows']:
        d=(s*s-4*pr)%p; rs=sqrt_mod(d,p); i2=pow(2,-1,p)
        roots={(s+r)*i2%p for r in rs}
        good=[v for v in roots if (a*v*v+b*v)%p==qt and (v**3+3*v+5)%p==ct] or [v for v in roots if (a*v*v+b*v)%p==qt or (v**3+3*v+5)%p==ct]
        opts.append(good); ms.append(p)
    out=[]
    for combo in product(*opts):
        N,_=crt(list(combo),ms)
        if N<2**105: out.append(str(N))
    return out
def c_serial_operators(c):
    o=obs(c); p=o['p']; maps={}
    for L in set(x[0] for x in o['probes']):
        maps[L]=affine1_robust([(a,b) for l,a,b in o['probes'] if l==L],p)
    outs=[]
    for prog in (o['program'],o['program'][::-1]):
        g,b=1,0
        for L in prog:
            ga,ba=maps[L]; g,b=ga*g%p,(ga*b+ba)%p
        outs.append(str((o['terminal']-b)*pow(g,-1,p)%p))
    return outs
def c_sparse_quadratic_instrument(c):
    o=obs(c); p=o['p']; pr=o['probes']; n=len(pr[0][0])
    pairs=[(i,j) for i in range(n) for j in range(i+1,n)]
    rows=[[1]+x+[x[i]*x[j]%p for i,j in pairs] for x,_ in pr]
    sols=robust_lin(rows,[y for _,y in pr],18,p,tries=200000)
    return [','.join(map(str,s)) for s in sols if sum(1 for v in s[1+n:] if v)==8]
def robust_fast(rows,vals,nerr,p,seed=1,tries=200000,extra=300):
    rng=random.Random(seed); n=len(rows[0]); found=[]; first=None
    for k in range(tries):
        sub=rng.sample(range(len(rows)),n)
        x=solve_lin([rows[i] for i in sub],[vals[i] for i in sub],p)
        if x is None: continue
        bad=sum(sum(a*b for a,b in zip(r,x))%p!=v%p for r,v in zip(rows,vals))
        if bad<=nerr:
            if x not in found: found.append(x)
            if first is None: first=k
        if first is not None and k>first+extra: break
    return found
def c_sparse_quadratic_instrument(c):
    o=obs(c); p=o['p']; pr=o['probes']; n=len(pr[0][0])
    pairs=[(i,j) for i in range(n) for j in range(i+1,n)]
    rows=[[1]+x+[x[i]*x[j]%p for i,j in pairs] for x,_ in pr]
    sols=robust_fast(rows,[y for _,y in pr],18,p)
    return [','.join(map(str,s)) for s in sols]
from fractions import Fraction
def c_fractional_press(c):
    o=obs(c); W=o['weights']; tot=sum(W); cum=[0]
    for w in W: cum.append(cum[-1]+w)
    t=Fraction(int(o['tag_hex'],16),2**o['denominator_power']); lo=Fraction(0); width=Fraction(1); msg=''
    for _ in range(o['length']):
        r=(t-lo)/width*tot
        k=max(i for i in range(len(W)) if cum[i]<=r)
        msg+=o['alphabet'][k]; lo+=width*Fraction(cum[k],tot); width*=Fraction(W[k],tot)
    assert zlib.crc32(msg.encode())==o['crc32']
    return [msg]
def c_rotated_bit_bus(c):
    o=obs(c); inv=gf2_affine_learn(o['probes'],32,9)
    return [b''.join(inv(t).to_bytes(4,'little') for t in o['target']).rstrip(b'\0').decode('latin1')]
def perm_mask_learn(pairs,w):
    perm=[];mask=[]
    for j in range(w):
        best=max((sum((((x>>i)&1)^b)==((y>>j)&1) for x,y in pairs),i,b) for i in range(w) for b in (0,1))
        perm.append(best[1]); mask.append(best[2])
    assert sorted(perm)==list(range(w))
    def inv(y):
        x=0
        for j in range(w): x|=(((y>>j)&1)^mask[j])<<perm[j]
        return x
    return inv
def c_rotated_bit_bus(c):
    o=obs(c); inv=perm_mask_learn(o['probes'],32)
    return [b''.join(inv(t).to_bytes(4,'little') for t in o['target']).rstrip(b'\0').decode('latin1')]
from fc9 import poly_sqrt
def c_parity_cathedral_twin_choirs(c):
    o=obs(c); p=o['modulus']; d=o['degree_each']
    rows=[r for r in o['rows'] if r['unordered_pair']]
    S,bS=bw_decode([(r['x'],sum(r['unordered_pair'])%p) for r in rows],d+1,p)
    P,bP=bw_decode([(r['x'],r['unordered_pair'][0]*r['unordered_pair'][1]%p) for r in rows],2*d+1,p)
    assert sorted(bS)==sorted(bP) and len(bS)==o['bad_pairs']
    D=[(a-4*b)%p for a,b in zip((pmul(S,S,p)+[0]*(2*d+1))[:2*d+1],P)]
    R=(poly_sqrt(D,p)+[0]*(d+1))[:d+1]; i2=pow(2,-1,p)
    F=[(a+b)*i2%p for a,b in zip(S,R)]; G=[(a-b)*i2%p for a,b in zip(S,R)]
    a,b=sorted([F,G]); xs=sorted(rows[i]['x'] for i in bS)
    return [','.join(map(str,a))+'|'+','.join(map(str,b))+'|'+','.join(map(str,xs))]
def c_prism_matrix(c):
    cal=obs(c,'calibration.json'); cap=obs(c,'capture.json'); p=cal['modulus']
    votes=[Counter() for _ in range(6)]
    for lab in cal['channel_labels']:
        for j,v in enumerate(lab['exported']):
            if v in lab['canonical']: votes[j][lab['canonical'].index(v)]+=1
    perm=[v.most_common(1)[0][0] for v in votes]; assert sorted(perm)==list(range(6))
    unperm=lambda e:[e[perm.index(i)] for i in range(6)]
    S=cal['samples']; rows=[s['stimulus']+[1] for s in S]; Y=[unperm(s['exported']) for s in S]
    M=[];cc=[]
    for i in range(6):
        sol=robust_fast(rows,[y[i] for y in Y],9,p); assert len(sol)==1; M.append(sol[0][:6]); cc.append(sol[0][6])
    bad=sorted(s['id'] for s,y in zip(S,Y) if any((sum(M[i][k]*s['stimulus'][k] for k in range(6))+cc[i])%p!=y[i] for i in range(6)))
    Mi=minv(M,p); prev=cap['initial_feedback']; txt=''
    for b in cap['blocks']:
        y=unperm(b); v=[(a-b2)%p for a,b2 in zip(y,cc)]
        x=[(sum(Mi[i][k]*v[k] for k in range(6))-prev[i])%p for i in range(6)]
        txt+=''.join(cap['alphabet'][t] for t in x); prev=y
    outs=[]
    for t in (txt,txt.rstrip('A')):
        if zlib.crc32(t.encode())==cap['crc32']: outs.append(t+'|'+','.join(bad))
    return outs or [txt+'|'+','.join(bad)]
def twin_from_rows(xs_pairs,p,d,nbad):
    S,bS=bw_decode([(x,(a+b)%p) for x,(a,b) in xs_pairs],d+1,p)
    P,bP=bw_decode([(x,a*b%p) for x,(a,b) in xs_pairs],2*d+1,p)
    assert sorted(bS)==sorted(bP) and len(bS)==nbad
    D=[(a-4*b)%p for a,b in zip((pmul(S,S,p)+[0]*(2*d+1))[:2*d+1],P)]
    R=(poly_sqrt(D,p)+[0]*(d+1))[:d+1]; i2=pow(2,-1,p)
    F=[(a+b)*i2%p for a,b in zip(S,R)]; G=[(a-b)*i2%p for a,b in zip(S,R)]
    a,b=sorted([F,G]); return a,b,sorted(xs_pairs[i][0] for i in bS)
def c_field_of_mirrors(c):
    b=obs(c,'bench.json'); m=obs(c,'mirrors.json')
    lo,hi=b['prime_interval']; T=b['register_tests']
    ps=[p for p in range(lo,hi+1) if all(p%k for k in range(2,int(p**.5)+1)) and sum((x*y+z)%p==r for x,y,z,r in T)==len(T)-b['register_faults']]
    outs=[]
    for p in ps:
        g,bi=affine1_robust(b['tag_calibration'],p)   # tag = g*x+bi
        xs=[((r['tag']-bi)*pow(g,-1,p)%p, r['pair']) for r in m['rows']]
        A,B,bad=twin_from_rows(xs,p,m['degree'],m['corrupted_pairs'])
        tail='|'+','.join(map(str,A))+'|'+','.join(map(str,B))+'|'+','.join(map(str,bad))
        gi=pow(g,-1,p)
        outs.append(f"{p},{g},{bi}"+tail); outs.append(f"{p},{gi},{(-bi*gi)%p}"+tail)
    return outs
def c_numbered_shares(c):
    o=obs(c); p=o['p']; pts=[]
    for a,b,y in o['shares']:
        xs=[x for x in range(1,101) if (x*x+17*x+9)%p==a and (x**3+3*x)%p==b] or [x for x in range(1,101) if (x*x+17*x+9)%p==a or (x**3+3*x)%p==b]
        if len(xs)==1: pts.append((xs[0],y))
    f,bad=bw_decode(pts,12,p); return [','.join(map(str,f))]
def c_exponent_ledger(c):
    o=obs(c); p=o['p']; es=[bsgs(g,y,p,order=p-1) for g,y in o['calibration']]
    msg=''
    for j,t in enumerate(o['target']):
        e=es[j%len(es)]; d=pow(e,-1,(p-1)); msg+=chr(pow(t,d,p))
    return [msg]
def c_triangular_function(c):
    o=obs(c); w=o['width']; pr=o['probes']; spec=[]
    for i in range(w):
        n=i+1  # unknowns: lower bits 0..i-1 and constant (bit i)
        rows=[(x&((1<<i)-1))|(1<<i) for x,_ in pr]
        base=[((y>>i)^(x>>i))&1 for x,y in pr]
        pairs=[None] if i<2 else [(a,b) for a in range(i) for b in range(a+1,i)]
        found=[]
        for pq in pairs:
            v=base if pq is None else [bb^(((x>>pq[0])&(x>>pq[1]))&1) for bb,(x,_) in zip(base,pr)]
            s=gf2_solve(rows,v,n)
            if s is not None and all((bin(r&s).count('1')&1)==vv for r,vv in zip(rows,v)): found.append((pq,s))
        assert len(found)==1,(i,len(found)); spec.append(found[0])
    out=b''
    for y in o['target']:
        x=0
        for i,(pq,s) in enumerate(spec):
            low=x|(1<<i)
            bit=((y>>i)&1)^(bin(low&s).count('1')&1)
            if pq: bit^=((x>>pq[0])&(x>>pq[1]))&1
            x|=bit<<i
        out+=x.to_bytes(3,'little')
    return [out.rstrip(b'\0').decode('latin1')]
from solvers import mob_eq, mob_apply
def c_projective_alphabet(c):
    o=obs(c); p=o['p']; pr=o['probes']; outs=[]
    for tri in combinations(range(len(pr)),3):
        ns=nullspace([mob_eq(*pr[i],p) for i in tri],p)
        if len(ns)!=1: continue
        a,b,cc,d=ns[0]; M=[[a,b],[cc,d]]
        if (a*d-b*cc)%p==0: continue
        if sum(mob_apply(M,x,p)==y for x,y in pr)>=len(pr)-9:
            Mi=[[d,-b%p],[-cc%p,a]]
            msg=bytes(mob_apply(Mi,t,p) for t in o['target']) if all(mob_apply(Mi,t,p)<256 for t in o['target']) else None
            if msg: outs.append(msg.decode('latin1')); break
    return outs
def c_frozen_recurrence(c):
    o=obs(c); p=o['modulus']; k=o['order']; tr=o['traces']
    seedkey=[kk for kk in o if kk not in ('modulus','order','traces')]
    rows=[t[:k][::-1] for t in tr]; vals=[t[k] for t in tr]
    sols=robust_fast(rows,vals,len(tr)//2,p)
    outs=[]
    for cf in sols:
        ok=True
        for t in tr:
            s=t[:k]
            for _ in range(len(t)-k): s.append(sum(a*b for a,b in zip(cf,s[::-1][:k]))%p)
            if sum(a!=b for a,b in zip(s[k:],t[k:]))!=1: ok=False
        if not ok: continue
        for sk in seedkey:
            seed=o[sk]
            if not (isinstance(seed,list) and len(seed)==k): continue
            s=list(seed)
            for _ in range(32): s.append(sum(a*b for a,b in zip(cf,s[::-1][:k]))%p)
            outs.append(','.join(map(str,cf))+'|'+','.join(map(str,s[k:])))
    return outs
def solve_unit(A,b,m):
    """solve square A x=b mod m using unit pivots only (m=2^k); None if no unit pivot."""
    n=len(A); M=[[v%m for v in r]+[bb%m] for r,bb in zip(A,b)]
    for col in range(n):
        k=next((i for i in range(col,n) if M[i][col]%2),None)
        if k is None: return None
        M[col],M[k]=M[k],M[col]; inv=pow(M[col][col],-1,m); M[col]=[v*inv%m for v in M[col]]
        for i in range(n):
            if i!=col and M[i][col]:
                f=M[i][col]; M[i]=[(v-f*w)%m for v,w in zip(M[i],M[col])]
    return [M[i][n] for i in range(n)]
def c_composite_ring_cipher(c):
    o=obs(c); m=o['modulus']; pr=o['probes']; n=len(pr[0][0])
    rows=[x+[1] for x,_ in pr]; rng=random.Random(3); M=[];cc=[]
    for i in range(n):
        vals=[y[i] for _,y in pr]; found=set()
        for t in range(5000):
            sub=rng.sample(range(len(rows)),n+1)
            s=solve_unit([rows[j] for j in sub],[vals[j] for j in sub],m)
            if s is None: continue
            bad=sum(sum(a*b for a,b in zip(r,s))%m!=v for r,v in zip(rows,vals))
            if bad<=4: found.add(tuple(s))
            if len(found) and t>500: break
        assert len(found)==1; s=list(found.pop()); M.append(s[:n]); cc.append(s[n])
    out=b''
    for y in o['target']:
        x=solve_unit(M,[(a-b)%m for a,b in zip(y,cc)],m)
        out+=b''.join(v.to_bytes(2,'big') for v in x)
    return [out.rstrip(b'\0').decode('latin1')]
def c_column_cipher(c):
    o=obs(c); outs=[]
    for perm in permutations(range(7)):
        S={};ok=True
        for pl,ct in o['probes']:
            for b in range(0,len(pl),7):
                for j in range(7):
                    a,z=pl[b+perm[j]],ct[b+j]
                    if S.setdefault(a,z)!=z: ok=False;break
                if not ok: break
            if not ok: break
        if not ok or len(set(S.values()))!=len(S): continue
        inv={v:k for k,v in S.items()}; t=o['target']; msg=''
        try:
            for b in range(0,len(t),7):
                blk=t[b:b+7]; pb=['?']*7
                for j in range(7): pb[perm[j]]=inv[blk[j]]
                msg+=''.join(pb)
        except (KeyError,IndexError): continue
        outs.append(msg[:o['length']])
    return outs
def c_interaction_ghost(c):
    o=obs(c); P=1000003; R=o['rows']; nf=o['features']; B=o['bound']; outs=[]
    for a,b in combinations(range(nf),2):
        rows=[[1]+r['features']+[r['features'][a]*r['features'][b]] for r in R]
        for s in robust_fast(rows,[r['output'] for r in R],o['corrupt_rows'],P,extra=150,tries=3000):
            s=[v if v<P//2 else v-P for v in s]
            if any(abs(v)>B for v in s) or s[-1]==0: continue
            bad=sorted(r['id'] for r,row in zip(R,rows) if sum(x*y for x,y in zip(row,s))!=r['output'])
            if len(bad)==o['corrupt_rows']: outs.append(f"{a},{b}|"+','.join(map(str,s))+'|'+','.join(bad))
    return outs
def c_carry_cipher(c):
    o=obs(c); p=o['p']; A=[];bb=[]
    for xs,ys in o['probes']:
        # S_i = alpha_i*S0 + beta_i (known)
        al,be=1,0
        for x,y in zip(xs,ys):
            A.append([x,1,al]); bb.append((y-be)%p)
            al,be=3*al%p,(3*be+5*x+y)%p
    s=solve_lin(A,bb,p); assert s is not None
    a,b,S=s; out=[]
    for y in o['target']:
        x=(y-b-S)*pow(a,-1,p)%p; out.append(x); S=(3*S+5*x+y)%p
    return [bytes(out).decode('latin1')]
def c_trellis_echo(c):
    cap=obs(c,'capture.json'); kn=obs(c,'known-experiments.json'); C=kn['output_channels']
    par=lambda v:bin(v).count('1')&1
    def xs_of(bits):
        h=0; out=[]
        for b in bits: x=(h<<1)|b; out.append(x); h=x&15
        return out
    masks=[];pols=[]
    for ch in range(C):
        best=None
        for m in range(1,32):
            for pl in (0,1):
                err=0
                for ex in kn['training']:
                    xs=xs_of([int(b) for b in ex['input']])
                    err+=sum((par(x&m)^pl)!=int(ex['output'][i*C+ch]) for i,x in enumerate(xs))
                if best is None or err<best[0]: best=(err,m,pl)
        masks.append(best[1]); pols.append(best[2])
    enc=[int(b) for b in cap['encoded']]; T=len(enc)//C
    INF=10**9; cost={0:0}; back=[]
    for t in range(T):
        new={}; bk={}
        obsb=enc[t*C:(t+1)*C]
        for h,cst in cost.items():
            for b in (0,1):
                x=(h<<1)|b; nh=x&15
                d=sum((par(x&masks[k])^pols[k])!=obsb[k] for k in range(C))
                if cst+d<new.get(nh,INF): new[nh]=cst+d; bk[nh]=(h,b)
        cost=new; back.append(bk)
    h=0; bits=[]
    for t in reversed(range(T)):
        ph,b=back[t][h]; bits.append(b); h=ph
    bits=bits[::-1][:cap['payload_bytes']*8]
    by=bytes(int(''.join(map(str,bits[i:i+8])),2) for i in range(0,len(bits),8))
    msg,crc=by[:-4],int.from_bytes(by[-4:],'big'); assert zlib.crc32(msg)==crc
    return [msg.decode()+'|'+','.join(map(str,masks))+'|'+''.join(map(str,pols))]
def c_integer_lifts(c):
    o=obs(c); v=[int(x) for x in o['terminal']]
    for i,j,cc in reversed(o['operations']):
        assert i!=j; v[i]-=cc*v[j]**2
    return [','.join(map(str,v))]
def c_latent_channel(c):
    o=obs(c); Tc=o['transition_cost']; E=o['emission_cost']; O=o['observations']; n=len(Tc); N=len(O); INF=10**18
    G=[[INF]*n for _ in range(N)]  # G[t][s]=min cost of steps t+1.. given state s at t
    for s in range(n): G[N-1][s]=0 if s==o['terminal'] else INF
    for t in range(N-2,-1,-1):
        for s in range(n): G[t][s]=min(Tc[s][u]+E[u][O[t+1]]+G[t+1][u] for u in range(n))
    tot=min(Tc[o['start']][s]+E[s][O[0]]+G[0][s] for s in range(n))
    path=[]; prev=o['start']; rem=tot
    for t in range(N):
        s=next(s for s in range(n) if Tc[prev][s]+E[s][O[t]]+G[t][s]==rem)
        rem-=Tc[prev][s]+E[s][O[t]]; path.append(s); prev=s
    return [f"{tot}|"+''.join(o['states'][s] for s in path)]
