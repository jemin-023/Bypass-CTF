from lib import *
O=sys.argv[1]
def gm(a,b):
    r=0
    while b:
        if b&1:r^=a
        a<<=1
        if a&256:a^=0x11b
        b>>=1
    return r
MT=[[gm(a,b) for b in range(256)] for a in range(256)];INV=[0]+[MT[a].index(1) for a in range(1,256)]
def sg(A,Y):
    n=len(A[0]);R=[list(a)+[y] for a,y in zip(A,Y)]
    for c in range(n):
        q=next((i for i in range(c,len(R)) if R[i][c]),None)
        if q is None:return None
        R[c],R[q]=R[q],R[c];v=INV[R[c][c]];R[c]=[MT[v][x] for x in R[c]]
        for i in range(len(R)):
            if i!=c and R[i][c]:f=R[i][c];R[i]=[x^MT[f][y] for x,y in zip(R[i],R[c])]
    return [R[i][n] for i in range(n)]
def dot(a,b):
    r=0
    for x,y in zip(a,b):r^=MT[x][y]
    return r
d=load(O,17,1)[0]['json'];M=[]
for c in range(7):
    while 1:
        q=random.sample(d['probes'],8);s=sg([x+[1] for x,_ in q],[y[c] for _,y in q])
        if s and sum(dot(x+[1],s)!=y[c] for x,y in d['probes'])<=11:break
    M.append(s)
o=[]
for t in d['target']:o+=sg([m[:7] for m in M],[t[i]^M[i][7] for i in range(7)])
a1=bytes(o).rstrip(b'\0').decode('latin1');chk(a1,d)
d=load(O,17,3)[0]['json'];p=d['modulus'];N=d['nodes'];w={}
for r in d['readings']:w[r['a'],r['b']]=r['delta'];w[r['b'],r['a']]=-r['delta']%p
a0,v0=d['anchor'];ph={n:v0 if n==a0 else (v0+Counter((w[a0,k]+w[k,n])%p if k!=a0 else w[a0,n] for k in N if k!=n).most_common(1)[0][0])%p for n in N}
bad=sorted(r['id'] for r in d['readings'] if (ph[r['b']]-ph[r['a']]-r['delta'])%p);print(len(bad),d['faults'])
save(O,17,a1,','.join(str(ph[n]) for n in N)+'|'+','.join(bad))
