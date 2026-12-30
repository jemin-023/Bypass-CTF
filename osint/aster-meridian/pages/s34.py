from lib import *;import random
A=load(34);S=A[0][1]['schedule.json'];J=S['jobs'];Cr=S['crews'];F=S['fees'];IT=S['initial_travel'];TT=S['transfer_time'];TF=S['transfer_fee'];tc=S['travel_charge'];n=len(J)
opts=[]
for c in range(len(Cr)):
  L=[]
  for a in range(n):
    for b in range(n):
      if a==b or F[c][a] is None or F[c][b] is None:continue
      s1=max(J[a]['earliest'],Cr[c]['ready']+IT[c][a]);f1=s1+J[a]['duration']
      if f1>J[a]['latest_finish']:continue
      s2=max(J[b]['earliest'],f1+TT[a][b]);f2=s2+J[b]['duration']
      if f2>J[b]['latest_finish']:continue
      cost=F[c][a]+F[c][b]+TF[a][b]+IT[c][a]*tc
      rig=set()
      if J[a]['equipment']:rig|=set(range(s1,f1))
      if J[b]['equipment']:rig|=set(range(s2,f2))
      L.append(((J[a]['id'],J[b]['id']),cost,{a,b},rig))
  L.sort(key=lambda x:x[0]);opts.append(L)
print([len(o) for o in opts])
mins=[min(o[1] for o in L) for L in opts];suf=[sum(mins[i:]) for i in range(len(opts)+1)]
best=[10**9,None];cur=[]
def dfs(c,used,rig,cost):
  if cost+suf[c]>best[0]:return
  if c==len(opts):
    if cost<best[0] or (cost==best[0] and [x[0] for x in cur]<best[1]):best[0]=cost;best[1]=[x[0] for x in cur]
    return
  for o in opts[c]:
    if o[2]&used or o[3]&rig:continue
    cur.append(o);dfs(c+1,used|o[2],rig|o[3],cost+o[1]);cur.pop()
dfs(0,set(),set(),0)
a1='|'.join('%s:%s>%s'%(Cr[i]['id'],*best[1][i]) for i in range(len(Cr)))+'|%d'%best[0];print(a1)
o=A[1][1]['observations.json'];p=o['p'];Pr=o['probes']
def solve(rows,m):
  M=[r[:] for r in rows]
  for c in range(m):
    k=next((i for i in range(c,len(M)) if M[i][c]%p),None)
    if k is None:return None
    M[c],M[k]=M[k],M[c];iv=pow(M[c][c],-1,p);M[c]=[x*iv%p for x in M[c]]
    for i in range(len(M)):
      if i!=c and M[i][c]:f=M[i][c];M[i]=[(a-f*b)%p for a,b in zip(M[i],M[c])]
  return [M[i][m] for i in range(m)]
rows=[]
for j in range(6):
  bst=(0,)
  for _ in range(2000):
    s=solve([x+[1,y[j]] for x,y in random.sample(Pr,7)],7)
    if s is None:continue
    k=sum((sum(a*b for a,b in zip(s,x+[1]))-y[j])%p==0 for x,y in Pr)
    if k>bst[0]:bst=(k,s)
  rows.append(bst[1]);print(j,bst[0])
msg=[]
for y in o['target']:
  x=solve([rows[j][:6]+[(y[j]-rows[j][6])%p] for j in range(6)],6);msg+=x
a2=bytes(msg).rstrip(b'\0').decode();print(a2,sha(a2)==o['answer_sha256'])
save(34,[a1,a2])
