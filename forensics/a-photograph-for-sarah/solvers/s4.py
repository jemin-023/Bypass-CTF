import sys,json,os,numpy as np
D=sys.argv[1]; card=json.load(open(D+'/mural-card.json')); S=card['size']; TH=card['threshold']
def ppm(p):
    d=open(p,'rb').read(); parts=d.split(b'\n',3); w,h=map(int,parts[1].split()); return np.frombuffer(parts[3],np.uint8).reshape(h,w,3).astype(int)
tiles={f[:-4]:ppm(os.path.join(D,'tiles',f)) for f in os.listdir(D+'/tiles')}
def edges(a):
    n=a.shape[0]
    top=a[0,1:n-1]; right=a[1:n-1,n-1]; bottom=a[n-1,1:n-1][::-1]; left=a[1:n-1,0][::-1]
    return [top,right,bottom,left]
E={}
for t,a in tiles.items():
    for k in range(4): E[(t,k)]=edges(np.rot90(a,-k))
dark=lambda e:(e<=6).all()
def dist(e1,e2): return int(np.abs(e1-e2[::-1]).sum())
ids=sorted(tiles); sols=[]
grid=[[None]*S for _ in range(S)]; used=set()
def ok(t,k,r,c):
    e=E[(t,k)]
    need=[r==0,c==S-1,r==S-1,c==0]
    for s in range(4):
        if dark(e[s])!=need[s]: return False
    if c>0:
        L=E[grid[r][c-1]]
        if dist(L[1],e[3])>TH: return False
    if r>0:
        U=E[grid[r-1][c]]
        if dist(U[2],e[0])>TH: return False
    return True
def dfs(i):
    if len(sols)>2: return
    if i==S*S: sols.append([row[:] for row in grid]); return
    r,c=divmod(i,S)
    cands=[card['anchor']] if i==0 else [t for t in ids if t not in used]
    for t in cands:
        if i!=0 and t==card['anchor']: continue
        for k in range(4):
            if ok(t,k,r,c):
                grid[r][c]=(t,k); used.add(t); dfs(i+1); used.discard(t); grid[r][c]=None
dfs(0)
print('solutions',len(sols))
s=sols[0]; ans=','.join('%s:%d'%x for row in s for x in row); print(ans)
if len(sols)==1: open('/root/w/a4.txt','w').write(ans)
