import sys;sys.path.insert(0,'/root')
from lib import *
import zlib
o=load(24,0,'card.json');d=open(B+'pages/24/rec0_film.ppm','rb').read();hd=d.split(b'\n',3);w,h=map(int,hd[1].split());px=hd[3][0::3]
sh=[v for k,v in o.items() if 'shift' in k][0];nb=[]
for y in range(h):
    r=px[y*w:y*w+w];s=sh[y]%w;r=r[w-s:]+r[:w-s]
    nb+=[min(o['calibration'],key=lambda c:min(abs(v-t) for t in c['samples']))['nibble'] for v in r]
out=bytes(nb[i]<<4|nb[i+1] for i in range(0,len(nb)-1,2))[:o['size']];print(sh,hashlib.sha256(out).hexdigest()==o['archive_sha256'])
c=load(24,1,'chronology.json');E=c['events'];print({k:v for k,v in c.items() if k not in('events','precedence')});pre=c['precedence']
gk=[k for k in c if 'group' in k][0];N=24
aft={e:[] for e in E};bef={e:[] for e in E}
for a,b in pre: aft[a].append(b);bef[b].append(a)
def clo(e,g,m):
    if e not in m: 
        s=set()
        for x in g[e]: s|={x}|clo(x,g,m)
        m[e]=s
    return m[e]
ma,mb={},{};lo={e:len(clo(e,bef,mb)) for e in E};hi={e:N-1-len(clo(e,aft,ma)) for e in E}
G=[]
for g in c[gk]:
    M=sorted(g.get('members') or g.get('events') or [v for v in g.values() if isinstance(v,list)][0]);S,W=g['slot_sum'],g['weighted'];L=[]
    for a in range(lo[M[0]],hi[M[0]]+1):
        for b in range(lo[M[1]],hi[M[1]]+1):
            if b==a: continue
            # c+d=S-a-b ; 3c+4d=W-a-2b
            r=S-a-b;q=W-a-2*b;dd=q-3*r;cc=r-dd
            if len({a,b,cc,dd})<4: continue
            p=dict(zip(M,(a,b,cc,dd)))
            if all(lo[k]<=v<=hi[k] for k,v in p.items()) and all(p[y]>v for x,v in p.items() for y in ma[x] if y in p): L.append(p)
    G.append(L)
print([len(g) for g in G]);sols=[];bad=0
def go(L,p):
    global bad
    if not L:
        o=','.join(sorted(E,key=p.get))
        if zlib.crc32(o.encode())==crc: sols.append(o)
        else: bad+=1
        return
    i=min(range(len(L)),key=lambda i:len(L[i]))
    for q in L[i]:
        us=set(q.values());R=[]
        for j,l in enumerate(L):
            if j==i: continue
            t=[z for z in l if not us&set(z.values()) and all((y not in ma[x] or z[y]>v) and (y not in mb[x] or z[y]<v) for x,v in q.items() for y in z)]
            if not t: break
            R.append(t)
        else: go(R,{**p,**q})
crc=[v for k,v in c.items() if 'crc' in k][0]
go(G,{});print(sols,bad);trysave(24,[out[256:304].decode(),sols])
