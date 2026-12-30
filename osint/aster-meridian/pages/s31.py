from lib import *;import numpy as np,random;from collections import Counter
A=load(31);cal=A[0][1]['calibration.json'];RA=A[0][1]['instrument-a.json'];RB=A[0][1]['instrument-b.json'];q=cal['quantum']
perm=[Counter(p['canonical'].index(p['sensor_b'][j]) for p in cal['feature_pairs'] if p['sensor_b'][j] in p['canonical']).most_common(1)[0][0] for j in range(8)];print(perm)
gb=max(((sum((g*c['level']+b)//q*q==c['reading'] for c in cal['gain_calibration']),g,b) for g in cal['gain_options'] for b in range(cal['bias_bounds'][0],cal['bias_bounds'][1]+1)));print(gb,len(cal['gain_calibration']))
_,g,b=gb
X=np.array([[1]+r['features'] for r in RA['rows']],float);Y=np.array([r['reading'] for r in RA['rows']],float)
models=Counter()
for _ in range(3000):
  idx=random.sample(range(len(Y)),9)
  try:c=np.linalg.solve(X[idx],Y[idx])
  except:continue
  cr=np.round(c)
  if abs(c-cr).max()<1e-6 and abs(cr).max()<=27:models[tuple(cr.astype(int))]=int((X@cr==Y).sum())
ms=sorted(models.items(),key=lambda x:-x[1])[:4];print(ms)
def bpred(c,f):
  can=[0]*8
  for j in range(8):can[perm[j]]=f[j]
  m=c[0]+sum(a*x for a,x in zip(c[1:],can));return (g*m+b)//q*q
for c,na in ms[:2]:
  nb=sum(bpred(c,r['features'])==r['reading'] for r in RB['rows']);print(c,na,nb,len(RB['rows'])-RB['bad_count'])
  if na==len(Y)-RA['bad_count'] and nb==len(RB['rows'])-RB['bad_count']:gc=c
rej=sorted([r['id'] for r in RA['rows'] if gc[0]+sum(a*x for a,x in zip(gc[1:],r['features']))!=r['reading']]+[r['id'] for r in RB['rows'] if bpred(gc,r['features'])!=r['reading']])
a1='%s|%s|%d,%d|%s'%(','.join(map(str,gc)),','.join(map(str,perm)),g,b,','.join(rej));print(a1[:120],len(rej))
fs=A[1][1];cd=fs['card.json'];best=max(((sum((m*x+bb)%256==y for x,y in cd['calibration']),m,bb) for m in range(1,256,2) for bb in range(256)));print(best)
_,m,bb=best;mi=pow(m,-1,256);cap=fs['capture.bin'];prev=cd['initial_feedback'];out=bytearray()
for e in cap:
  u=((e-bb)*mi)%256;out.append(u^prev);prev=e
out=bytes(out[:cd['size']]);print(hashlib.sha256(out).hexdigest()==cd['archive_sha256']);a2=out[256:304].decode()
save(31,[a1,a2])
