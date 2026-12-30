import sys,itertools,collections
def load(f):
  t=0;ev={'a':[],'b':[],'c':[]}
  for l in open(f):
    l=l.strip()
    if l[:1]=='#':t=int(l[1:])
    elif len(l)==2 and l[0] in'01':ev[l[1]].append((t,int(l[0])))
  return ev,t
def i2c(ev,sda,scl,inv):
  E=sorted([(t,1 if v else -1,v) for t,v in ev[scl]]+[(t,0,v^inv) for t,v in ev[sda]])
  s=c=1;out=[];bits=None
  for t,k,v in E:
    if k==0:
      if v!=s and c==1 and t>0:
        if v==0: bits=[]
        else:
          if bits is not None: out.append((t,bits))
          bits=None
      s=v
    else:
      if v and not c and bits is not None: bits.append(s)
      c=v
  return out
def uart(ev,ch,inv,bt,t0=0):
  import bisect
  E=[(t,v^inv) for t,v in ev[ch]]
  T=[t for t,_ in E];lev=lambda t:E[max(0,bisect.bisect_right(T,t)-1)][1]
  res=[];t=t0;bts=[];cur=bt
  # local bit time per edge
  loc=[]
  for i in range(len(T)-1):
    w=T[i+1]-T[i];n=round(w/cur)
    if i and 1<=n<=3 and abs(w/n-cur)<0.12*cur: cur+=0.08*n*(w/n-cur)
    loc.append(cur)
  loc.append(cur)
  j=bisect.bisect_right(T,t0)
  while j<len(E):
    if not(E[j][1]==0 and E[j-1][1]==1): j+=1;continue
    s=T[j];bt=loc[min(len(loc)-1,j+4)]
    # resync sampling at each edge
    ref=s;pos=0;b=[]
    for k in range(1,11):
      while 1:
        q=bisect.bisect_right(T,ref)
        if q<len(T) and T[q]<ref+(k-pos+.5)*bt:
          n=max(1,round((T[q]-ref)/bt)) if T[q]-ref>bt*.5 else 0
          pos+=n;ref=T[q]
        else:break
      b.append(lev(ref+(k-pos+.5)*bt))
    res.append((s,sum(b[k]<<k for k in range(8)),b[8],b[9]))
    e=ref+(10-pos+.5)*bt
    j=bisect.bisect_right(T,e)
  res.append(bts) if 0 else None
  uart.loc=loc
  return res
C={1:('c','b',1,'a',1,4880),2:('a','c',0,'b',1,2441)}
def crc(d):
  a=b=255
  c=0xffff
  for x in d:
    c^=x<<8
    for _ in range(8): c=((c<<1)^0x1021 if c&0x8000 else c<<1)&0xffff
  return c
def run(n,verbose=0):
  ev,end=load(f'../x/scope-{n}.vcd');sda,scl,inv,tx,ti,bt=C[n]
  tr=i2c(ev,sda,scl,inv)
  if verbose:
    for t,b in tr: print(t,[ '%02x/%d'%(int(''.join(map(str,b[i:i+8])),2),b[i+8]) for i in range(0,len(b)-8,9)],len(b))
    d=collections.Counter(round((b[0]-a[0])/100)*100 for a,b in zip(ev[tx],ev[tx][1:]));print(sorted(d.items())[:25])
  u=uart(ev,tx,ti,bt)
  fr=[]
  for s,b,n9,st in u:
    if n9: fr.append([])
    if fr: fr[-1].append((b,st))
  good=[]
  bad=0
  for f in fr:
    d=[x for x,_ in f]
    ok=len(d)==16 and d[0]==0xb7 and all(s for _,s in f)and crc(d[1:14])==d[14]|d[15]<<8
    if ok:good.append(d[1:14])
    else:
      bad+=1
      if verbose and bad<8:print('bad',bytes(d).hex())
  return tr,good,bad,len(u)
if __name__=='__main__':
  for n in(1,2):
    tr,g,bad,nu=run(n,1);print(n,len(g),bad,nu)
    for x in g[:4]+g[-2:]:print(bytes(x).hex())
    print([round(uart.loc[i]) for i in range(0,len(uart.loc),500)])
