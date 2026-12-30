import re,json,hashlib,itertools,random
html=open('r01.html').read()
J=[json.loads(x) for x in re.findall(r'<script type="application/json">(.*?)</script>',html,re.S)]
F=J[0][0]['json']
W,H=F['width'],F['height'];holes={tuple(h) for h in F['holes']}
cells={(x,y) for x in range(W) for y in range(H)}-holes
def variants(sh):
    out=set()
    for s in range(8):
        t=[]
        for x,y in sh:
            if s&4:x=-x
            for _ in range(s&3):x,y=-y,x
            t.append((x,y))
        mx=min(p[0] for p in t);my=min(p[1] for p in t)
        out.add(frozenset((x-mx,y-my) for x,y in t))
    return out
pl={}
for k,sh in F['pieces'].items():
    a=tuple(F['anchors'][k]);ps=set()
    for v in variants(sh):
        for vx,vy in v:
            c=frozenset((a[0]+x-vx,a[1]+y-vy) for x,y in v)
            if c<=cells: ps.add(c)
    pl[k]=list(ps)
print(len(cells),sum(len(s) for s in F['pieces'].values()))
sols=[]
def rec(free,left,cur):
    if len(sols)>1:return
    if not left:
        if not free: sols.append(dict(cur))
        return
    opts={k:[c for c in pl[k] if c<=free] for k in left}
    k=min(opts,key=lambda k:len(opts[k]));best=[(k,c) for c in opts[k]]
    for cell in free:
        o=[(k,c) for k in left for c in opts[k] if cell in c]
        if len(o)<len(best):best=o
    for k,c in best:
        cur[k]=c;rec(free-c,left-{k},cur);del cur[k]
rec(frozenset(cells),frozenset(pl),{})
print('cover solutions',len(sols))
a1='|'.join(k+':'+','.join(f'{x}.{y}' for x,y in sorted(sols[0][k],key=lambda p:(p[1],p[0]))) for k in sorted(pl))
R=J[1][0]['json'];C=R['constraints']
names=sorted({c[0] for c in C}|{c[1] for c in C})
def solve():
    for it in range(20000):
        par={n:n for n in names};off={n:0 for n in names}
        def find(n):
            if par[n]==n:return n,0
            r,o=find(par[n]);par[n]=r;off[n]+=o;return r,off[n]
        for a,b,d in random.sample(C,len(C)):
            ra,oa=find(a);rb,ob=find(b)
            if ra!=rb: par[rb]=ra;off[rb]=oa+d-ob
        pos={n:find(n)[1] for n in names}
        if len({find(n)[0] for n in names})>1:continue
        bad=sum(pos[b]-pos[a]!=d for a,b,d in C)
        if bad==6:return pos
pos=solve()
for sign in (1,-1):
    a2=','.join(sorted(names,key=lambda n:sign*pos[n]))
    if hashlib.sha256(a2.encode()).hexdigest()==R['answer_sha256']:print('register verified, sign',sign);break
else: print('register HASH MISMATCH')
ans=a1+'\n'+a2
open('a01.txt','w').write(ans)
exec(open('chain.py').read())
s=dec(2,ans);open('r02.html','w').write(s);print(len(s));print(s)
