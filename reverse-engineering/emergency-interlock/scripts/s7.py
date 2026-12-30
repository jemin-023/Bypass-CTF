import json,subprocess,sys
g=json.load(open('note7.json'))['evidence'][0]['json'];W=g['width'];M=(1<<W)-1
rl=lambda x,k:((x<<k)|(x>>(W-k)))&M if k%W else x
def F(B,rule):
    L=rl(B,1);R=rl(B,W-1);o=0   # left neighbour of bit i is bit i-1
    for idx in range(8):
        if rule>>idx&1:
            o|=(L if idx&4 else ~L)&(B if idx&2 else ~B)&(R if idx&1 else ~R)
    return o&M
def fwd(a,b,r,n):
    for _ in range(n):a,b=b,a^F(b,r)
    return a,b
def back(a,b,r,n):
    for _ in range(n):a,b=b^F(a,r),a
    return a,b
for r in range(256):
    ks=set(range(W))
    for t in g['calibration']:
        a,b=fwd(*t['initial'],r,t['steps']);ea,eb=t['exported']
        ks={k for k in ks if rl(a,k)==ea and rl(b,k)==eb}
        if not ks:break
    for k in ks:   # k = integer rotate-left amount; list-left rotation is W-k
        a,b=(rl(x,(W-k)%W) for x in g['exported_terminal'])
        i=back(a,b,r,g['main_steps']);assert fwd(*i,r,g['main_steps'])==(a,b)
        for v,e in ((k,'int'),((W-k)%W,'list')):
            open(f'a7_{e}.txt','w').write(f'{r},{v},{i[0]},{i[1]}');print(e,r,v,i)
