from lib import *;from collections import Counter,defaultdict;import zlib
A=load(18);o=A[0][1]['observations.json'];p=o['p'];n=17
def solve(M,rhs):
  M=[r[:]+[v] for r,v in zip(M,rhs)]
  for c in range(n):
    k=next((i for i in range(c,n) if M[i][c]%p),None)
    if k is None:return None
    M[c],M[k]=M[k],M[c];iv=pow(M[c][c],-1,p);M[c]=[x*iv%p for x in M[c]]
    for i in range(n):
      if i!=c and M[i][c]:f=M[i][c];M[i]=[(a-f*b)%p for a,b in zip(M[i],M[c])]
  return tuple(M[i][n] for i in range(n))
# y[i]=sum_j k[j] x[(i-j)%n]
ks=Counter()
for x,y in o['probes']:
  ks[solve([[x[(i-j)%n] for j in range(n)] for i in range(n)],y)]+=1
k,c=ks.most_common(1)[0];print(c,len(o['probes']))
msg=b''
for y in o['target']:
  x=solve([[k[(i-j)%n] for j in range(n)] for i in range(n)],y);msg+=bytes(x)
a1=msg.rstrip(b'\0').decode();print(a1,sha(a1)==o['answer_sha256'])
fs=A[1][1];card=fs['directory-card.json'];blocks=[]
for nm,b in sorted(fs.items()):
  if not nm.startswith('frag'):continue
  for rev in 'AB':
    if rev=='A':pt,od,ln,crc=b[0],b[1],int.from_bytes(b[2:4],'little'),int.from_bytes(b[4:8],'little')
    else:crc,od,pt,ln=int.from_bytes(b[0:4],'big'),b[4],b[5],int.from_bytes(b[6:8],'big')
    pay=b[8:]
    if len(pay)!=ln or ln%2:continue
    key=(pt^(od*29))&255;pay=bytes(x^key for x in pay);exp=[];okk=True
    for i in range(0,ln,2):
      cnt,val=(pay[i],pay[i+1]) if rev=='A' else (pay[i+1],pay[i])
      if cnt==0:okk=False;break
      exp+=[val]*cnt
    if not okk:continue
    out=[];prev=0
    for d in exp:prev^=d;out.append(prev)
    out=bytes(out)
    if zlib.crc32(out)==crc:blocks.append((pt,od,crc,out,nm,rev))
print('valid',len(blocks))
by=defaultdict(list)
for bl in blocks:by[(bl[0],bl[1])].append(bl)
res=[]
def dfs(i,tag,acc):
  if i==card['blocks']:
    if acc[-1][2]==card['terminal_crc32'] and hashlib.sha256(b''.join(x[3] for x in acc)).hexdigest()==card['archive_sha256']:res.append(acc[:])
    return
  for bl in by[(tag,i%8)]:
    if bl in acc:continue
    acc.append(bl);dfs(i+1,bl[2]&255,acc);acc.pop()
dfs(0,0,[]);print('chains',len(res))
a2=b''.join(x[3] for x in res[0]).decode();print(a2[:100])
save(18,[a1,a2])
