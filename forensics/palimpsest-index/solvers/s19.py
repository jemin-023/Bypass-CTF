import sys;sys.path.insert(0,'/root');sys.setrecursionlimit(10000)
from lib import *
import zlib
from collections import Counter
s=load(19,0,'short-reads.json');br=load(19,0,'paired-reads.json')['bridges']
rc=lambda x:x[::-1].translate(str.maketrans('ACGT','TGCA'));cn=lambda x:min(x,rc(x))
C=Counter(cn(r) for r in s['reads']);C={k:round(v/s['nominal_depth']) for k,v in C.items()};C={k:v for k,v in C.items() if v};L=s['length'];K=s['k']
print(sum(C.values()),L,Counter(C.values()))
sols=[];cnt=0
def ok(q):
    d=q+q
    for b in br:
        l,r,D=b['left'],b['right'],b['start_distance'];h=False
        for a,c in((l,r),(rc(r),rc(l))):
            i=d.find(a)
            while 0<=i<L:
                if (d+q)[i+D:i+D+K]==c: h=True
                i=d.find(a,i+1)
        if not h: return False
    return True
# iterative dfs
an=s['anchor'];C[cn(an)]-=1
st=[(an,list('ACGT'))];seq=an;used=[cn(an)]
stack=[iter('ACGT')]
while stack:
    try: ch=next(stack[-1])
    except StopIteration:
        stack.pop();C[used.pop()]+=1;seq=seq[:-1];continue
    n=cn(seq[-16:]+ch)
    if C.get(n,0)>0:
        C[n]-=1;used.append(n);seq+=ch
        if len(used)==L:
            cnt+=1
            if seq[L:]==seq[:K-1]:
                if ok(seq[:L]): sols.append(seq[:L])
            if cnt%10000==0: print(cnt,len(sols))
            if cnt>300000: break
        stack.append(iter('ACGT'))
print(cnt,len(sols),[x[:80] for x in sols])
o=load(19,1,'parity-card.json');print({k:str(v)[:100] for k,v in o.items() if k not in('known',)})
N=169;kn={int(k):v for k,v in o['known'].items()};un=[i for i in range(N) if i not in kn];rows=[]
pk=[k for k,v in o.items() if isinstance(v,list)][0]
for e in o[pk]:
    ix,v=(e if isinstance(e,list) else ([x for x in e.values() if isinstance(x,list)][0],[x for x in e.values() if not isinstance(x,list)][0]))
    row=[0]*(len(un)+1);row[-1]=v
    for i in ix:
        if i in kn: row[-1]^=kn[i]
        else: row[un.index(i)]^=1
    rows.append(row)
x=gsolve(rows,2);kn.update(zip(un,x));r=''.join(str(kn[i]) for i in range(N));print(r,zlib.crc32(r.encode())==[v for k,v in o.items() if 'crc' in k or 'checksum' in k][0])
trysave(19,[sorted(set(sols)),r])
