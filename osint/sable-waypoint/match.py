import pickle,numpy as np
P=pickle.load(open('p.pkl','rb'));G,GL=pickle.load(open('g.pkl','rb'))
CS='PYGBLCR';A=np.array([[CS.index(x) for x in r] for r in G])
OH=np.stack([(A==k) for k in range(7)]).astype(np.int32)  # 7x96x96
def vars_(g):
  g=np.array([[CS.index(x) for x in r] for r in g]);return {'id':g,'r90':np.rot90(g),'r180':np.rot90(g,2),'r270':np.rot90(g,3),'fh':g[:,::-1],'fv':g[::-1],'t':g.T,'at':np.rot90(g,2).T}
out={}
for p,(g,mk) in P.items():
  res=[]
  for nm,v in vars_(g).items():
    for r in range(81):
      for c in range(81):
        W=OH[:,r:r+16,c:c+16]
        C=np.array([[W[a][v==k].sum() for a in range(7)] for k in range(7)])
        res.append((int(C.max(1).sum()),int(np.trace(C)),nm,r,c))
  res.sort(reverse=True);out[p]=res[:10];print(p,res[:6])
pickle.dump(out,open('match.pkl','wb'))
