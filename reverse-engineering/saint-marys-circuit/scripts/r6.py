from lib import *
O=sys.argv[1]
d=load(O,6,1)[0]['json'];r=list(map(int,d['terminal']))
for i,j,c in reversed(d['operations']): r[i]-=c*r[j]**2
a1=','.join(map(str,r));chk(a1,d)
d=load(O,6,3)[0]['json'];p=d['p'];X=[x+[1] for x,_ in d['probes']];n=6
M=[]
for c in range(n):
    y=[[b[c]] for _,b in d['probes']]
    while 1:
        ix=random.sample(range(len(X)),n+1);s=solvep([X[i] for i in ix],[y[i] for i in ix],p)
        if s and sum(sum(a*b[0] for a,b in zip(X[i],s))%p!=y[i][0] for i in range(len(X)))<=5:break
    M.append([v[0] for v in s])
o=[]
for t in d['target']: o+=[v[0] for v in solvep([m[:n] for m in M],[[(t[i]-M[i][n])%p] for i in range(n)],p)]
a2=bytes(o).rstrip(b'\0').decode('latin1');chk(a2,d);save(O,6,a1,a2)
