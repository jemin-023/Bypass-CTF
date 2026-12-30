from base import *
D={}
def reg(l):
  def f(fn):D[l]=fn;return fn
  return f
def cat_(o):
  S=collections.defaultdict(list)
  for s,p,b,_,_ in rows(o):S[s].append(b)
  return S
@reg('Mixed compression journal')
def f(o,cd):
  out=b''
  for s,L in sorted(cat_(o).items()):
    for b in L:
      for fn in (zlib.decompress,bz2.decompress,lzma.decompress):
        try:
          x=fn(b[8:])
          if hashlib.sha256(x).digest()[:8]==b[:8]:out+=x;break
        except Exception:pass
  return [out]
@reg('Circular offset window')
def f(o,cd):
  d=b''.join(L[0] for s,L in sorted(cat_(o).items()));R=[]
  for k in range(5,21):
    for x in (d[k:],d[:-k]):
      if zlib.crc32(x)==cd.get('expected_crc'):R.append(x)
  return R or [d]
@reg('Torn-byte checks')
def f(o,cd):
  out=bytearray(192)
  for s,L in cat_(o).items():
    b=L[0];g=b[0];offs=list(b[1:1+g]);cr=struct.unpack('>I',b[1+g:5+g])[0];dm=bytearray(b[5+g:])
    for v in itertools.product(range(256),repeat=g):
      for q,w in zip(offs,v):dm[q]=w
      if zlib.crc32(dm)==cr:break
    out[s:s+len(dm)]=dm
  return [bytes(out)]
@reg('Double-erasure stripes')
def f(o,cd):
  S=collections.defaultdict(dict)
  for s,p,b,_,_ in rows(o):S[s][p]=b[0]
  out=b''
  for s in sorted(S):
    d=S[s];miss=[j for j in range(9) if j not in d]
    P=d[9];Q=d[10]
    for j in range(9):
      if j in d:P^=d[j];Q^=mul(j+1,d[j])
    if len(miss)==2:
      a,b=miss;ca,cb=a+1,b+1  # x^y=P, ca x ^ cb y = Q
      x=mul(Q^mul(cb,P),inv(ca^cb));d[a]=x;d[b]=x^P
    elif len(miss)==1:d[miss[0]]=P
    out+=bytes(d[j] for j in range(9))
  return [out]
@reg('Rolled word bus')
def f(o,cd):
  rl=lambda x,r:((x<<r)|(x>>(32-r)))&0xffffffff
  best=None
  for r in range(32):
    for sw in (0,1):
      ks=collections.Counter()
      for L,P in cd['probes']:
        if sw:P=int.from_bytes(P.to_bytes(4,'little'),'big')
        ks[rl(L,r)^P]+=1
      k,n=ks.most_common(1)[0]
      if best is None or n>best[0]:best=(n,r,sw,k)
  n,r,sw,k=best
  out=b''
  for s,L in sorted(cat_(o).items()):
    P=int.from_bytes(L[0],'little')
    if sw:P=int.from_bytes(P.to_bytes(4,'little'),'big')
    x=P^k;out+=rl(x,32-r if r else 0).to_bytes(4,'big')
  return [out]
def affine_gf(pairs,n):
  R=[]
  for i in range(n):
    R.append(gsolve([list(x)+[1] for x,_ in pairs],[y[i] for _,y in pairs]))
  return R
@reg('Extension-field read controller')
def f(o,cd):
  pr=[(bytes.fromhex(a),bytes.fromhex(b)) for a,b in cd['probes']]
  out=[]
  for sw in (0,1):
    pp=[(b,a) for a,b in pr] if sw else pr  # map physical->logical directly
    R=affine_gf([(y,x) for x,y in pp],4)   # fit physical->logical
    if None in R:continue
    s=b''
    for _,L in sorted(cat_(o).items()):
      p=L[0];s+=bytes(R[i][4]^__import__('functools').reduce(lambda a,b:a^b,[mul(R[i][j],p[j]) for j in range(4)]) for i in range(4))
    out.append(s)
  return out
@reg('Cyclic transform pages')
def f(o,cd):
  out=b''
  for s,L in sorted(cat_(o).items()):
    b=L[0];sen=b[0];pi=b[1];last=b[2:]
    order=sorted(range(len(last)),key=lambda i:(last[i],i))
    # first column F sorted; LF inverse
    T=order;r=pi;res=[]
    for _ in range(len(last)):
      r=T[r];res.append(last[r])
    x=bytes(res)
    x=x.replace(bytes([sen]),b'',1) if x.count(sen) else x
    out+=x
  return [out]
@reg('Detached lanes')
def f(o,cd):
  sm=[(bytes.fromhex(a),bytes.fromhex(b)) for a,b in cd['samples']];W=9;pm=[];mk=[]
  for i in range(W):
    z=max((sum(l[p]^m==ph[i] for l,ph in sm),p,m) for p in range(W) for m in set(l[p]^ph[i] for l,ph in sm));pm.append(z[1]);mk.append(z[2])
  S=cat_(o);lanes=[S[i][0] for i in range(W)];out=b''
  for r in range(len(lanes[0])):
    lg=[0]*W
    for i in range(W):lg[pm[i]]=lanes[i][r]^mk[i]
    out+=bytes(lg)
  return [out]
@reg('Page generation manifest')
def f(o,cd):
  H=cd['leaf_sha256'];out=b''
  S=cat_(o)
  for i in sorted(S):
    out+=next(b for b in S[i] if hashlib.sha256(b).hexdigest()==H[i])
  return [out]
@reg('Escaped run table')
def f(o,cd):
  d=b''.join(L[0] for s,L in sorted(cat_(o).items()));out=bytearray();i=0
  while i<len(d):
    if d[i]==0xff:
      n=d[i+1]
      if n==0:out.append(0xff);i+=2
      else:out+=bytes([d[i+2]])*n;i+=3
    else:out.append(d[i]);i+=1
  return [bytes(out)]
@reg('Anonymous overlapping fragments')
def f(o,cd):
  W=[r[2] for r in rows(o)];ov=cd['overlap'];pre=bytes.fromhex(cd['first_prefix']);R=[]
  def go(cur,used):
    if hashlib.sha256(cur).hexdigest()==cd['full_sha256']:R.append(cur);return
    if len(cur)>400:return
    for i,w in enumerate(W):
      if i not in used and w[:ov]==cur[-ov:]:go(cur+w[ov:],used|{i})
  for i,w in enumerate(W):
    if w.startswith(pre):go(w,{i})
  return R
@reg('Corrected nibble wire')
def f(o,cd):
  cal=cd['calibration'];perm=[];
  # physical bit k = logical bit perm[k] ^ mask_k
  for k in range(7):
    for j in range(7):
      ms={((l>>j)&1)^((p>>k)&1) for l,p in cal}
      if len(ms)==1:perm.append((j,ms.pop()));break
    else:raise Exception('perm')
  out=bytearray()
  d=b''.join(L[0] for s,L in sorted(cat_(o).items()))
  nib=[]
  for p in d:
    l=0
    for k,(j,m) in enumerate(perm):l|=(((p>>k)&1)^m)<<j
    bit=lambda q:(l>>(q-1))&1
    syn=(bit(1)^bit(3)^bit(5)^bit(7))|((bit(2)^bit(3)^bit(6)^bit(7))<<1)|((bit(4)^bit(5)^bit(6)^bit(7))<<2)
    if syn:l^=1<<(syn-1)
    nib.append((bit(3)<<3)|(bit(5)<<2)|(bit(6)<<1)|bit(7))
  for i in range(0,len(nib)-1,2):out.append(nib[i]<<4|nib[i+1])
  return [bytes(out)]
@reg('Overlapped residual strips')
def f(o,cd):
  S=collections.defaultdict(dict)
  for s,p,b,_,_ in rows(o):S[s][p]=b
  out=b''
  for s in sorted(S):
    x=S[s];C=x[2];B=bytes(a^b for a,b in zip(x[1],C));A=bytes(a^b for a,b in zip(x[0],B));out+=A+B+C
  return [out]
@reg('Scrambled sector addresses')
def f(o,cd):
  m=cd['modulus'];pr=cd['probes'];best=(0,)
  for (l1,p1),(l2,p2) in itertools.combinations(pr,2):
    if (l1-l2)%m:
      a=(p1-p2)*pow(l1-l2,-1,m)%m;b=(p1-a*l1)%m;best=max(best,(sum((a*l+b-p)%m==0 for l,p in pr),a,b))
  _,a,b=best;ia=pow(a,-1,m);S=cat_(o)
  return [b''.join(S[p][0] for p in sorted(S,key=lambda p:(p-b)*ia%m))]
def interp(pts,q=257):
  # returns coefficients constant-first of degree<len(pts)
  n=len(pts);A=[[pow(x,j,q) for j in range(n)]+[y] for x,y in pts]
  for col in range(n):
    piv=next(i for i in range(col,n) if A[i][col]%q);A[col],A[piv]=A[piv],A[col]
    iv=pow(A[col][col],-1,q);A[col]=[v*iv%q for v in A[col]]
    for i in range(n):
      if i!=col and A[i][col]:w=A[i][col];A[i]=[(v-w*u)%q for v,u in zip(A[i],A[col])]
  return [A[i][n] for i in range(n)]
ev=lambda cf,x,q=257:sum(c*pow(x,j,q) for j,c in enumerate(cf))%q
@reg('Prime-field coded sectors')
def f(o,cd):
  S=collections.defaultdict(list)
  for s,p,b,_,_ in rows(o):S[s].append((p,int.from_bytes(b,'big')))
  out=b''
  for s in sorted(S):out+=bytes(interp(S[s][:8]))
  return [out]
@reg('Corrupted field-coded sectors')
def f(o,cd):
  S=collections.defaultdict(list)
  for s,p,b,_,_ in rows(o):S[s].append((p,int.from_bytes(b,'big')))
  out=b'';random.seed(3)
  for s in sorted(S):
    pts=S[s];best=(0,)
    for _ in range(3000):
      cf=interp(random.sample(pts,8));k=sum(ev(cf,x)==y for x,y in pts)
      if k>best[0]:best=(k,cf)
      if k>=len(pts)-5:break
    out+=bytes(best[1])
  return [out]
@reg('Escaped frames')
def f(o,cd):
  d=rows(o)[0][2];out=bytearray(256);hi=0
  for fr in d.split(b'\x7e'):
    x=bytearray();i=0
    while i<len(fr):
      if fr[i]==0x7d and i+1<len(fr):x.append(fr[i+1]^0x20);i+=2
      else:x.append(fr[i]);i+=1
    if len(x)<7:continue
    off,ln=struct.unpack('>HB',x[:3])
    if len(x)!=3+ln+4:continue
    if zlib.crc32(x[:3+ln])!=struct.unpack('>I',x[3+ln:])[0]:continue
    out[off:off+ln]=x[3:3+ln];hi=max(hi,off+ln)
  return [bytes(out[:hi])]
@reg('Linked page allocation')
def f(o,cd):
  S=collections.defaultdict(list)
  for s,p,b,_,_ in rows(o):S[s].append(b)
  R=[]
  def go(cur,prev,acc):
    for b in S.get(cur,[]):
      pv,nx,ln=struct.unpack('>IIH',b[:10])
      if pv!=prev:continue
      a=acc+b[10:10+ln]
      if nx==0:R.append(a)
      else:go(nx,cur,a)
  go(cd['start'],0,b'');return R
@reg('Torn Merkle tree')
def f(o,cd):
  S=cat_(o);ks=sorted(S);R=[]
  for comb in itertools.product(*[S[k] for k in ks]):
    lv=[hashlib.sha256(b).digest() for b in comb]
    while len(lv)>1:
      if len(lv)%2:lv.append(lv[-1])
      lv=[hashlib.sha256(lv[i]+lv[i+1]).digest() for i in range(0,len(lv),2)]
    if lv[0].hex()==cd['root']:R.append(b''.join(comb))
  return R
@reg('Local-clock journal')
def f(o,cd):
  p=cd['p'];M={}
  for ch in {x[0] for x in cd['probes']}:
    pr=[(u,l) for c_,u,l in cd['probes'] if c_==ch];best=(0,)
    for a in range(2,30):
      bs=collections.Counter((l-a*u)%p for u,l in pr);b,n=bs.most_common(1)[0];best=max(best,(n,a,b))
    M[ch]=best[1:]
  L=[]
  for s,pt,b,_,_ in rows(o):
    a,bb=M[s];u=(pt-bb)*pow(a,-1,p)%p
    L.append((u,b))
  L.sort();return [b''.join(b for u,b in L if 10000<=u<20000)]
@reg('Stuffed transition samples')
def f(o,cd):
  d=rows(o)[0][2];lv=cd['initial'];bits=[]
  for x in d:
    bits.append(0 if x!=lv else 1);lv=x
  out=[];run=0;i=0
  while i<len(bits):
    b=bits[i];out.append(b);run=run+1 if b else 0
    if run==5:i+=1;run=0
    i+=1
  return [bytes(int(''.join(map(str,out[j:j+8])),2) for j in range(0,len(out)-7,8))]
@reg('Gray-coded sector bus')
def f(o,cd):
  def ig(g):
    n=0
    while g:n^=g;g>>=1
    return n
  S=cat_(o);out=b''
  for s in sorted(S,key=ig):out+=bytes(ig(x>>4)<<4|ig(x&15) for x in S[s][0])
  return [out]
@reg('Physical bus cache')
def f(o,cd):
  sm=[(bytes.fromhex(a),bytes.fromhex(b)) for a,b in cd['calibration']];W=8;pm=[];mk=[]
  for i in range(W):
    z=max((sum(l[p]^m==ph[i] for l,ph in sm),p,m) for p in range(W) for m in set(l[p]^ph[i] for l,ph in sm));pm.append(z[1]);mk.append(z[2])
  out=b''
  for s,L in sorted(cat_(o).items()):
    lg=[0]*W
    for i in range(W):lg[pm[i]]=L[0][i]^mk[i]
    out+=bytes(lg)
  return [out]
@reg('Back-reference log')
def f(o,cd):
  d=rows(o)[0][2];out=bytearray();i=0
  while i<len(d):
    if d[i]==0:out.append(d[i+1]);i+=2
    else:
      dist,ln=d[i+1],d[i+2]
      for _ in range(ln):out.append(out[-dist])
      i+=3
  return [bytes(out)]
@reg('Checkpoint patch log')
def f(o,cd):
  cur=bytearray(bytes.fromhex(cd['initial']));sv={}
  for s,L in sorted(cat_(o).items()):
    cmd=json.loads(L[0])
    if cmd[0]=='save':sv[cmd[1]]=bytes(cur)
    elif cmd[0]=='restore':cur=bytearray(sv[cmd[1]])
    elif cmd[0]=='xor':
      dl=bytes.fromhex(cmd[2])
      for k,x in enumerate(dl):cur[cmd[1]+k]^=x
  return [bytes(cur)]
@reg('Overlapping torn replicas')
def f(o,cd):
  out=bytearray(256);hi=0
  for s,p,b,_,_ in rows(o):out[s:s+len(b)]=b;hi=max(hi,s+len(b))
  return [bytes(out[:hi])]
@reg('Periodic export bias')
def f(o,cd):
  pr=[(bytes.fromhex(a),bytes.fromhex(b)) for a,b in cd['probes']];bias=[]
  for k in range(13):
    bias.append(collections.Counter((p[i]-l[i])%256 for l,p in pr for i in range(k,len(l),13)).most_common(1)[0][0])
  out=bytearray(256);hi=0
  for s,p,b,_,_ in rows(o):
    x=bytes((v-bias[i%13])%256 for i,v in enumerate(b));out[s:s+len(x)]=x;hi=max(hi,s+len(x))
  return [bytes(out[:hi])]
@reg('Canonical entropy page')
def f(o,cd):
  L=sorted(cd['lengths'],key=lambda x:(x[1],x[0]));code=0;prev=L[0][1];T={}
  for i,(sym,ln) in enumerate(L):
    if i:code=(code+1)<<(ln-prev)
    prev=ln;T[(ln,code)]=sym
  d=rows(o)[0][2];bits=''.join(f'{x:08b}' for x in d)[:cd['bits']];out=bytearray();cur=0;n=0
  for b in bits:
    cur=cur<<1|int(b);n+=1
    if (n,cur) in T:out.append(T[(n,cur)]);cur=0;n=0
  return [bytes(out)]
@reg('Torn mirror deltas')
def f(o,cd):
  S=collections.defaultdict(dict)
  for s,p,b,_,_ in rows(o):S[s][p]=b
  out=b''
  for s in sorted(S):
    old=S[s][0];c_=[bytes(a^b for a,b in zip(old,S[s][k])) for k in (1,2) if k in S[s]]+[old]
    out+=next(x for x in c_ if zlib.crc32(x)==cd['page_crc'][s])
  return [out]
@reg('Adaptive dictionary volume')
def f(o,cd):
  dic=[None]*256
  for sym,idx in cd['reset_probes']:dic[idx]=sym
  miss=[x for x in range(256) if x not in dic]
  for i in range(256):
    if dic[i] is None:dic[i]=miss.pop(0)
  d=b''.join(L[0] for s,L in sorted(cat_(o).items()));out=bytearray()
  for ix in d:
    s=dic.pop(ix);out.append(s);dic.insert(0,s)
  return [bytes(out)]
@reg('Cross-check pages')
def f(o,cd):
  S=collections.defaultdict(dict)
  for s,p,b,_,_ in rows(o):S[s][p]=b
  out=b'';R=[]
  for s in sorted(S):
    g=S[s];rp=g[64];cp=g[65];M=[[g[y*8+x][0] if y*8+x in g else None for x in range(8)] for y in range(8)]
    ch=True
    while ch:
      ch=False
      for y in range(8):
        m=[x for x in range(8) if M[y][x] is None]
        if len(m)==1:v=rp[y];[v:=v^M[y][x] for x in range(8) if x!=m[0]];M[y][m[0]]=v;ch=True
      for x in range(8):
        m=[y for y in range(8) if M[y][x] is None]
        if len(m)==1:v=cp[x];[v:=v^M[y][x] for y in range(8) if y!=m[0]];M[m[0]][x]=v;ch=True
    out+=bytes(M[y][x] for y in range(8) for x in range(8))
  return [out]
@reg('Permuted parity tags')
def f(o,cd):
  R=rows(o);n=len(R);out={}
  for s,p,b,cr,aux in R:
    for li in range(n):
      x=bytes(v^((li*17+j*3)&255) for j,v in enumerate(b[::-1]))
      y=bytes(v^((li*17+j*3)&255) for j,v in enumerate(b))[::-1]
      for z in (x,y):
        if zlib.crc32(z)==aux:out[li]=z
  return [b''.join(out[i] for i in sorted(out))]
