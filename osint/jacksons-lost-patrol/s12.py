exec(open('lib.py').read())
J=load(12);d={f['name']:f['json'] for j in J for f in j}
B=d['balances.json'];C=d['clearing.json'];M=d['merchant.json'];Q=d['placement.json']
def dedupe(L):
    m={}
    for x in L:
        assert m.setdefault(x['id'],x)==x
    return list(m.values())
cr=dedupe(C['credits']);ev=dedupe(M['events']);rf=dedupe(M['refunds'])
off={}
cal=collections.defaultdict(list)
for c in C['clock_calibration']:cal[c['terminal']].append(c['raw']-c['trusted'])
for t,v in cal.items():off[t],n=collections.Counter(v).most_common(1)[0];assert n==5
rate=C['rates']
conv=lambda r,a:(2*rate[r][0]*a+rate[r][1])//(2*rate[r][1])
g=collections.defaultdict(lambda:([],[]))
for p in ev:g[(p['terminal'],p['auth'],p['rate'],conv(p['rate'],p['minor']))][0].append((p['time'],p['id'],p))
for c in cr:g[(c['terminal'],c['auth'],c['rate'],c['settled_minor'])][1].append((c['raw_time']-off[c['terminal']],c['id'],c))
dest={}
for k,(P,Cc) in g.items():
    P.sort(key=lambda t:t[0]);Cc.sort(key=lambda t:t[0]);assert len(P)==len(Cc),k
    for a,b in zip(P,Cc):
        assert b[0]-a[0] in(0,1),(k,a[0],b[0]);dest[a[1]]=b[2]['destination']
bal=dict(B['opening'])
pm={p['id']:p for p in ev}
for p in ev:
    bal[p['source']]-=p['minor'];bal[dest[p['id']]]+=conv(p['rate'],p['minor'])
for r in rf:
    p=pm[r['payment']];bal[p['source']]+=r['minor'];bal[dest[p['id']]]-=conv(p['rate'],r['minor'])
diff=[(a,B['reported_close'][a]-bal[a]) for a in sorted(bal) if B['reported_close'][a]!=bal[a]]
print(len(diff),len(ev),len(cr),len(rf));assert len(diff)==11
a1=','.join(f'{a}:{v}' for a,v in diff)
n=11;D=Q['distance'];P=Q['placement'];I=Q['interaction']
best=[10**12,None,0]
def rec(i,used,cost,p):
    if cost>best[0]:return
    if i==n:
        if cost<best[0]:best[:]=[cost,p[:],1]
        else:best[2]+=1
        return
    lb=cost
    for k in range(i,n):
        m=min((P[k][s]+sum(I[k][j]*D[s][p[j]] for j in range(i)) for s in range(n) if not used>>s&1 and P[k][s] is not None),default=None)
        if m is None:return
        lb+=m
    if lb>best[0]:return
    c=sorted((P[i][s]+sum(I[i][j]*D[s][p[j]] for j in range(i)),s) for s in range(n) if not used>>s&1 and P[i][s] is not None)
    for v,s in c:
        rec(i+1,used|1<<s,cost+v,p+[s])
rec(0,0,0,[]);print(best);assert best[2]==1
finish(12,[a1,f"{','.join(map(str,best[1]))}|{best[0]}"])
