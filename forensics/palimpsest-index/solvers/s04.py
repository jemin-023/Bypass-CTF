import sys;sys.path.insert(0,'/root')
from lib import *
import glob,collections,zlib
from itertools import combinations
G=collections.defaultdict(list)
for f in glob.glob(B+'pages/04/rec0_shards_*'):
    b=open(f,'rb').read();G[b[:10]].append((b[10],[int.from_bytes(b[11+2*k:13+2*k],'big') for k in range(20)],f.split('shards_')[1][:-4]))
p=257
def solve(pts):
    n=len(pts);M=[[pow(x,k,p) for k in range(n)]+list(v) for x,v in pts]
    for c in range(n):
        r=next(r for r in range(c,n) if M[r][c]);M[c],M[r]=M[r],M[c];iv=pow(M[c][c],-1,p);M[c]=[v*iv%p for v in M[c]]
        for r in range(n):
            if r!=c and M[r][c]: f=M[r][c];M[r]=[(a-f*b)%p for a,b in zip(M[r],M[c])]
    return [r[n:] for r in M]
bad=[];ch={}
for g,s in G.items():
    for d in combinations(range(len(s)),2):
        k=[s[i] for i in range(len(s)) if i not in d]
        co=solve([(x,v) for x,v,_ in k[:8]])
        if all(sum(co[i][j]*pow(x,i,p) for i in range(8))%p==v[j] for x,v,_ in k[8:] for j in range(20)):
            fr=bytes(v for r in co for v in r);l=fr[1];print(g,fr,zlib.crc32(fr[:2+l])==int.from_bytes(fr[2+l:6+l],'big'))
            ch[fr[0]]=fr[2:2+l].decode();bad+=[s[i][2] for i in d]
r=''.join(ch[k] for k in sorted(ch))+'|'+','.join(sorted(bad));print(sorted(ch),r)
open('/root/w/4a','w').write(r)
c=load(4,1,'parallel-corpus.json');print(c.keys(),len(c['examples']))
for e in c['examples'][:60]: print(e['utterance'],e['gloss'])
for k in c:
    if k!='examples': print(k,str(c[k])[:3000])
print(collections.Counter(w for e in c['examples'] for w in e['gloss']))
print('=======')
T={'um':'present','ak':'past','es':'future'}
nm=collections.defaultdict(collections.Counter);vm=collections.defaultdict(collections.Counter)
def parse(u):
    s=ob=v=None
    for w in u.split():
        if w[:2]=='qu' and w[-2:] in('il','or') : s=w[2:]
        elif w[:2]=='za' and w[-2:] in('il','or'): ob=w[2:]
        else: v=w
    return s,v,ob
bt=0
for e in c['examples']:
    s,v,ob=parse(e['utterance']);g=e['gloss'];
    nm[s][g[0],g[1]]+=1;nm[ob][g[3],g[4]]+=1;vm[v[:-2]][g[2]]+=1;bt+=T[v[-2:]]!=g[5]
print(bt)
for k in nm: print(k,dict(nm[k]))
for k in vm: print(k,dict(vm[k]))
def top(C): return [x for x in C.most_common() if '?' not in x[0] and x[0]!='?'][0][0]
out=[]
for u in c['queries']:
    s,v,ob=parse(u);a=top(nm[s]);b=top(nm[ob]);out.append('-'.join([*a,top(vm[v[:-2]]),*b,T[v[-2:]]]))
r2='|'.join(out);print(len(out),r2);print({k:v for k,v in c.items() if 'sha' in k})
save(4,[r,r2])
