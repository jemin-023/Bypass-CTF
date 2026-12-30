import pickle,numpy as np
P=pickle.load(open('p.pkl','rb'));G,GL=pickle.load(open('g.pkl','rb'))
CS='PYGBLCR';A=np.array([[CS.index(x) for x in r] for r in G])
def vars_(g):
  g=np.array([[CS.index(x) for x in r] for r in g]);return {'id':g,'r90':np.rot90(g),'r180':np.rot90(g,2),'r270':np.rot90(g,3),'fh':g[:,::-1],'fv':g[::-1],'t':g.T,'at':np.rot90(g,2).T}
for p,(g,mk) in P.items():
  res=[]
  for nm,v in vars_(g).items():
    for s in range(2,7):
      for r in range(96-15*s):
        for c in range(96-15*s):
          W=A[r:r+15*s+1:s,c:c+15*s+1:s];res.append(((W==v).sum(),nm,s,r,c))
  res.sort(reverse=True);print(p,res[:4])
