import json,itertools,base64
E={e['name']:e.get('json') or base64.b64decode(e['base64']) for e in json.load(open('note8.json'))['evidence']}
fx=E['assembler-fixtures.json'];N=E['compound-traces.json']['registers'];opt=[]
from collections import Counter
for p in itertools.permutations(range(3)):
    (m,c),=Counter(tuple(f['logical'][p[j]]^bytes.fromhex(f['packed'])[j] for j in range(3)) for f in fx['fixtures']).most_common(1)
    opt.append((c,p,m))
opt.sort(reverse=True);print(opt[:3],len(fx['fixtures']));_,order,mask=opt[0]
def unpack(b):
    r=[]
    for i in range(0,len(b),3):
        l=[0]*3
        for j in range(3):l[order[j]]=b[i+j]^mask[j]
        r.append(l)
    return r
T=[(bytes.fromhex(t['before']),unpack(bytes.fromhex(t['packed_stream'])),bytes.fromhex(t['exported_after'])) for t in E['compound-traces.json']['traces']]
P=unpack(E['program.bin']);assert len(E['program.bin'])%3==0
ops=sorted({i[0] for t in T for i in t[1]}|{i[0] for i in P});print(ops,len(P))
src=open('s4.py').read();names=['XOR','ADD','ROL','SWAP','MIX','MUL','XORMIX']
exec(src[src.index('rol='):src.index('T.sort')])
T.sort(key=lambda t:len(t[1]));sols=[]
for p in itertools.permutations(names):
    m=dict(zip(ops,p))
    if any(m[o] in('SWAP','MIX','XORMIX') and (b>=N or a==b) for t in T for o,a,b in t[1]):continue
    cand=[set(range(N)) for _ in range(N)]
    for b,ins,x in T:
        s=run(b,ins,m)
        for k in range(N):cand[k]={c for c in cand[k] if s[c]==x[k]}
        if not all(cand):break
    else:sols.append((m,cand))
print(len(sols),[[len(c) for c in s[1]] for s in sols])
m,c=sols[0];perm=[next(iter(x)) for x in c];assert sorted(perm)==list(range(N))
x=bytes.fromhex(E['terminal.json']['exported']);r=[0]*N
for k,i in enumerate(perm):r[i]=x[k]
init=run(r,P,m,True);assert run(init,P,m)==r
j=lambda v:','.join(map(str,v))
open('a8.txt','w').write('|'.join([bytes(init).hex(),j(order),j(mask),j(perm),','.join(f'{o}:{m[o]}' for o in ops)]))
