import sys,json,numpy as np
from scipy.optimize import milp,LinearConstraint,Bounds
d=json.load(open(sys.argv[1])); W=d['width'];H=d['height']; n=W*H; ms=d['measurements']; m=len(ms); BIG=200
def solve(extra=None):
    # vars: x(n), e(m)
    A=[];lo=[];hi=[]
    for r in range(H):
        row=np.zeros(n+m); row[r*W:(r+1)*W]=1; A.append(row); lo.append(d['row_totals'][r]); hi.append(d['row_totals'][r])
    for c in range(W):
        row=np.zeros(n+m); row[c:n:W]=1; A.append(row); lo.append(d['column_totals'][c]); hi.append(d['column_totals'][c])
    for k,mm in enumerate(ms):
        row=np.zeros(n+m); row[:n]=mm['mask']; row[n+k]=-BIG; A.append(row.copy()); lo.append(-np.inf); hi.append(mm['reading'])
        row[n+k]=BIG; A.append(row); lo.append(mm['reading']); hi.append(np.inf)
    row=np.zeros(n+m); row[n:]=1; A.append(row); lo.append(d['faults']); hi.append(d['faults'])
    if extra:
        for r,l,h in extra: A.append(r); lo.append(l); hi.append(h)
    res=milp(np.zeros(n+m),constraints=LinearConstraint(np.array(A),lo,hi),integrality=np.ones(n+m),bounds=Bounds([0]*n+[0]*m,[d['max_cell']]*n+[1]*m))
    if res.x is None: return None
    v=np.round(res.x).astype(int); return v[:n],v[n:]
x,e=solve(); bad=[ms[k]['id'] for k in range(m) if e[k]]
print(''.join(map(str,x)),bad)
# uniqueness: forbid this bad set
row=np.zeros(n+m); row[n:]=e
alt=solve([(row,-np.inf,d['faults']-1)]); print('alt',alt if alt is None else (''.join(map(str,alt[0])),[ms[k]['id'] for k in range(m) if alt[1][k]]))
ans=''.join(map(str,x))+'|'+','.join(sorted(bad)); print(ans); open('/root/w/a8.txt','w').write(ans)
