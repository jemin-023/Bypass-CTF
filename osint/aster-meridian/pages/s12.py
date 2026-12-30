from lib import *;import itertools,random,subprocess
A=load(12);P=A[0][1]['placement.json'];n=11
D=P['distance'];C=P['placement'];I=P['interaction']
src='#include <stdio.h>\nint D[11][11]={%s},C[11][11]={%s},I[11][11]={%s};\n'%(
 ','.join('{'+','.join(map(str,r))+'}' for r in D),','.join('{'+','.join(str(-1 if v is None else v) for v in r)+'}' for r in C),','.join('{'+','.join(map(str,r))+'}' for r in I))
src+=r'''
int as[11],used[11],best=1<<30,bas[11],cnt=0;
void go(int i,int c){
  if(c>=best){ if(c==best&&i==11)cnt++; return;}
  if(i==11){best=c;cnt=1;for(int k=0;k<11;k++)bas[k]=as[k];return;}
  for(int s=0;s<11;s++){ if(used[s]||C[i][s]<0)continue;
    int a=c+C[i][s]; for(int j=0;j<i;j++)a+=I[i][j]*D[s][as[j]];
    used[s]=1;as[i]=s;go(i+1,a);used[s]=0;}
}
int main(){go(0,0);for(int k=0;k<11;k++)printf("%d%c",bas[k],k<10?',':'|');printf("%d\n",best);fprintf(stderr,"ties %d\n",cnt);}
'''
open('/tmp/q.c','w').write(src);subprocess.run('gcc -O2 -o /tmp/q /tmp/q.c',shell=True,check=True)
a1=subprocess.run('/tmp/q',capture_output=True,text=True);print(a1.stdout,a1.stderr);a1=a1.stdout.strip()
o=A[1][1]['observations.json'];p=o['p'];pr=o['probes'];INF=257
def ap(m,x):
  a,b,c,d=m
  if x==INF:return a*pow(c,-1,p)%p if c else INF
  den=(c*x+d)%p
  return (a*x+b)*pow(den,-1,p)%p if den else INF
def null3(rows):
  # rows of 4 coefficients, find nonzero null vector mod p by brute on normalization
  M=[r[:] for r in rows];piv=[];r=0
  for col in range(4):
    k=next((i for i in range(r,len(M)) if M[i][col]%p),None)
    if k is None:continue
    M[r],M[k]=M[k],M[r];iv=pow(M[r][col],-1,p);M[r]=[x*iv%p for x in M[r]]
    for i in range(len(M)):
      if i!=r and M[i][col]:f=M[i][col];M[i]=[(x-f*y)%p for x,y in zip(M[i],M[r])]
    piv.append(col);r+=1
  free=[c for c in range(4) if c not in piv]
  if len(free)!=1:return None
  v=[0]*4;v[free[0]]=1
  for i,col in enumerate(piv):v[col]=-M[i][free[0]]%p
  return v
best=(0,)
for tr in itertools.combinations(pr,3):
  rows=[[x,1,(-x*y)%p,(-y)%p] for x,y in tr if x!=INF and y!=INF]
  if len(rows)<3:continue
  m=null3(rows)
  if m is None or (m[0]*m[3]-m[1]*m[2])%p==0:continue
  k=sum(ap(m,x)==y for x,y in pr)
  if k>best[0]:best=(k,m)
print(len(pr),best);m=best[1]
inv={ap(m,x):x for x in range(258)}
a2=''.join(chr(inv[t]) for t in o['target']);print(a2,sha(a2)==o['answer_sha256'])
save(12,[a1,a2])
