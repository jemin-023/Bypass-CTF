from lib2 import *
import subprocess
d=obs(5,0)[0];I=d['items'];K=d['class_counts']
def half(cs):
    out=[(0,0,())]
    for c in cs:
        G=[(sum(i['mass'] for i in g),sum(i['flux'] for i in g),tuple(i['id'] for i in g)) for g in itertools.combinations([i for i in I if i['class']==c],K[c])]
        out=[(a+x,b+y,s+t) for a,b,s in out for x,y,t in G]
    return out
A={(a,b):s for a,b,s in half([0,1,3])}
C1=[','.join(sorted(A[k]+s)) for a,b,s in half([2,4]) if (k:=(d['total_mass']-a,d['total_flux']-b)) in A];print(C1)
d=obs(5,1)[0];f=lambda M:'{'+','.join('{'+','.join(str(-1 if x is None else x) for x in r)+'}' for r in M)+'}'
open('qap.c','w').write('#include <stdio.h>\nint D[11][11]=%s,P[11][11]=%s,W[11][11]=%s;'%(f(d['distance']),f(d['placement']),f(d['interaction']))+'''
int s[11],b[11],best=1<<30,cnt,lb[12];
void go(int i,int u,int c){ if(c+lb[i]>best)return;
 if(i==11){if(c<best){best=c;cnt=0;for(int k=0;k<11;k++)b[k]=s[k];}cnt++;return;}
 for(int j=0;j<11;j++)if(!(u>>j&1)&&P[i][j]>=0){int q=c+P[i][j];for(int k=0;k<i;k++)q+=W[i][k]*D[j][s[k]];s[i]=j;go(i+1,u|1<<j,q);}}
int main(){for(int i=10;i>=0;i--){int m=1<<30;for(int j=0;j<11;j++)if(P[i][j]>=0&&P[i][j]<m)m=P[i][j];lb[i]=lb[i+1]+m;}
 go(0,0,0);for(int i=0;i<11;i++)printf(i?",%d":"%d",b[i]);printf("|%d %d\\n",best,cnt);}''')
subprocess.run([r'C:\msys64\ucrt64\bin\gcc.exe','-O2','qap.c','-o','qap.exe'],check=True)
r=subprocess.run([H+'/qap.exe'],capture_output=True,text=True).stdout.split();print(r)
multi(5,C1,[r[0]])
