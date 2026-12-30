import json,zlib
R=json.load(open('note6.txt'))['evidence'][0]['json']; A=R['alphabet']; N=R['original_length']
def ed(a,b):
    p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        q=[i]
        for j,y in enumerate(b,1): q.append(min(p[j]+1,q[-1]+1,p[j-1]+(x!=y)))
        p=q
    return p[-1]
def nb(s):
    for i in range(len(s)+1):
        for c in A:
            yield s[:i]+c+s[i:]
            if i<len(s): yield s[:i]+c+s[i+1:]
        if i<len(s): yield s[:i]+s[i+1:]
out=[]
for r in sorted(R['records'],key=lambda r:r['index']):
    C=r['copies']; sc=lambda s:sum(ed(s,c) for c in C); beam=sorted(C,key=sc)[:3]; seen=set(beam); hit=None
    for _ in range(5):
        new={x for b in beam for x in nb(b)}-seen; seen|=new
        h=[x for x in new if len(x)==N and zlib.crc32(x.encode())==r['crc32'] and all(ed(x,c)<=2 for c in C)]
        if h: hit=h; break
        beam=sorted(new,key=sc)[:4]
    print(r['index'],hit,flush=True); out.append(hit)
if all(h and len(h)==1 for h in out): open('a6.txt','w').write(''.join(h[0] for h in out))
