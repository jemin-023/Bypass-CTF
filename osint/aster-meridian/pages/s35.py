from lib import *;import zlib
from ortools.sat.python import cp_model
A=load(35);D=A[0][1]['damaged-clues.json'];N=D['size']
def lines(runs,total):
  known=sum(r for r in runs if r is not None);nn=runs.count(None);res=[]
  def lens(i,rem,cur):
    if i==len(runs):
      if rem==0:yield cur
      return
    if runs[i] is not None:yield from lens(i+1,rem,cur+[runs[i]])
    else:
      left=runs[i+1:].count(None)
      for v in range(1,rem-left+1):yield from lens(i+1,rem-v,cur+[v])
  for L in lens(0,total-known,[]):
    k=len(L);free=N-sum(L)-(k-1)
    if free<0:continue
    def place(i,pos,cur):
      if i==k:res.append(tuple(cur+[0]*(N-len(cur))));return
      for g in range(0,N-pos-(sum(L[i:])+(k-i-1))+1):
        nc=cur+[0]*g+[1]*L[i]+([0] if i<k-1 else [])
        place(i+1,pos+g+L[i]+(1 if i<k-1 else 0),nc)
    place(0,0,[])
  return list(set(res))
m=cp_model.CpModel();x=[[m.NewBoolVar('') for c in range(N)] for r in range(N)]
for r,cl in enumerate(D['rows']):
  L=lines(cl['runs'],cl['total']);m.AddAllowedAssignments(x[r],L)
for c,cl in enumerate(D['columns']):
  L=lines(cl['runs'],cl['total']);m.AddAllowedAssignments([x[r][c] for r in range(N)],L)
h=N//2;q=D['quadrants']
for k,(r0,c0) in enumerate([(0,0),(0,h),(h,0),(h,h)]):m.Add(sum(x[r][c] for r in range(r0,r0+h) for c in range(c0,c0+h))==q[k])
m.Add(sum(x[i][i] for i in range(N))==D['diagonals'][0]);m.Add(sum(x[i][N-1-i] for i in range(N))==D['diagonals'][1])
s=cp_model.CpSolver();s.parameters.max_time_in_seconds=120;st=s.Solve(m);print(s.StatusName(st))
g=[s.Value(x[r][c]) for r in range(N) for c in range(N)];a1=''.join(map(str,g))
m.AddBoolOr([x[r][c].Not() if g[r*N+c] else x[r][c] for r in range(N) for c in range(N)])
s2=cp_model.CpSolver();s2.parameters.max_time_in_seconds=60;print('alt',s2.StatusName(s2.Solve(m)))
C=A[1][1]['chronology.json'];ev=C['events'];n=len(ev)
m=cp_model.CpModel();pos={e:m.NewIntVar(0,n-1,e) for e in ev};m.AddAllDifferent(list(pos.values()))
for a,b in C['precedence']:m.Add(pos[a]<pos[b])
for gp in C['groups']:
  mem=gp['members'];m.Add(sum(pos[e] for e in mem)==gp['slot_sum'])
  m.Add(sum((k+1)*pos[e] for k,e in enumerate(sorted(mem)))==gp['weighted'])
class CB(cp_model.CpSolverSolutionCallback):
  def __init__(s):super().__init__();s.sols=[]
  def on_solution_callback(s):s.sols.append(','.join(sorted(ev,key=lambda e:s.Value(pos[e]))))
cb=CB();s=cp_model.CpSolver();s.parameters.enumerate_all_solutions=True;s.Solve(m,cb)
good=[x for x in cb.sols if zlib.crc32(x.encode())==C['order_crc32']];print(len(cb.sols),len(good))
a2=good[0];save(35,[a1,a2])
