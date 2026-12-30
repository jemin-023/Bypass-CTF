from lib import *
O=sys.argv[1]
d=load(O,19,1)[0]['json'];N=d['nodes'];n=len(N);cal=d['label_calibration'];T=d['probe_tests'];p=10007
bus=[max(range(n),key=lambda i:sum(a[i]==b[s] for a,b in cal)) for s in range(n)];print([sum(a[i]==b[s] for a,b in cal) for s,i in enumerate(bus)],len(cal));assert len(set(bus))==n
adj=[None]*n
for s in range(n):
    while 1:
        q=random.sample(T,n);r=solvep([t['probe'] for t in q],[[t['measured'][s]%p] for t in q],p)
        if not r:continue
        r=[v[0] for v in r]
        if max(r)<=1:break
    print(sum(sum(a*b for a,b in zip(r,t['probe']))!=t['measured'][s] for t in T),end=' ')
    adj[bus[s]]=r
assert all(adj[i][j]==adj[j][i] for i in range(n) for j in range(n)) and not any(adj[i][i] for i in range(n))
a1=','.join(f'{N[i]}>{N[j]}' for i in range(n) for j in range(i+1,n) if adj[i][j])+'|'+','.join(map(str,bus));print(a1)
D=load(O,19,3);c=D[0]['json'];q=D[1]['json'];Q=c['states'];I=c['input_symbols'];out={};ln=Counter()
for t in c['traces']:
    k=(t['start'],t['inputs'][0]);assert out.setdefault(k,t['outputs'][0])==t['outputs'][0];ln[len(t['inputs'])]+=1
print(ln,len(out))
sc={(s,a):Counter() for s in Q for a in I}
for t in c['traces']:
    s,i,o=t['start'],t['inputs'],t['outputs']
    if len(i)==1:sc[s,i[0]][t['end']]+=1000
    else:
        for u in Q:sc[s,i[0]][u]+=out[u,i[1]]==o[1]
nx={k:v.most_common(1)[0][0] for k,v in sc.items()}
def run(t,nx):
    s=t['start'];o=[]
    for a in t['inputs']:o.append(out[s,a]);s=nx[s,a]
    return s==t['end'],sum(x!=y for x,y in zip(o,t['outputs']))
def tot(nx):return sum((not r[0])+min(r[1],1)*.01 for r in(run(t,nx) for t in c['traces']))
cur=tot(nx);print(cur)
imp=1
while imp:
    imp=0
    for k in nx:
        for u in Q:
            m=dict(nx);m[k]=u;v=tot(m)
            if v<cur:nx,cur,imp=m,v,1
print(cur,Counter(run(t,nx) for t in c['traces']))
s=q['initial'];x=''
for o in q['encoded']:
    a=next(a for a in I if out[s,a]==o);x+=a;s=nx[s,a]
print(x,s==q['terminal'],zlib.crc32(x.encode())==q['crc32'])
tab='\n'.join(f'{s},{a},{out[s,a]},{nx[s,a]}' for s in Q for a in I)
save(O,19,a1,x+'|'+hashlib.sha256(tab.encode()).hexdigest())
