import pickle,numpy as np
from PIL import Image
P=pickle.load(open('p.pkl','rb'));G,GL=pickle.load(open('g.pkl','rb'))
LAB=dict(zip(range(10),'0829151643'.replace('','')[:0] or ['0','8','2','9','1','5','6','4','3','7']))
glyphs=[]
for p,(g,mk) in P.items():
  for r,c,sz,dg in mk:
    if sz!=(10,14):continue
    cols=np.where(dg.any(0))[0];gaps=[x for x in range(cols.min(),cols.max()) if not dg[:,x].any()]
    for h in (dg[:,cols.min():gaps[0]],dg[:,gaps[-1]+1:cols.max()+1]):
      k=h.tobytes()+bytes(h.shape)
      if k not in glyphs:glyphs.append(k)
M={}
for p,(g,mk) in P.items():
  L=[]
  for r,c,sz,dg in mk:
    if sz!=(10,14):continue
    cols=np.where(dg.any(0))[0];gaps=[x for x in range(cols.min(),cols.max()) if not dg[:,x].any()]
    n=''.join(LAB[glyphs.index(h.tobytes()+bytes(h.shape))] for h in (dg[:,cols.min():gaps[0]],dg[:,gaps[-1]+1:cols.max()+1]))
    L.append((int(n),r,c))
  M[p]=sorted(L);print(p,M[p])
pickle.dump(M,open('m.pkl','wb'))
