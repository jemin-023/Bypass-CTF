from lib import *;import random,subprocess
A=load(15);b=A[0][1]['budgets.json'];it=b['items'];n=len(it);B=b['budgets']
src='#include <stdio.h>\nint c[%d][3]={%s},v[%d]={%s},B[3]={%s};\n'%(n,','.join('{%d,%d,%d}'%tuple(x['costs']) for x in it),n,','.join(str(x['value']) for x in it),','.join(map(str,B)))
src+=r'''
int better(unsigned a,unsigned b){ /* lexicographically smaller sorted id list */
  while(a&&b){int x=__builtin_ctz(a),y=__builtin_ctz(b); if(x!=y)return x<y; a&=a-1;b&=b-1;}
  return a==0&&b!=0? 1:0; }
int main(){int best=-1;unsigned bm=0;int n=%d;
 for(unsigned m=0;m<(1u<<n);m++){int s0=0,s1=0,s2=0,val=0;for(int i=0;i<n;i++)if(m>>i&1){s0+=c[i][0];s1+=c[i][1];s2+=c[i][2];val+=v[i];}
  if(s0>B[0]||s1>B[1]||s2>B[2])continue; if(val>best||(val==best&&better(m,bm))){best=val;bm=m;}}
 printf("%%d|",best);int f=1;for(int i=0;i<n;i++)if(bm>>i&1){printf(f?"%%d":",%%d",i);f=0;}printf("\n");}
'''%n
open('/tmp/k.c','w').write(src);subprocess.run('gcc -O2 -o /tmp/k /tmp/k.c',shell=True,check=True)
r=subprocess.run('/tmp/k',capture_output=True,text=True).stdout.strip();v,ids=r.split('|')
a1=v+'|'+','.join(it[int(i)]['id'] for i in ids.split(','));print(a1)
o=A[1][1]['observations.json'];p=o['p'];ob=o['observations']
def solve(pts):
  M=[[pow(x,k,p) for k in range(9)]+[(y-pow(x,9,p))%p] for x,y in pts]
  for c in range(9):
    k=next((i for i in range(c,9) if M[i][c]),None)
    if k is None:return None
    M[c],M[k]=M[k],M[c];iv=pow(M[c][c],-1,p);M[c]=[x*iv%p for x in M[c]]
    for i in range(9):
      if i!=c and M[i][c]:f=M[i][c];M[i]=[(a-f*b)%p for a,b in zip(M[i],M[c])]
  return [M[i][9] for i in range(9)]+[1]
best=(0,)
for _ in range(20000):
  co=solve(random.sample(ob,9))
  if co is None:continue
  k=sum(sum(c*pow(x,i,p) for i,c in enumerate(co))%p==y for x,y in ob)
  if k>best[0]:best=(k,co)
  if k>=22:break
co=best[1];print(best[0])
roots=[x for x in range(p) if sum(c*pow(x,i,p) for i,c in enumerate(co))%p==0];print(roots)
a2=','.join(map(str,roots));print(sha(a2)==o['answer_sha256'])
save(15,[a1,a2])
