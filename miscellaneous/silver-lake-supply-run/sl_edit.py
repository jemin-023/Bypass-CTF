#Packing-list corrections
def solve(d):
  A=d['A'];B=d['B'];n,m=len(A),len(B);M=10**9+7;INF=10**9
  D=[[INF]*(m+1) for _ in range(n+1)];Cn=[[0]*(m+1) for _ in range(n+1)];D[0][0]=0;Cn[0][0]=1
  for i in range(n+1):
    for j in range(m+1):
      if i==0 and j==0:continue
      opts=[]
      if i>=1:opts.append((D[i-1][j]+3,Cn[i-1][j]))
      if j>=1:opts.append((D[i][j-1]+3,Cn[i][j-1]))
      if i>=2:opts.append((D[i-2][j]+5,Cn[i-2][j]))
      if j>=2:opts.append((D[i][j-2]+5,Cn[i][j-2]))
      if i>=1 and j>=1:opts.append((D[i-1][j-1]+(0 if A[i-1]==B[j-1] else 4),Cn[i-1][j-1]))
      if i>=2 and j>=2 and A[i-2]==B[j-1] and A[i-1]==B[j-2] and A[i-2]!=A[i-1]:opts.append((D[i-2][j-2]+2,Cn[i-2][j-2]))
      b=min(o[0] for o in opts);D[i][j]=b;Cn[i][j]=sum(c for v,c in opts if v==b)%M
  return [D[n][m],Cn[n][m]]
