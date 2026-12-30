import json
from ortools.sat.python import cp_model
g=json.load(open('note9.json'))['evidence'][0]['json'];W,H=g['width'],g['height']
m=cp_model.CpModel();x=[m.NewIntVar(0,g['max_cell'],f'x{i}') for i in range(W*H)]
for r in range(H):m.Add(sum(x[r*W:(r+1)*W])==g['row_totals'][r])
for c in range(W):m.Add(sum(x[c::W])==g['column_totals'][c])
ok=[]
for q in g['measurements']:
    b=m.NewBoolVar(q['id']);ok.append(b)
    m.Add(sum(a*v for a,v in zip(q['mask'],x) if a)==q['reading']).OnlyEnforceIf(b)
m.Add(sum(ok)>=len(ok)-g['faults'])
first=None
for k in range(2):
    s=cp_model.CpSolver();s.parameters.num_workers=8;s.parameters.max_time_in_seconds=50
    st=s.Solve(m);print(s.StatusName(st),round(s.WallTime(),1))
    if st not in(cp_model.OPTIMAL,cp_model.FEASIBLE):break
    v=[s.Value(a) for a in x]
    bad=sorted(q['id'] for q in g['measurements'] if sum(a*b for a,b in zip(q['mask'],v))!=q['reading']);print(v,bad)
    if k==0:open('a9.txt','w').write(''.join(map(str,v))+'|'+','.join(bad))
    d=[]
    for a,val in zip(x,v):
        b=m.NewBoolVar('');m.Add(a!=val).OnlyEnforceIf(b);d.append(b)
    m.AddBoolOr(d)
