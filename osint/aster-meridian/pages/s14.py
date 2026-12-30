from lib import *;from collections import Counter,defaultdict;import zlib
A=load(14);fs=A[0][1];H=fs['headers.json']
off={}
for med in('amber','obsidian'):
  c=Counter(x['trusted']-x['raw'] for x in H['clock_calibration'] if x['medium']==med);off[med]=c.most_common(1)[0];print(med,c.most_common(3))
fr={m:[(x['raw_time']+off[m][0],x['fragment']) for x in fs[m+'.json']['fragments']] for m in off}
valid=[]
for h in H['headers']:
  am=[f for t,f in fr['amber'] if abs(t-h['time'])<=2];ob=[f for t,f in fr['obsidian'] if abs(t-h['time'])<=2]
  for a in am:
    for b in ob:
      pl=a+b
      if hashlib.sha256(f"{h['id']}|{h['sequence']}|{h['time']}|{pl}|{h['parent']}".encode()).hexdigest()==h['digest']:valid.append((h,pl))
print('valid',len(valid),Counter(h['sequence'] for h,_ in valid).most_common(5))
bydig=defaultdict(list)
for h,pl in valid:bydig[h['parent']].append((h,pl))
chains=[]
def dfs(parent,seq,path):
  if seq==H['records']:
    if parent==H['terminal']:chains.append(path[:])
    return
  for h,pl in bydig[parent]:
    if h['sequence']==seq:path.append((h,pl));dfs(h['digest'],seq+1,path);path.pop()
dfs(H['genesis'],0,[]);print('chains',len(chains))
ch=chains[0];a1=','.join(h['id'] for h,_ in ch)+'|'+hashlib.sha256(''.join(p for _,p in ch).encode()).hexdigest();print(a1)
pc=A[1][1]['parity-card.json'];W=pc['width'];N=W*W;kn={int(k):v for k,v in pc['known'].items()}
unk=[i for i in range(N) if i not in kn];ix={c:k for k,c in enumerate(unk)}
rows=[]
for pr in pc['parities']:
  m=0;r=pr['parity']
  for c in pr['cells']:
    if c in kn:r^=kn[c]
    else:m|=1<<ix[c]
  rows.append((m,r))
piv={}
for m,r in rows:
  for b in sorted(piv,reverse=True):
    if m>>b&1:m^=piv[b][0];r^=piv[b][1]
  if m:
    b=m.bit_length()-1
    for k in list(piv):
      if piv[k][0]>>b&1:piv[k]=(piv[k][0]^m,piv[k][1]^r)
    piv[b]=(m,r)
print('rank',len(piv),len(unk))
val=dict(kn)
for b,(m,r) in piv.items():val[unk[b]]=r
a2=''.join(str(val[i]) for i in range(N));print(zlib.crc32(a2.encode())==pc['checksum'])
save(14,[a1,a2])
