from lib import *;import numpy as np
def adjacent_powers(o):
  q={x:y for x,y,z in o['probes']};r={x:z for x,y,z in o['probes']}
  qi={v:k for k,v in q.items()};p={y:r[qi[y]] for y in q};pi={v:k for k,v in p.items()}
  return ','.join(str(pi[t]) for t in o['target'])
def film(fs):
  cd=fs['card.json'];im=ppm(fs['film.ppm'])
  pro={k['nibble']:k['samples'][1] for k in cd['calibration']};pv=np.array([pro[k] for k in range(16)])
  nib=abs(im[:,:,0][:,:,None]-pv).argmin(2)
  q=np.concatenate([np.roll(nib[r],cd['row_left_shifts'][r]) for r in range(im.shape[0])])
  b=bytes(int(q[k])*16+int(q[k+1]) for k in range(0,len(q)-1,2))[:cd['size']]
  assert hashlib.sha256(b).hexdigest()==cd['archive_sha256'];return b[256:304].decode()
import random,itertools
def split_codeword(o):
  p=o['p'];ob=o['observations'];deg=9
  def solve(pts):
    M=[[pow(x,k,p) for k in range(deg)]+[(y-pow(x,deg,p))%p] for x,y in pts]
    for c in range(deg):
      k=next((i for i in range(c,deg) if M[i][c]),None)
      if k is None:return None
      M[c],M[k]=M[k],M[c];iv=pow(M[c][c],-1,p);M[c]=[x*iv%p for x in M[c]]
      for i in range(deg):
        if i!=c and M[i][c]:f=M[i][c];M[i]=[(a-f*b)%p for a,b in zip(M[i],M[c])]
    return [M[i][deg] for i in range(deg)]+[1]
  best=(0,)
  for _ in range(20000):
    co=solve(random.sample(ob,deg))
    if co is None:continue
    k=sum(sum(c*pow(x,i,p) for i,c in enumerate(co))%p==y for x,y in ob)
    if k>best[0]:best=(k,co)
    if k>=len(ob)-5:break
  co=best[1];return ','.join(str(x) for x in range(p) if sum(c*pow(x,i,p) for i,c in enumerate(co))%p==0)
def plate(cat,pl):
  S={s[0]:complex(s[1],s[2]) for s in cat};F=[complex(*f) for f in pl['fiducials']];cand=pl['possible_fiducial_ids']
  D=np.array([complex(*d) for d in pl['detected_stars']]);tol=pl['matching_tolerance']
  CA=np.array(list(S.values()));CI=list(S.keys());res=[]
  for refl in(0,1):
    cv=lambda z:z.conjugate() if refl else z
    for a,b in itertools.permutations(cand,2):
      za,zb=cv(S[a]),cv(S[b]);m=(F[1]-F[0])/(zb-za)
      if not(pl['scale_bounds'][0]*0.95<=abs(m)<=pl['scale_bounds'][1]*1.05):continue
      t=F[0]-m*za;used=[a,b];ok=True
      for f in F[2:]:
        mt=[c for c in cand if c not in used and abs(m*cv(S[c])+t-f)<=15]
        if len(mt)!=1:ok=False;break
        used.append(mt[0])
      if not ok:continue
      Z=np.array([cv(S[c]) for c in used]);Fm=np.array(F);X=np.c_[Z,np.ones(5)];m,t=np.linalg.lstsq(X,Fm,rcond=None)[0]
      if max(abs(m*Z+t-Fm))>tol or not(pl['scale_bounds'][0]<=abs(m)<=pl['scale_bounds'][1]):continue
      img=m*(CA.conjugate() if refl else CA)+t;mn=np.abs(img[:,None]-D[None,:]).min(1)
      gen=sorted(CI[i] for i in np.where(mn<=tol)[0] if CI[i] not in used)
      if len(gen)==pl['genuine_stars']:res.append(','.join(gen)+'|'+','.join(sorted(used)))
  assert len(set(res))==1,set(res);return res[0]
import subprocess
from collections import Counter
def qap(P):
  D=P['distance'];C=P['placement'];I=P['interaction'];n=len(C)
  src='#include <stdio.h>\n#define N %d\nint D[N][N]={%s},C[N][N]={%s},I[N][N]={%s};\n'%(n,
   ','.join('{'+','.join(map(str,r))+'}' for r in D),','.join('{'+','.join(str(-1 if v is None else v) for v in r)+'}' for r in C),','.join('{'+','.join(map(str,r))+'}' for r in I))
  src+=r'''
int as[N],used[N],best=1<<30,bas[N];
void go(int i,int c){ if(c>=best)return; if(i==N){best=c;for(int k=0;k<N;k++)bas[k]=as[k];return;}
  for(int s=0;s<N;s++){ if(used[s]||C[i][s]<0)continue; int a=c+C[i][s]; for(int j=0;j<i;j++)a+=I[i][j]*D[s][as[j]];
    used[s]=1;as[i]=s;go(i+1,a);used[s]=0;}}
int main(){go(0,0);for(int k=0;k<N;k++)printf("%d%c",bas[k],k<N-1?',':'|');printf("%d\n",best);}
'''
  open('/tmp/q.c','w').write(src);subprocess.run('gcc -O2 -o /tmp/q /tmp/q.c',shell=True,check=True)
  return subprocess.run('/tmp/q',capture_output=True,text=True).stdout.strip()
def mixed_radix(o):
  B=o['bases']
  def digits(v):
    d=[]
    for b in B:d.append(v%b);v//=b
    return d
  perm=[Counter(k for v,e in o['probes'] for k,dv in enumerate(digits(v)) if dv==e[j]).most_common(1)[0][0] for j in range(len(B))]
  d=[0]*len(B)
  for j in range(len(B)):d[perm[j]]=o['target'][j]
  v=0
  for k in reversed(range(len(B))):v=v*B[k]+d[k]
  return str(v)
from fractions import Fraction as Fr
import math
from collections import defaultdict
def quad_clocks(o):
  P=defaultdict(list)
  for ch,u,l in o['tie_points']:P[ch].append((u,l))
  fit={}
  for ch,pts in P.items():
    best=(0,)
    for _ in range(600):
      (x1,y1),(x2,y2),(x3,y3)=random.sample(pts,3)
      if len({x1,x2,x3})<3:continue
      a=Fr(y1,(x1-x2)*(x1-x3))+Fr(y2,(x2-x1)*(x2-x3))+Fr(y3,(x3-x1)*(x3-x2));b=Fr(y2-y1,x2-x1)-a*(x1+x2);cc=y1-a*x1*x1-b*x1
      if a<=0 or a.denominator!=1 or b.denominator!=1 or cc.denominator!=1:continue
      n=sum(a*x*x+b*x+cc==y for x,y in pts)
      if n>best[0]:best=(n,int(a),int(b),int(cc))
    fit[ch]=best[1:]
  r=[]
  for ch,l in o['targets']:
    a,b,cc=fit[ch];D=b*b-4*a*(cc-l);s=math.isqrt(D)
    sol=[u for u in ((-b+s)//(2*a),(-b-s)//(2*a)) if 0<=u<100000 and a*u*u+b*u+cc==l];r.append(sol[0])
  return ','.join(map(str,r))
def mosaic(fs):
  card=fs['mural-card.json'];th=card['threshold'];N=card['size']
  T={n[6:-4]:ppm(b) for n,b in fs.items() if n.endswith('.ppm')}
  edges=lambda im:[im[0,1:-1],im[1:-1,-1],im[-1,1:-1][::-1],im[1:-1,0][::-1]]
  O={(i,k):edges(np.rot90(im,-k)) for i,im in T.items() for k in range(4)}
  dark=lambda e:(e<=6).all();d=lambda e1,e2:abs(e1-e2[::-1]).sum()
  grid=[None]*(N*N);used=set();sols=[]
  def ok(p,i,k):
    r,c=divmod(p,N);e=O[i,k]
    for s,b in ((0,r==0),(1,c==N-1),(2,r==N-1),(3,c==0)):
      if dark(e[s])!=b:return False
    if c and d(O[grid[p-1]][1],e[3])>th:return False
    if r and d(O[grid[p-N]][2],e[0])>th:return False
    return True
  def bt(p):
    if p==N*N:sols.append(grid[:]);return
    for i in ([card['anchor']] if p==0 else T):
      if i in used:continue
      for k in range(4):
        if ok(p,i,k):grid[p]=(i,k);used.add(i);bt(p+1);used.discard(i);grid[p]=None
  bt(0);assert len(sols)==1,len(sols);return ','.join('%s:%d'%x for x in sols[0])
import zlib
def overlap(o):
  S={}
  for st,r,f in o['records']:
    for j in range(16):S[(st+j)%101]=f[(j-r)%16]
  return ','.join(str(S[i]) for i in o['indices'])
def stripes(fs):
  p=257;G=defaultdict(list)
  for nme,b in fs.items():
    if nme.endswith('.bin'):G[b[:10]].append((nme.split('/')[-1][:-4],b[10],[int.from_bytes(b[11+2*i:13+2*i],'big') for i in range(20)]))
  def interp(pts):
    n=len(pts);co=[0]*n
    for i,(xi,yi) in enumerate(pts):
      num=[1];den=1
      for j,(xj,_) in enumerate(pts):
        if j!=i:num=[(a-xj*b)%p for a,b in zip([0]+num,num+[0])];den=den*(xi-xj)%p
      f=yi*pow(den,-1,p)%p;co=[(c+f*nn)%p for c,nn in zip(co,num)]
    return co
  ev=lambda co,x:sum(c*pow(x,k,p) for k,c in enumerate(co))%p
  bad=[];chunks={}
  for tag,sh in G.items():
    for ex in itertools.combinations(range(len(sh)),2):
      good=[s for k,s in enumerate(sh) if k not in ex];ok=True;cols=[]
      for c in range(20):
        co=interp([(s[1],s[2][c]) for s in good[:8]])
        if any(ev(co,s[1])!=s[2][c] for s in good[8:]):ok=False;break
        cols.append(co)
      if ok:break
    bad+=[sh[k][0] for k in ex]
    raw=bytes(cols[c][r] for r in range(8) for c in range(20));idx,ln=raw[0],raw[1]
    assert int.from_bytes(raw[2+ln:6+ln],'big')==zlib.crc32(raw[:2+ln]);chunks[idx]=raw[2:2+ln].decode()
  return ''.join(chunks[i] for i in sorted(chunks))+'|'+','.join(sorted(bad))
def stable(P):
  L,R,C=P['left_preferences'],P['right_preferences'],P['costs'];n=len(L)
  rl=[[0]*n for _ in range(n)];rr=[[0]*n for _ in range(n)]
  for i in range(n):
    for k,j in enumerate(L[i]):rl[i][j]=k
    for k,j in enumerate(R[i]):rr[i][j]=k
  best=None
  for pm in itertools.permutations(range(n)):
    inv=[0]*n
    for i,j in enumerate(pm):inv[j]=i
    st=True
    for i in range(n):
      for j in L[i][:rl[i][pm[i]]]:
        if rr[j][i]<rr[j][inv[j]]:st=False;break
      if not st:break
    if st:
      c=sum(C[i][pm[i]] for i in range(n))
      if best is None or (c,pm)<best:best=(c,pm)
  return '%d|%s'%(best[0],','.join(map(str,best[1])))
def trajectory(T):
  x0,y0=T['anchored_position'];F=T['frames'];pts=[set(map(tuple,f['points'])) for f in F];sols=[]
  vb=T['velocity_bounds'];ab=T['acceleration_bounds']
  pos=lambda x0,v,a,t:x0+v*t+a*t*(t-1)//2
  for vx in range(vb[0],vb[1]+1):
    for ax in range(ab[0],ab[1]+1):
      if not all(any(p[0]==pos(x0,vx,ax,f['tick']) for p in s) for f,s in zip(F,pts)):continue
      for vy in range(vb[0],vb[1]+1):
        for ay in range(ab[0],ab[1]+1):
          if all((pos(x0,vx,ax,f['tick']),pos(y0,vy,ay,f['tick'])) in s for f,s in zip(F,pts)):sols.append((vx,vy,ax,ay))
  assert len(sols)==1,sols;vx,vy,ax,ay=sols[0]
  return '%d,%d,%d,%d,%d,%d|'%(x0,y0,vx,vy,ax,ay)+';'.join('%d,%d'%(pos(x0,vx,ax,f['tick']),pos(y0,vy,ay,f['tick'])) for f in F)
import base64
def reorder_b32(fs):
  cd=fs['card.json'];mp={}
  for e in cd['examples']:
    for a,b in zip(base64.b32encode(bytes.fromhex(e['raw'])).decode().rstrip('='),e['encoded']):mp[b]=a
  recs={r['order']:r['content'] for r in fs['records.json'] if zlib.crc32(r['content'].encode())==r['crc32']}
  s=''.join(mp[c] for i in sorted(recs) for c in recs[i]);s+='='*(-len(s)%8)
  data=base64.b32decode(s)[:cd['size']];assert hashlib.sha256(data).hexdigest()==cd['archive_sha256'];return data[256:304].decode()
def _ed(a,b):
  pr=list(range(len(b)+1))
  for i,x in enumerate(a,1):
    cu=[i]
    for j,y in enumerate(b,1):cu.append(min(pr[j]+1,cu[-1]+1,pr[j-1]+(x!=y)))
    pr=cu
  return pr[-1]
def inscriptions(I):
  al=I['alphabet'];Ln=I['original_length'];res={}
  for r in I['records']:
    cand=set()
    for cp in r['copies']:
      if len(cp)!=Ln+1:continue
      for d in range(len(cp)):
        base=cp[:d]+cp[d+1:]
        for i in range(Ln):
          for ch in al:
            s=base[:i]+ch+base[i+1:]
            if zlib.crc32(s.encode())==r['crc32']:cand.add(s)
      if cand:break
    good=[s for s in cand if all(_ed(s,cp)<=2 for cp in r['copies'])];assert len(good)==1;res[r['index']]=good[0]
  return ''.join(res[i] for i in sorted(res))
def polyform(F):
  W,H=F['width'],F['height'];holes={tuple(h) for h in F['holes']}
  cells={(x,y) for y in range(H) for x in range(W) if (x,y) not in holes}
  def orients(sh):
    res=set()
    for f in(0,1):
      s=[(-x,y) if f else (x,y) for x,y in sh]
      for _ in range(4):
        s=[(y,-x) for x,y in s];mx=min(x for x,_ in s);my=min(y for _,y in s);res.add(tuple(sorted((x-mx,y-my) for x,y in s)))
    return res
  pl={}
  for pid,sh in F['pieces'].items():
    ax=tuple(F['anchors'][pid]);pl[pid]=[]
    for o in orients(sh):
      for dx in range(W):
        for dy in range(H):
          c=[(x+dx,y+dy) for x,y in o]
          if all(q in cells for q in c) and ax in c:pl[pid].append(frozenset(c))
  sol=[];asg={}
  def bt(cov):
    if len(sol)>1:return
    rem=[p for p in pl if p not in asg]
    if not rem:
      if len(cov)==len(cells):sol.append(dict(asg))
      return
    p=min(rem,key=lambda p:sum(1 for c in pl[p] if not c&cov))
    for c in pl[p]:
      if not c&cov:asg[p]=c;bt(cov|c);del asg[p]
  bt(frozenset());assert len(sol)==1
  return '|'.join(p+':'+','.join('%d.%d'%(x,y) for x,y in sorted(sol[0][p],key=lambda q:(q[1],q[0]))) for p in sorted(sol[0]))
def alignment(a):
  F,S=a['first'],a['second'];Sb,De,In=a['substitution'],a['deletion'],a['insertion'];n,m=len(F),len(S);INF=10**9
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
  return '%d|%s'%(D[0][0],ops)
def dendrite(E):
  Lv=E['leaves'];c=defaultdict(Counter)
  for a,b,v in E['replicates']:c[tuple(sorted((a,b)))][v]+=1
  D={k:v.most_common(1)[0][0] for k,v in c.items()};par={l:l for l in Lv};mem={l:{l} for l in Lv};out=[]
  def f(x):
    while par[x]!=x:x=par[x]
    return x
  for (a,b),h in sorted(D.items(),key=lambda x:x[1]):
    ra,rb=f(a),f(b)
    if ra!=rb:par[rb]=ra;mem[ra]|=mem[rb];out.append((h,sorted(mem[ra])))
  assert len(out)==len(Lv)-1 and len({h for h,_ in out})==len(out)
  return ';'.join('%d:%s'%(h,','.join(m)) for h,m in out)
def knap3(b):
  it=b['items'];n=len(it);B=b['budgets']
  src='#include <stdio.h>\nint c[%d][3]={%s},v[%d]={%s},B[3]={%s};\n'%(n,','.join('{%d,%d,%d}'%tuple(x['costs']) for x in it),n,','.join(str(x['value']) for x in it),','.join(map(str,B)))
  src+=r'''int better(unsigned a,unsigned b){while(a&&b){int x=__builtin_ctz(a),y=__builtin_ctz(b);if(x!=y)return x<y;a&=a-1;b&=b-1;}return a==0&&b!=0;}
int main(){int best=-1;unsigned bm=0;int n=%d;for(unsigned m=0;m<(1u<<n);m++){int s0=0,s1=0,s2=0,val=0;for(int i=0;i<n;i++)if(m>>i&1){s0+=c[i][0];s1+=c[i][1];s2+=c[i][2];val+=v[i];}
if(s0>B[0]||s1>B[1]||s2>B[2])continue;if(val>best||(val==best&&better(m,bm))){best=val;bm=m;}}printf("%%d|",best);int f=1;for(int i=0;i<n;i++)if(bm>>i&1){printf(f?"%%d":",%%d",i);f=0;}printf("\n");}
'''%n
  open('/tmp/k.c','w').write(src);subprocess.run('gcc -O2 -o /tmp/k /tmp/k.c',shell=True,check=True)
  v,ids=subprocess.run('/tmp/k',capture_output=True,text=True).stdout.strip().split('|')
  return v+'|'+','.join(it[int(i)]['id'] for i in ids.split(','))
def erased(fs):
  cd=fs['card.json'];bb=cd['block_bytes'];stripes=defaultdict(dict)
  for n,b in fs.items():
    if not n.endswith('.bin'):continue
    for hl in(3,4):
      if zlib.crc32(b[:hl+bb])==int.from_bytes(b[hl+bb:hl+bb+4],'big'):
        stripes[int.from_bytes(b[:2],'big')][int.from_bytes(b[2:hl],'big')]=b[hl:hl+bb];break
  data=b''
  for s in sorted(stripes):
    L=stripes[s];miss=[l for l in range(cd['data_lanes']+1) if l not in L]
    for m in miss:
      x=bytearray(bb)
      for blk in L.values():x=bytearray(a^c for a,c in zip(x,blk))
      L[m]=bytes(x)
    data+=b''.join(L[l] for l in range(cd['data_lanes']))
  data=data[:cd['size']];assert hashlib.sha256(data).hexdigest()==cd['archive_sha256'];return data[256:304].decode()
def phase_mesh(M):
  p=M['modulus'];N=M['nodes'];ix={n:i for i,n in enumerate(N)};n=len(N);d={}
  for r in M['readings']:
    a,b=ix[r['a']],ix[r['b']];d[(a,b)]=r['delta'];d[(b,a)]=(-r['delta'])%p
  an=ix[M['anchor'][0]];ph=[None]*n;ph[an]=M['anchor'][1]
  for v in range(n):
    if v!=an:
      c=Counter((d[(an,w)]+d[(w,v)])%p for w in range(n) if w not in(an,v));c[d[(an,v)]]+=1;ph[v]=(ph[an]+c.most_common(1)[0][0])%p
  for it in range(3):
    ph=[ph[v] if v==an else Counter((ph[u]+d[(u,v)])%p for u in range(n) if u!=v).most_common(1)[0][0] for v in range(n)]
  bad=sorted(r['id'] for r in M['readings'] if (ph[ix[r['b']]]-ph[ix[r['a']]])%p!=r['delta'])
  return ','.join(map(str,ph))+'|'+','.join(bad)
def subset(o):
  w=o['weights'];n=len(w);h=n//2;K=15
  def half(off,cnt):
    d=[]
    for m in range(1<<cnt):
      s=c=k=0
      for i in range(cnt):
        if m>>i&1:s+=w[off+i];c+=(off+i+1)**3;k+=1
      d.append((k,c,s,m))
    return d
  R={}
  for k,c,s,m in half(h,n-h):R.setdefault((k,c,s),[]).append(m)
  sols=[m|m2<<h for k,c,s,m in half(0,h) for m2 in R.get((K-k,o['check']-c,o['sum']-s),[])]
  assert len(sols)==1;return ','.join(str(i) for i in range(n) if sols[0]>>i&1)
def diffstream(fs):
  cd=fs['card.json'];fr=[]
  for n,b in fs.items():
    if not n.endswith('.dat'):continue
    pos=0
    while pos+12<=len(b):
      seq=int.from_bytes(b[pos:pos+2],'big');par=int.from_bytes(b[pos+2:pos+6],'big');ln=int.from_bytes(b[pos+6:pos+8],'big');crc=int.from_bytes(b[pos+8:pos+12],'big')
      pay=b[pos+12:pos+12+ln];key=(par^seq*41)&255;out=[];prev=0
      for c in pay:v=c^prev^key;out.append(v);prev=v
      out=bytes(out)
      if len(pay)==ln and zlib.crc32(out)==crc:fr.append((seq,par,crc,out))
      pos+=12+ln if len(pay)==ln else len(b)
  res=[]
  def dfs(s,par,acc):
    if par==cd['terminal_crc'] and hashlib.sha256(acc[:cd['size']]).hexdigest()==cd['archive_sha256']:res.append(acc)
    for f in fr:
      if f[0]==s and f[1]==par:dfs(s+1,f[2],acc+f[3])
  dfs(0,0,b'');assert res;return res[0][256:304].decode()
def severance(P):
  n=P['vertices'];best=None
  for comb in itertools.combinations(range(1,n),P['left_size']-1):
    L=set((0,)+comb)
    if any(sum(v in L for v in q['vertices'])!=q['left_count'] for q in P['quotas']):continue
    cost=sum(w for a,b,w in P['edges'] if (a in L)!=(b in L))
    if best is None or cost<best[0]:best=(cost,sorted(L))
  return '%d|%s'%(best[0],','.join(map(str,best[1])))
def viterbi(au):
  tc,ec,obs=au['transition_cost'],au['emission_cost'],au['observations'];S=len(au['states']);n=len(obs);INF=10**9
  D=[[INF]*S for _ in range(n)]
  for j in range(S):D[n-1][j]=0 if j==au['terminal'] else INF
  for t in range(n-2,-1,-1):
    for j in range(S):D[t][j]=min(tc[j][k]+ec[k][obs[t+1]]+D[t+1][k] for k in range(S))
  tot=min(tc[au['start']][j]+ec[j][obs[0]]+D[0][j] for j in range(S));path=[];prev=au['start'];rem=tot
  for t in range(n):
    for j in range(S):
      if tc[prev][j]+ec[j][obs[t]]+D[t][j]==rem:path.append(j);rem-=tc[prev][j]+ec[j][obs[t]];prev=j;break
  return '%d|%s'%(tot,''.join(au['states'][j] for j in path))
def roots(o):
  P=o['p'];co=o['coefficients'];r=[]
  for x in range(P):
    v=0
    for c in reversed(co):v=(v*x+c)%P
    if v==0:r.append(x)
  return ','.join(map(str,r))
def circconv(o):
  p=o['p'];n=len(o['probes'][0][0])
  def solve(M,rhs):
    M=[r[:]+[v] for r,v in zip(M,rhs)]
    for c in range(n):
      k=next((i for i in range(c,n) if M[i][c]%p),None)
      if k is None:return None
      M[c],M[k]=M[k],M[c];iv=pow(M[c][c],-1,p);M[c]=[x*iv%p for x in M[c]]
      for i in range(n):
        if i!=c and M[i][c]:f=M[i][c];M[i]=[(a-f*b)%p for a,b in zip(M[i],M[c])]
    return tuple(M[i][n] for i in range(n))
  ks=Counter(solve([[x[(i-j)%n] for j in range(n)] for i in range(n)],y) for x,y in o['probes'])
  k=ks.most_common(1)[0][0];msg=b''
  for y in o['target']:msg+=bytes(solve([[k[(i-j)%n] for j in range(n)] for i in range(n)],y))
  return msg.rstrip(b'\0').decode()
def _gauss(rows,m,p=None):
  M=[r[:] for r in rows]
  for c in range(m):
    k=next((i for i in range(c,len(M)) if (M[i][c]%p if p else M[i][c]!=0)),None)
    if k is None:return None
    M[c],M[k]=M[k],M[c]
    if p:iv=pow(M[c][c],-1,p);M[c]=[x*iv%p for x in M[c]]
    else:M[c]=[x/M[c][c] for x in M[c]]
    for i in range(len(M)):
      if i!=c and (M[i][c]%p if p else M[i][c]!=0):
        f=M[i][c];M[i]=[((a-f*b)%p if p else a-f*b) for a,b in zip(M[i],M[c])]
  return [M[i][m] for i in range(m)]
def projective(o):
  p=o['p'];pr=o['probes'];INF=257
  def ap(m,x):
    a,b,c,d=m
    if x==INF:return a*pow(c,-1,p)%p if c else INF
    den=(c*x+d)%p
    return (a*x+b)*pow(den,-1,p)%p if den else INF
  best=(0,)
  for tr in itertools.combinations(pr,3):
    if any(INF in t for t in tr):continue
    for d in (1,):
      # set d=1: a x + b - c x y = y
      m=_gauss([[x,1,(-x*y)%p,y%p] for x,y in tr],3,p)
      if m is None:continue
      m=m+[1]
      if (m[0]*m[3]-m[1]*m[2])%p==0:continue
      k=sum(ap(m,x)==y for x,y in pr)
      if k>best[0]:best=(k,m)
  m=best[1];inv={ap(m,x):x for x in range(258)}
  return ''.join(chr(inv[t]) for t in o['target'])
def homography(o):
  ctl=[(x,y,Fr(u),Fr(v)) for x,y,u,v in o['control']]
  app=lambda h,x,y:((h[0]*x+h[1]*y+h[2])/(h[6]*x+h[7]*y+101),(h[3]*x+h[4]*y+h[5])/(h[6]*x+h[7]*y+101)) if h[6]*x+h[7]*y+101!=0 else None
  best=(0,)
  for _ in range(500):
    rw=[[Fr(v) for v in r] for x,y,u,v in random.sample(ctl,4) for r in ([x,y,1,0,0,0,-u*x,-u*y,101*u],[0,0,0,x,y,1,-v*x,-v*y,101*v])]
    h=_gauss(rw,8)
    if h is None:continue
    k=sum(app(h,x,y)==(u,v) for x,y,u,v in ctl)
    if k>best[0]:best=(k,h)
  h=best[1];ph=(Fr(o['photograph'][0]),Fr(o['photograph'][1]))
  m=[(x,y) for x in range(1,12) for y in range(1,12) if app(h,x,y)==ph];return '%d,%d'%m[0]
from ortools.sat.python import cp_model
def causal(C):
  ev=C['events'];n=len(ev);m=cp_model.CpModel();pos={e:m.NewIntVar(0,n-1,e) for e in ev};m.AddAllDifferent(list(pos.values()))
  for a,b in C['precedence']:m.Add(pos[a]<pos[b])
  for gp in C['groups']:
    mem=gp['members'];m.Add(sum(pos[e] for e in mem)==gp['slot_sum']);m.Add(sum((k+1)*pos[e] for k,e in enumerate(sorted(mem)))==gp['weighted'])
  class CB(cp_model.CpSolverSolutionCallback):
    def __init__(s):super().__init__();s.sols=[]
    def on_solution_callback(s):s.sols.append(','.join(sorted(ev,key=lambda e:s.Value(pos[e]))))
  cb=CB();s=cp_model.CpSolver();s.parameters.enumerate_all_solutions=True;s.Solve(m,cb)
  g=[x for x in cb.sols if zlib.crc32(x.encode())==C['order_crc32']];assert len(g)==1;return g[0]
def residue(o):
  res=[]
  for p,s,pr,a,b,q,c in o['rows']:
    ok=[v for v in range(p) if (v*v-s*v+pr)%p==0 and (a*v*v+b*v)%p==q and (v**3+3*v+5)%p==c];res.append((p,ok[0]))
  P=math.prod(p for p,_ in res);return str(sum(v*(P//p)*pow(P//p,-1,p) for p,v in res)%P)
def datum2d(cp,sv):
  SP=[(perm,sg) for perm in itertools.permutations(range(2)) for sg in itertools.product((1,-1),repeat=2)];T={}
  for f in sorted({t['frame'] for t in cp['ties']}):
    ts=[t for t in cp['ties'] if t['frame']==f];best=(0,)
    for s in cp['scales']:
      for sp in SP:
        off,n=Counter(tuple(t['global'][i]-s*sp[1][i]*t['local'][sp[0][i]] for i in range(2)) for t in ts).most_common(1)[0]
        if n>best[0]:best=(n,(s,sp,off))
    T[f]=best[1]
  app=lambda T,v:tuple(T[0]*T[1][1][i]*v[T[1][0][i]]+T[2][i] for i in range(2))
  bad=sorted(t['id'] for t in cp['ties'] if app(T[t['frame']],t['local'])!=tuple(t['global']))
  St=[(s['id'],app(T[s['frame']],s['local']),s['square_range']) for s in sv['stations']]
  def tri(S):
    (_,g0,r0)=S[0];(a,b,e),(c,d,f)=[[2*(g[k]-g0[k]) for k in range(2)]+[(g[0]**2+g[1]**2-r)-(g0[0]**2+g0[1]**2-r0)] for _,g,r in S[1:]];det=a*d-b*c
    if det==0:return None
    x=Fr(e*d-b*f,det);y=Fr(a*f-e*c,det);return (int(x),int(y)) if x.denominator==1 and y.denominator==1 else None
  cand=Counter()
  for _ in range(5000):
    B=tri(random.sample(St,3))
    if B:cand[B]+=1
  res=[(sum((g[0]-B[0])**2+(g[1]-B[1])**2==r for _,g,r in St),B) for B in cand]
  B=[b for n,b in res if n==19 and all(abs(v)<=2048 for v in b)];assert len(B)==1;B=B[0]
  badr=sorted(i for i,g,r in St if (g[0]-B[0])**2+(g[1]-B[1])**2!=r)
  return '%d,%d|%s|%s'%(*B,','.join(bad),','.join(badr))
def parities(pc):
  W=pc['width'];N=W*W;kn={int(k):v for k,v in pc['known'].items()};unk=[i for i in range(N) if i not in kn];ix={c:k for k,c in enumerate(unk)};piv={}
  for pr in pc['parities']:
    m=0;r=pr['parity']
    for c in pr['cells']:
      if c in kn:r^=kn[c]
      else:m|=1<<ix[c]
    for b in sorted(piv,reverse=True):
      if m>>b&1:m^=piv[b][0];r^=piv[b][1]
    if m:
      b=m.bit_length()-1
      for k in list(piv):
        if piv[k][0]>>b&1:piv[k]=(piv[k][0]^m,piv[k][1]^r)
      piv[b]=(m,r)
  assert len(piv)==len(unk);val=dict(kn)
  for b,(m,r) in piv.items():val[unk[b]]=r
  s=''.join(str(val[i]) for i in range(N));assert zlib.crc32(s.encode())==pc['checksum'];return s
def cargo(cg):
  w=cg['weights'];C=cg['capacity'];n=len(w);inc={tuple(sorted(x)) for x in cg['incompatibilities']}
  def subsets(rem):
    rem=sorted(rem);first=rem[0];rest=rem[1:]
    def gen(cur,load,start):
      yield cur
      for k in range(start,len(rest)):
        i=rest[k]
        if load+w[i]<=C and all((min(i,j),max(i,j)) not in inc for j in cur):yield from gen(cur+[i],load+w[i],k+1)
    yield from gen([first],w[first],0)
  def feas(rem,k):
    if not rem:return []
    if k==0 or sum(w[i] for i in rem)>k*C:return None
    for s in subsets(rem):
      r=feas(rem-set(s),k-1)
      if r is not None:return [s]+r
    return None
  for k in range(1,n+1):
    r=feas(set(range(n)),k)
    if r is not None:return '%d|%s'%(k,';'.join(','.join(map(str,c)) for c in r))
def serpentine(o):
  grid={}
  for y,px,mv in o['rows']:
    m=mv^17;row=[x^m for x in px]
    if y%2==1:row=row[::-1]
    grid[y]=row
  flat=[v for y in sorted(grid) for v in grid[y]];return ''.join(o['alphabet'][flat[i]] for i in o['indices'])
from functools import lru_cache
import sys;sys.setrecursionlimit(10000)
def lanes(fs):
  cd=fs['card.json'];W=cd['width'];cal=[(bytes.fromhex(a),bytes.fromhex(b)) for a,b in cd['calibration']];pm=[];mk=[]
  for j in range(W):(i,m),_=Counter((i,e[j]^o[i]) for o,e in cal for i in range(W)).most_common(1)[0];pm.append(i);mk.append(m)
  L=[fs['lanes/%d.bin'%j] for j in range(W)];out=bytearray()
  for w in range(len(L[0])):
    word=[0]*W
    for j in range(W):word[pm[j]]=L[j][w]^mk[j]
    out+=bytes(word)
  out=bytes(out[:cd['size']]);assert hashlib.sha256(out).hexdigest()==cd['archive_sha256'];return out[256:304].decode()
def route(net,gate,ordered=False):
  nodes=net['nodes'];ix={n:i for i,n in enumerate(nodes)};last=len(nodes)-1;out={}
  for e in net['edges']:out.setdefault(ix[e[1]],[]).append(e)
  c1,c2=ix[net['checkpoints'][0]],ix[net['checkpoints'][1]]
  @lru_cache(None)
  def best(v,t,en,rk,cp,vs,mask,lc):
    if v==last:return (0,t,(),'') if cp==3 and vs==2 and mask==15 else None
    res=None
    for e in out.get(v,[]):
      eid,_,dst,toll,dur,ene,risk,col=e[:8];p,a,s=gate(e);d=t
      while (d-a)%p>=s:d+=1
      arr=d+dur;ne=en+ene;nr=rk+risk
      if arr>net['deadline'] or ne>net['energy'] or nr>net['risk']:continue
      w=ix[dst]
      if ordered and w==c2 and not cp&1:continue
      ncp=cp|(1 if w==c1 else 0)|(2 if w==c2 else 0);fee=net['change_fee'] if lc>=0 and lc!=col else 0
      for use in ((0,1) if vs==1 and col==net['permit_color'] else (0,)):
        tl=max(0,toll-net['permit_discount']) if use else toll;nvs=2 if use else vs
        if w==c1 and nvs==0:nvs=1
        sub=best(w,arr,ne,nr,ncp,nvs,mask|1<<col,col)
        if sub is None:continue
        cand=(tl+fee+sub[0],sub[1],(w,)+sub[2],eid if use else sub[3])
        if res is None or cand<res:res=cand
    return res
  r=best(0,0,0,0,(1 if 0==c1 else 0)|(2 if 0==c2 else 0),1 if 0==c1 else 0,0,-1)
  return '>'.join(nodes[i] for i in (0,)+r[2])+'|%s|%d|%d'%(r[3],r[0],r[1])
def blackout(G,net):
  sched={}
  for g in G['gates']:
    b=sorted((sum(((t-a)%p<s)!=bool(v) for t,v in g['observations']),p,a,s) for p in range(G['period_range'][0],G['period_range'][1]+1) for a in range(p) for s in range(1,p))
    assert b[0][0]<=g['faults'] and b[1][0]>b[0][0];sched[g['gate']]=b[0][1:]
  return ';'.join('%s:%d,%d,%d'%(g,*sched[g]) for g in sorted(sched))+'|'+route(net,lambda e:sched[e[8]])
def bitplanes(fs):
  cd=fs['card.json'];pl={}
  for k in range(8):
    b=fs['planes/%d.rle'%k];bits=[]
    for i in range(0,len(b),5):bits+=[b[i]]*int.from_bytes(b[i+1:i+5],'little')
    pl[k]=bits
  perm=[];mask=0
  for j in range(8):
    bst=max((sum(((x>>i)^(y>>j)^m)&1==0 for x,y in cd['samples']),i,m) for i in range(8) for m in(0,1));perm.append(bst[1]);mask|=bst[2]<<j
  out=bytes(sum((pl[j][t]^(mask>>j&1))<<perm[j] for j in range(8)) for t in range(cd['size']))
  assert hashlib.sha256(out).hexdigest()==cd['archive_sha256'];return out[256:304].decode()
def projection(P):
  W,H=P['width'],P['height'];Ms=P['measurements'];m=cp_model.CpModel();x=[m.NewIntVar(0,P['max_cell'],'') for i in range(W*H)]
  for r in range(H):m.Add(sum(x[r*W+c] for c in range(W))==P['row_totals'][r])
  for c in range(W):m.Add(sum(x[r*W+c] for r in range(H))==P['column_totals'][c])
  ok=[m.NewBoolVar('') for _ in Ms]
  for o,mm in zip(ok,Ms):m.Add(sum(a*v for a,v in zip(mm['mask'],x))==mm['reading']).OnlyEnforceIf(o)
  m.Add(sum(ok)>=len(Ms)-P['faults']);s=cp_model.CpSolver();s.parameters.max_time_in_seconds=120;s.Solve(m)
  g=[s.Value(v) for v in x];bad=sorted(Ms[i]['id'] for i,o in enumerate(ok) if not s.Value(o))
  return ''.join(map(str,g))+'|'+','.join(bad)
def scans(cl):
  Ga=cl['global'];out=[]
  for sc in sorted(cl['scans'],key=lambda s:s['id']):
    bt=(0,)
    for perm in itertools.permutations(range(3)):
      for sg in itertools.product((1,-1),repeat=3):
        c=Counter()
        for l in sc['points']:
          r=[sg[i]*l[perm[i]] for i in range(3)]
          for g in Ga:c[(g[0]-r[0],g[1]-r[1],g[2]-r[2])]+=1
        t,n=c.most_common(1)[0]
        if n>bt[0]:bt=(n,perm,sg,t)
    n,perm,sg,t=bt;out.append('%s:%s'%(sc['id'],','.join(map(str,list(perm)+list(sg)+list(t)))))
  return ';'.join(out)
def cages(cg):
  N=cg['size'];m=cp_model.CpModel();g=[m.NewIntVar(1,N,'') for i in range(N*N)]
  for r in range(N):m.AddAllDifferent(g[r*N:(r+1)*N]);m.AddAllDifferent([g[c*N+r] for c in range(N)])
  for c in cg['cages']:m.Add(sum(g[i] for i in c['cells'])==c['sum'])
  for i,v in cg['givens']:m.Add(g[i]==v)
  s=cp_model.CpSolver();s.parameters.max_time_in_seconds=60;s.Solve(m);return ''.join(str(s.Value(v)) for v in g)
def genome(s,br):
  L=s['length'];rc=lambda x:x[::-1].translate(str.maketrans('ACGT','TGCA'));can=lambda x:min(x,rc(x))
  cnt=Counter(can(r) for r in s['reads']);d=s['nominal_depth']
  mult={x:round(c/d) for x,c in cnt.items() if round(c/d)>0};assert sum(mult.values())==L
  E_=Counter()
  for x,m in mult.items():E_[x]+=m;E_[rc(x)]+=m
  out=defaultdict(list)
  for e in E_:out[e[:-1]].append(e)
  seen=set();st=[s['anchor']]
  while st:
    e=st.pop()
    if e in seen:continue
    seen.add(e);st+=out[e[1:]]
  M={e:E_[e] for e in seen};outn=defaultdict(list);inl=defaultdict(list)
  for e in M:outn[e[:-1]].append(e);inl[e[1:]].append(e)
  simple=lambda v:len(outn[v])==1 and len(inl[v])==1;uni=[];used=set()
  for e in M:
    if e in used:continue
    st_=e
    while simple(st_[:-1]) and M[inl[st_[:-1]][0]]==M[st_] and inl[st_[:-1]][0]!=e:st_=inl[st_[:-1]][0]
    path=[st_];used.add(st_)
    while simple(path[-1][1:]) and M[outn[path[-1][1:]][0]]==M[path[-1]] and outn[path[-1][1:]][0] not in used:path.append(outn[path[-1][1:]][0]);used.add(path[-1])
    uni.append(path)
  U=[(u[0][:-1],u[-1][1:],M[u[0]],u[0][:-1]+''.join(x[-1] for x in u)) for u in uni]
  anc=s['anchor'];start=next(i for i,u in enumerate(U) if anc in u[3]);uo=defaultdict(list)
  for i,u in enumerate(U):uo[u[0]].append(i)
  rem=[u[2] for u in U];tot=sum(rem);res=[]
  def dfs(path,node):
    if len(path)==tot:
      if node==U[start][0]:res.append(path[:])
      return
    for i in uo[node]:
      if rem[i]:rem[i]-=1;path.append(i);dfs(path,U[i][1]);path.pop();rem[i]+=1
  rem[start]-=1;dfs([start],U[start][1]);good=set()
  for p in res:
    q=''.join(U[i][3][16:] for i in p);i=(q+q).find(anc);q=(q+q)[i:i+L];ss=q+q;ok=True
    for b in br:
      l,r,dd=b['left'],b['right'],b['start_distance']
      if not(any(ss[x:x+17]==l and ss[(x+dd)%L:(x+dd)%L+17]==r for x in range(L)) or any(ss[x:x+17]==rc(r) and ss[(x+dd)%L:(x+dd)%L+17]==rc(l) for x in range(L))):ok=False;break
    if ok:good.add(q)
  assert len(good)==1,len(good);return good.pop()
def ghost(s):
  R=s['rows'];B=s['bound'];X=np.array([r['features'] for r in R],float);Y=np.array([r['output'] for r in R],float);best=None
  for i,j in itertools.combinations(range(s['features']),2):
    M=np.c_[np.ones(len(R)),X,X[:,i]*X[:,j]]
    for _ in range(400):
      idx=random.sample(range(len(R)),M.shape[1])
      try:c=np.linalg.solve(M[idx],Y[idx])
      except np.linalg.LinAlgError:continue
      cr=np.round(c)
      if abs(c-cr).max()>1e-6 or abs(cr).max()>B or cr[-1]==0:continue
      n=(abs(M@cr-Y)<.5).sum()
      if best is None or n>best[0]:best=(n,i,j,cr.astype(int))
  n,i,j,c=best;M=np.c_[np.ones(len(R)),X,X[:,i]*X[:,j]];bad=[R[k]['id'] for k in range(len(R)) if abs(M[k]@c-Y[k])>.5]
  assert len(bad)==s['corrupt_rows'];return '%d,%d|%s|%s'%(i,j,','.join(map(str,c)),','.join(sorted(bad)))
def affine_transport(fs):
  cd=fs['card.json'];_,m,bb=max(((sum((m*x+b)%256==y for x,y in cd['calibration']),m,b) for m in range(1,256,2) for b in range(256)))
  mi=pow(m,-1,256);prev=cd['initial_feedback'];out=bytearray()
  for e in fs['capture.bin']:out.append((((e-bb)*mi)%256)^prev);prev=e
  out=bytes(out[:cd['size']]);assert hashlib.sha256(out).hexdigest()==cd['archive_sha256'];return out[256:304].decode()
def datum3d(rc,br):
  SP=[(perm,sg) for perm in itertools.permutations(range(3)) for sg in itertools.product((1,-1),repeat=3)]
  app=lambda T,v:tuple(T[0]*T[1][1][i]*v[T[1][0][i]]+T[2][i] for i in range(3))
  T={rc['global_frame']:(1,((0,1,2),(1,1,1)),(0,0,0))};pairs=defaultdict(list)
  for t in rc['ties']:pairs[(t['a'],t['b'])].append(t)
  while len(T)<len(rc['frames']):
    for (a,b),ts in pairs.items():
      if (a in T)==(b in T):continue
      kn,un=(a,b) if a in T else (b,a)
      obs=[(app(T[kn],t['a_local' if kn==a else 'b_local']),t['b_local' if kn==a else 'a_local']) for t in ts];best=(0,)
      for s in rc['scales']:
        for sp in SP:
          off,n=Counter(tuple(g[i]-s*sp[1][i]*l[sp[0][i]] for i in range(3)) for g,l in obs).most_common(1)[0]
          if n>best[0]:best=(n,(s,sp,off))
      T[un]=best[1]
  bad=sorted(t['id'] for (a,b),ts in pairs.items() for t in ts if app(T[a],t['a_local'])!=app(T[b],t['b_local']))
  St=[(s['id'],app(T[s['frame']],s['local']),s['squared_range']) for s in br['stations']]
  def tri(S):
    (_,g0,r0)=S[0];M=[[Fr(2*(g[k]-g0[k])) for k in range(3)]+[Fr((sum(x*x for x in g)-r)-(sum(x*x for x in g0)-r0))] for _,g,r in S[1:]]
    B=_gauss(M,3)
    if B is None or any(x.denominator!=1 for x in B):return None
    return tuple(int(x) for x in B)
  cand=Counter()
  for _ in range(4000):
    B=tri(random.sample(St,4))
    if B:cand[B]+=1
  lo,hi=br['bounds'];res=[(sum(sum((g[i]-B[i])**2 for i in range(3))==r for _,g,r in St),B) for B in cand]
  B=[b for n,b in res if n==br['genuine_ranges'] and all(lo<=x<=hi for x in b)];assert len(B)==1;B=B[0]
  badr=sorted(i for i,g,r in St if sum((g[k]-B[k])**2 for k in range(3))!=r)
  return '%d,%d,%d|%s|%s'%(*B,','.join(bad),','.join(badr))
def triangulation(P):
  n=P['vertices'];W=P['diagonal_cost']
  @lru_cache(None)
  def f(i,j):
    if j-i<2:return (0,())
    best=None
    for k in range(i+1,j):
      a,b=f(i,k),f(k,j);cost=a[0]+b[0];ds=set(a[1])|set(b[1])
      if k-i>1:cost+=W[i][k];ds.add((i,k))
      if j-k>1:cost+=W[k][j];ds.add((k,j))
      cand=(cost,tuple(sorted(ds)))
      if best is None or cand<best:best=cand
    return best
  r=f(0,n-1);return '%d|%s'%(r[0],','.join('%d-%d'%d for d in r[1]))
def bitbus(o):
  P=o['probes'];perm=[];mask=0
  for j in range(32):
    b=max(((sum(((x>>i)^(y>>j)^m)&1==0 for x,y in P),i,m) for i in range(32) for m in(0,1)));perm.append(b[1]);mask|=b[2]<<j
  inv=lambda y:sum((((y>>j)^(mask>>j))&1)<<perm[j] for j in range(32))
  return b''.join(inv(y).to_bytes(4,'little') for y in o['target']).decode()
def logbook(fs):
  H=fs['headers.json'];off={}
  for med in('amber','obsidian'):off[med]=Counter(x['trusted']-x['raw'] for x in H['clock_calibration'] if x['medium']==med).most_common(1)[0][0]
  fr={m:[(x['raw_time']+off[m],x['fragment']) for x in fs[m+'.json']['fragments']] for m in off};valid=[]
  for h in H['headers']:
    am=[f for t,f in fr['amber'] if abs(t-h['time'])<=2];ob=[f for t,f in fr['obsidian'] if abs(t-h['time'])<=2]
    for a in am:
      for b in ob:
        if hashlib.sha256(f"{h['id']}|{h['sequence']}|{h['time']}|{a+b}|{h['parent']}".encode()).hexdigest()==h['digest']:valid.append((h,a+b))
  by=defaultdict(list)
  for h,pl in valid:by[h['parent']].append((h,pl))
  ch=[]
  def dfs(par,seq,path):
    if seq==H['records']:
      if par==H['terminal']:ch.append(path[:])
      return
    for h,pl in by[par]:
      if h['sequence']==seq:path.append((h,pl));dfs(h['digest'],seq+1,path);path.pop()
  dfs(H['genesis'],0,[])
  ans={','.join(h['id'] for h,_ in c)+'|'+hashlib.sha256(''.join(p for _,p in c).encode()).hexdigest() for c in ch}
  print('chains',len(ch),'distinct answers',len(ans));return sorted(ans)
def nonogram(D):
  N=D['size']
  def lines(runs,total):
    known=sum(r for r in runs if r is not None);res=set()
    def lens(i,rem,cur):
      if i==len(runs):
        if rem==0:yield cur
        return
      if runs[i] is not None:yield from lens(i+1,rem,cur+[runs[i]])
      else:
        left=runs[i+1:].count(None)
        for v in range(1,rem-left+1):yield from lens(i+1,rem-v,cur+[v])
    for L in lens(0,total-known,[]):
      k=len(L)
      def place(i,pos,cur):
        if i==k:res.add(tuple(cur+[0]*(N-len(cur))));return
        for g in range(0,N-pos-(sum(L[i:])+(k-i-1))+1):place(i+1,pos+g+L[i]+(1 if i<k-1 else 0),cur+[0]*g+[1]*L[i]+([0] if i<k-1 else []))
      place(0,0,[])
    return list(res)
  m=cp_model.CpModel();x=[[m.NewBoolVar('') for c in range(N)] for r in range(N)]
  for r,cl in enumerate(D['rows']):m.AddAllowedAssignments(x[r],lines(cl['runs'],cl['total']))
  for c,cl in enumerate(D['columns']):m.AddAllowedAssignments([x[r][c] for r in range(N)],lines(cl['runs'],cl['total']))
  h=N//2;q=D['quadrants']
  for k,(r0,c0) in enumerate([(0,0),(0,h),(h,0),(h,h)]):m.Add(sum(x[r][c] for r in range(r0,r0+h) for c in range(c0,c0+h))==q[k])
  m.Add(sum(x[i][i] for i in range(N))==D['diagonals'][0]);m.Add(sum(x[i][N-1-i] for i in range(N))==D['diagonals'][1])
  s=cp_model.CpSolver();s.parameters.max_time_in_seconds=120;s.Solve(m);return ''.join(str(s.Value(x[r][c])) for r in range(N) for c in range(N))
