import json,re,hashlib,sys
h=open('p01.html').read()
J=[json.loads(x) for x in re.findall(r'<script type="application/json">(.*?)</script>',h,re.S)]
g=J[0][0]['json'];E=g['edges'];C=g['costs'];n=len(C)
adj=[set() for _ in range(n)]
for a,b in E:adj[a].add(b);adj[b].add(a)
mn=[min(c) for c in C];suf=[sum(mn[i:]) for i in range(n+1)]
best=[10**9,None];col=[-1]*n
def dfs(i,c):
  if c+suf[i]>=best[0]+ (0 if best[1] is None else 0) and best[1] is not None and c+suf[i]>best[0]:return
  if c+suf[i]>best[0]:return
  if i==n:
    if c<best[0] or (c==best[0] and col<best[1]):best[0]=c;best[1]=col[:]
    return
  for k in range(4):
    if all(col[j]!=k for j in adj[i] if j<i):
      col[i]=k;dfs(i+1,c+C[i][k]);col[i]=-1
dfs(0,0);a1='%d|%s'%(best[0],''.join(map(str,best[1])));print(a1)
o=J[1][0]['json'];T={}
for s,i,out,nx in o['probes']:T[(s,out)]=(i,nx)
s=0;r=''
for out in o['target']:i,s=T[(s,out)];r+=str(i)
print(r,hashlib.sha256(r.encode()).hexdigest()==o['answer_sha256'])
open('a01.txt','w').write(a1+'\n'+r)
