from lib import *
from collections import defaultdict
ev=note(7)['evidence'];J=ev[1]['json'];S={}
for g in ev[0]['json']['gates']:
    c=[(p,a,s) for p in range(3,10) for a in range(p) for s in range(1,p) if sum(((t-a)%p<s)!=bool(o) for t,o in g['observations'])==g['faults']]
    print(g['gate'],c); assert len(c)==1; S[g['gate']]=c[0]
adj=defaultdict(list)
for e in J['edges']: adj[e[1]].append(e); assert e[1]<e[2]
c1,c2=J['checkpoints'];N=J['nodes'];L=defaultdict(list);L[N[0]]=[((None,0,0),(0,0,0,0),((N[0],),''))]
# key: last colour, colour mask, checkpoint/voucher flags(1=c1,2=c2,4=used)
def dom(a,b): return all(x<=y for x,y in zip(a[1],b[1])) and (a[1][0]<b[1][0] or a[2]<=b[2])
for n in N[:-1]:
    by=defaultdict(list)
    for l in sorted(L[n],key=lambda l:(l[1],l[2])):
        if not any(dom(q,l) for q in by[l[0]]): by[l[0]].append(l)
    for (lc,mask,fl),ls in by.items():
        if n>=c1 and not fl&1 or n>=c2 and not fl&2: continue
        for _,(toll,t,en,rk),(path,v) in ls:
            for id,_,d,w,du,e,r,c,g in adj[n]:
                if en+e>J['energy'] or rk+r>J['risk']: continue
                p,a,s=S[g];q=t
                while (q-a)%p>=s:q+=1
                q+=du
                if q>J['deadline']: continue
                f=fl|(d==c1)|2*(d==c2);w2=toll+w+(J['change_fee'] if lc is not None and lc!=c else 0)
                k=(c,mask|1<<c);np=path+(d,)
                L[d].append((k+(f,),(w2,q,en+e,rk+r),(np,v)))
                if fl&1 and not fl&4 and c==J['permit_color']:
                    L[d].append((k+(f|4,),(w2-min(w,J['permit_discount']),q,en+e,rk+r),(np,id)))
F=sorted((l[1][0],l[1][1],l[2]) for l in L[N[-1]] if l[0][1]==15 and l[0][2]==7)
print(F[:4]);c,t,(p,v)=F[0]
ans(7,';'.join(f'{g}:{a},{b},{d}' for g,(a,b,d) in sorted(S.items()))+'|'+'>'.join(p)+f'|{v}|{c}|{t}')
