from collections import Counter
def solve(j):
    d=j['evidence'][0]['json']; p=d['modulus']; N=d['nodes']; D={}
    for r in d['readings']:
        D[(r['a'],r['b'])]=r['delta']; D[(r['b'],r['a'])]=(-r['delta'])%p
    a0,ph0=d['anchor']; ph={a0:ph0}
    for v in N:
        if v==a0: continue
        c=Counter([(ph0+D[(a0,v)])%p]+[(ph0+D[(a0,w)]+D[(w,v)])%p for w in N if w not in(a0,v)])
        ph[v]=c.most_common(1)[0][0]
    bad=sorted(r['id'] for r in d['readings'] if (ph[r['b']]-ph[r['a']])%p!=r['delta'])
    assert len(bad)==d['faults'], len(bad)
    return ','.join(str(ph[v]) for v in N)+'|'+','.join(bad)
