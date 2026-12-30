from lib import *
J=note(3)['evidence'][0]['json']; G=[0]*64
for i,v in J['givens']: G[i]=v
cg=[(c['cells'],c['sum']) for c in J['cages']]; of={i:k for k,(c,_) in enumerate(cg) for i in c}
def cand(i):
    r,c=divmod(i,8); used={G[r*8+k] for k in range(8)}|{G[k*8+c] for k in range(8)}
    cs,s=cg[of[i]]; e=sum(G[j]==0 for j in cs)-1; t=s-sum(G[j] for j in cs)
    return [v for v in range(1,9) if v not in used and e<=t-v<=8*e]
sol=[]
def rec():
    em=[i for i in range(64) if not G[i]]
    if not em: sol.append(''.join(map(str,G))); return
    i,c=min(((i,cand(i)) for i in em),key=lambda x:len(x[1]))
    for v in c:
        G[i]=v; rec(); G[i]=0
        if len(sol)>5: return
rec(); print(sol)
for s in sol: ans(3,s)
