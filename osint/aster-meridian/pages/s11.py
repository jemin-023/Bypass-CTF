from lib import *
A=load(11);a=A[0][1]['alignment.json'];F,S=a['first'],a['second'];Sb,De,In=a['substitution'],a['deletion'],a['insertion']
n,m=len(F),len(S);INF=10**9
D=[[INF]*(m+1) for _ in range(n+1)];D[n][m]=0
for i in range(n,-1,-1):
  for j in range(m,-1,-1):
    if i==n and j==m:continue
    b=INF
    if i<n:b=min(b,De[F[i]]+D[i+1][j])
    if j<m:b=min(b,In[S[j]]+D[i][j+1])
    if i<n and j<m:b=min(b,Sb[F[i]][S[j]]+D[i+1][j+1])
    D[i][j]=b
i=j=0;ops=''
while i<n or j<m:
  if i<n and De[F[i]]+D[i+1][j]==D[i][j]:ops+='D';i+=1
  elif j<m and In[S[j]]+D[i][j+1]==D[i][j]:ops+='I';j+=1
  else:ops+='M';i+=1;j+=1
a1='%d|%s'%(D[0][0],ops);print(a1)
o=A[1][1]['observations.json'];q={x:y for x,y,z in o['probes']};r={x:z for x,y,z in o['probes']}
qi={v:k for k,v in q.items()};p={y:r[qi[y]] for y in q};pi={v:k for k,v in p.items()}
a2=','.join(str(pi[t]) for t in o['target']);print(sha(a2)==o['answer_sha256'])
save(11,[a1,a2])
