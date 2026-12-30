#include <bits/stdc++.h>
using namespace std;
int main(){int R;cin>>R;vector<string>g(R);for(auto&s:g)cin>>s;int C=g[0].size();
 int N=R*C*1024*5;vector<int>d(N,1e9);
 auto id=[&](int p,int m,int t){return (p*1024+m)*5+t%5;};
 int S=0,X=0;for(int i=0;i<R;i++)for(int j=0;j<C;j++){if(g[i][j]=='S')S=i*C+j;if(g[i][j]=='X')X=i*C+j;}
 const char*mv="DLRUW";int dr[]={1,0,0,-1,0},dc[]={0,-1,1,0,0};
 // mask: bits0-2 keys, 3-5 doors, 6-9 switches
 auto step=[&](int s,int t,int k,int&ns,int&nt){int p=s/5/1024,m=s/5%1024;
  if(k==4){nt=t+1;ns=id(p,m,nt);return true;}
  int r=p/C+dr[k],c=p%C+dc[k];if(r<0||c<0||r>=R||c>=C)return false;char h=g[r][c];if(h=='#')return false;
  nt=t+(h=='~'?3:1);int sw=m>>6;
  if(h>='a'&&h<='c')m|=1<<(h-'a');
  if(h>='A'&&h<='C'){int b=h-'A';if(!(m>>(3+b)&1)){if(!(m>>b&1))return false;m|=1<<(3+b);}}
  if(h>='1'&&h<='4')m^=1<<(6+h-'1');
  if(h=='!'&&sw!=15)return false; if(h=='%'&&(sw&5)!=5)return false; if(h=='?'&&nt%5>1)return false;
  if(h=='X'&&m!=1023)return false;
  ns=id(r*C+c,m,nt);return true;};
 vector<vector<int>>q(2000);int s0=id(S,0,0);d[s0]=0;q[0].push_back(s0);int best=-1;
 for(int t=0;t<1990&&best<0;t++)for(size_t i=0;i<q[t].size();i++){int s=q[t][i];if(d[s]!=t)continue;if(s/5/1024==X){best=t;break;}
  for(int k=0;k<5;k++){int ns,nt;if(step(s,t,k,ns,nt)&&nt<d[ns]){d[ns]=nt;q[nt].push_back(ns);}}}
 if(best<0){puts("none");return 1;}
 vector<char>good(N,0);
 for(int t=best;t>=0;t--)for(int s:q[t]){if(d[s]!=t)continue;if(s/5/1024==X){good[s]=t==best;continue;}
  for(int k=0;k<5;k++){int ns,nt;if(step(s,t,k,ns,nt)&&nt<=best&&d[ns]==nt&&good[ns]){good[s]=1;break;}}}
 string o;int s=s0,t=0;while(s/5/1024!=X){bool f=false;for(int k=0;k<5&&!f;k++){int ns,nt;if(step(s,t,k,ns,nt)&&nt<=best&&d[ns]==nt&&good[ns]){o+=mv[k];s=ns;t=nt;f=true;}}if(!f){puts("stuck");return 1;}}
 printf("%d|%s",best,o.c_str());}
