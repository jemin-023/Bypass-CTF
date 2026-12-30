import json,zlib,hashlib
from collections import Counter,defaultdict
E={e['name']:e['json'] for e in json.load(open('note5.json'))['evidence']}
c=E['compound-traces.json'];T=c['traces'];R=E['recording.json'];S=c['states']
O={(t['start'],t['inputs'][0]):t['outputs'][0] for t in T}
V=defaultdict(Counter)
for t in T:
    for s in S:
        if O[s,t['inputs'][1]]==t['outputs'][1]:V[t['start'],t['inputs'][0]][s]+=1
N={k:v.most_common(1)[0][0] for k,v in V.items()}
def bad(N):
    n=0
    for t in T:
        s=t['start'];ok=True
        for j,(i,o) in enumerate(zip(t['inputs'],t['outputs'])):
            if j!=1 and O[s,i]!=o:ok=False
            s=N[s,i]
        n+=not(ok and s==t['end'])
    return n
b=bad(N);print('inconsistent',b,len(N))
while b:   # local repair
    best=min((bad({**N,k:s}),k,s) for k in N for s in S)
    if best[0]>=b:break
    b=best[0];N[best[1]]=best[2];print('repair',best)
print('second-output errors',sum(O[N[t['start'],t['inputs'][0]],t['inputs'][1]]!=t['outputs'][1] for t in T),'close votes',[(k,v.most_common(2)) for k,v in V.items() if len(v)>1 and v.most_common(2)[1][1]*2>=v.most_common(1)[0][1]])
s=R['initial'];o=''
for x in R['encoded']:
    i=next(i for i in 'ABCD' if O[s,i]==x);o+=i;s=N[s,i]
print(s==R['terminal'],zlib.crc32(o.encode())==R['crc32'])
tab='\n'.join(f'{s},{i},{O[s,i]},{N[s,i]}' for s in S for i in c['input_symbols'])
open('a5.txt','w').write(o+'|'+hashlib.sha256(tab.encode()).hexdigest())
