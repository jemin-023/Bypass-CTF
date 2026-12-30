import json,hashlib,sys,os
B='/mnt/project-files/ctf/palimpsest-index/'
def load(q,i,f='observations.json'): return json.load(open(B+'pages/%02d/rec%d_%s'%(q,i,f)))
def chk(o,s): return hashlib.sha256(s.encode()).hexdigest()==o['answer_sha256']
def save(q,L):
    f=B+'answers.json';a=json.load(open(f));a[str(q)]='\n'.join(L);json.dump(a,open(f,'w'),indent=1);print('saved',q)
def works(q,L):
    import pickle,zlib
    P=pickle.load(open('/root/w/plx.pkl','rb'));a=json.load(open(B+'answers.json')) if 0 else None
    c=P[q+1][:4000];ks=hashlib.shake_256(b'PI'+(q+1).to_bytes(4,'big')+'\n'.join(L).encode()).digest(len(c))
    raw=bytes(x^y for x,y in zip(c,ks))
    if raw[:2] not in(b'x\x9c',b'x\xda',b'x\x01',b'x^'): return False
    try: zlib.decompressobj().decompress(raw);return True
    except Exception: return False
def trysave(q,opts):
    import itertools
    for L in itertools.product(*[o if isinstance(o,list) else [o] for o in opts]):
        if works(q,L): save(q,list(L));print('UNLOCKED');return True
    print('no option works',q);return False
def gsolve(M,p):
    # M rows augmented; returns one solution (free=0) or None
    M=[[v%p for v in r] for r in M];n=len(M[0])-1;piv=[];r=0
    for c in range(n):
        k=next((i for i in range(r,len(M)) if M[i][c]),None)
        if k is None: continue
        M[r],M[k]=M[k],M[r];iv=pow(M[r][c],-1,p);M[r]=[v*iv%p for v in M[r]]
        for i in range(len(M)):
            if i!=r and M[i][c]: f=M[i][c];M[i]=[(a-f*b)%p for a,b in zip(M[i],M[r])]
        piv.append(c);r+=1
    if any(row[n] for row in M[r:]): return None
    x=[0]*n
    for i,c in enumerate(piv): x[c]=M[i][n]
    return x
def bw(pts,k,e,p):
    # poly with k coeffs, up to e errors
    M=[[pow(x,i,p) for i in range(k+e)]+[-y*pow(x,i,p) for i in range(e)]+[y*pow(x,e,p)] for x,y in pts]
    s=gsolve(M,p)
    if s is None: return None
    Q=s[:k+e];E=s[k+e:]+[1];q=[0]*k
    for i in range(k-1,-1,-1):
        q[i]=Q[i+e]
        for j in range(e+1): Q[i+j]=(Q[i+j]-q[i]*E[j])%p
    return q if not any(Q) else None
def knap(items,bud):
    import numpy as np
    sh=tuple(b+1 for b in bud);F=[np.zeros(sh,np.int64)]
    for it in reversed(items):
        c=it['costs'];f=F[-1].copy()
        if all(x<=b for x,b in zip(c,bud)):
            s=tuple(slice(x,None) for x in c);e=tuple(slice(0,n-x) for x,n in zip(c,sh))
            f[s]=np.maximum(f[s],F[-1][e]+it['value'])
        F.append(f)
    F=F[::-1];st=tuple(bud);r=[]
    for i,it in enumerate(items):
        n=tuple(b-c for b,c in zip(st,it['costs']))
        if min(n)>=0 and F[i+1][n]+it['value']==F[i][st]: r.append(it['id']);st=n
    return int(F[0][tuple(bud)]),r
def route(o,legal,edges):
    # edges: (id,a,b,toll,dur,en,risk,color,extra) ; legal(extra,t)
    import heapq
    from collections import defaultdict
    adj=defaultdict(list);cols=sorted({e[7] for e in edges});full=(1<<len(cols))-1
    for e in edges: adj[e[1]].append(e)
    c1,c2=o['checkpoints'];end=o['nodes'][-1];INF=10**9
    def lb(k):
        d={n:INF for n in o['nodes']};d[end]=0
        for _ in o['nodes']:
            for e in edges:
                if d[e[2]]+e[k]<d[e[1]]: d[e[1]]=d[e[2]]+e[k]
        return d
    lt,le,lr=lb(4),lb(5),lb(6);fr=defaultdict(list);h=[(0,0,(o['nodes'][0],),'',0,0,-1,0,0,0)];best=None
    while h:
        c,t,sq,vid,en,ri,col,mask,st,v=heapq.heappop(h)
        if best and c>best[0]: break
        u=sq[-1];key=(u,col,mask,st,v)
        if any(C<=c and T<=t and E<=en and R<=ri and (C<c or (S,V)<=(sq,vid)) for C,T,E,R,S,V in fr[key]): continue
        fr[key].append((c,t,en,ri,sq,vid))
        if u==end and st==2 and v==2 and mask==full:
            if best is None or (c,t,sq,vid)<best: best=(c,t,sq,vid)
        for i,a,b,toll,du,eg,rk,cl,ex in adj[u]:
            d=t
            while not legal(ex,d): d+=1
            T=d+du;E1=en+eg;R1=ri+rk
            if T+lt[b]>o['deadline'] or E1+le[b]>o['energy'] or R1+lr[b]>o['risk']: continue
            base=c+(o['change_fee'] if col!=-1 and cl!=col else 0);m=mask|1<<cols.index(cl);s2=st;v2=v
            if b==c1 and st==0: s2=1;v2=1
            elif b==c2 and st==1: s2=2
            heapq.heappush(h,(base+toll,T,sq+(b,),vid,E1,R1,cl,m,s2,v2))
            if v==1 and cl==o['permit_color']: heapq.heappush(h,(base+max(0,toll-o['permit_discount']),T,sq+(b,),i,E1,R1,cl,m,s2,2))
    return best
def chrono(c):
    import zlib
    E=c['events'];pre=c['precedence']
    gk=[k for k in c if 'group' in k][0];N=24
    aft={e:[] for e in E};bef={e:[] for e in E}
    for a,b in pre: aft[a].append(b);bef[b].append(a)
    def clo(e,g,m):
        if e not in m: 
            s=set()
            for x in g[e]: s|={x}|clo(x,g,m)
            m[e]=s
        return m[e]
    ma,mb={},{};lo={e:len(clo(e,bef,mb)) for e in E};hi={e:N-1-len(clo(e,aft,ma)) for e in E}
    G=[]
    for g in c[gk]:
        M=sorted(g.get('members') or g.get('events') or [v for v in g.values() if isinstance(v,list)][0]);S,W=g['slot_sum'],g['weighted'];L=[]
        for a in range(lo[M[0]],hi[M[0]]+1):
            for b in range(lo[M[1]],hi[M[1]]+1):
                if b==a: continue
                # c+d=S-a-b ; 3c+4d=W-a-2b
                r=S-a-b;q=W-a-2*b;dd=q-3*r;cc=r-dd
                if len({a,b,cc,dd})<4: continue
                p=dict(zip(M,(a,b,cc,dd)))
                if all(lo[k]<=v<=hi[k] for k,v in p.items()) and all(p[y]>v for x,v in p.items() for y in ma[x] if y in p): L.append(p)
        G.append(L)
    print([len(g) for g in G]);sols=[];bad=0
    def go(L,p):
        nonlocal bad
        if not L:
            o=','.join(sorted(E,key=p.get))
            if zlib.crc32(o.encode())==crc: sols.append(o)
            else: bad+=1
            return
        i=min(range(len(L)),key=lambda i:len(L[i]))
        for q in L[i]:
            us=set(q.values());R=[]
            for j,l in enumerate(L):
                if j==i: continue
                t=[z for z in l if not us&set(z.values()) and all((y not in ma[x] or z[y]>v) and (y not in mb[x] or z[y]<v) for x,v in q.items() for y in z)]
                if not t: break
                R.append(t)
            else: go(R,{**p,**q})
    crc=[v for k,v in c.items() if 'crc' in k][0]
    go(G,{});print(sols,bad);
    return sols
