import json,base64,itertools,struct,zlib
d=json.load(open('pages/page17.txt'));p=257
G={}
for e in d['evidence'][1:]:
    sid=e['name'].split('/')[1][:-4];b=base64.b64decode(e['base64'])
    tag=b[:10];x=b[10];vals=struct.unpack('>20H',b[11:51])
    G.setdefault(tag,[]).append((sid,x,vals))
print(len(G),[len(v) for v in G.values()])
def interp(pts):  # returns coeffs constant first, degree len-1
    n=len(pts);coef=[0]*n
    for i,(xi,yi) in enumerate(pts):
        num=[1];den=1
        for j,(xj,_) in enumerate(pts):
            if j==i: continue
            num=[( (num[k-1] if k>0 else 0) - xj*(num[k] if k<len(num) else 0))%p for k in range(len(num)+1)]
            den=den*(xi-xj)%p
        f=yi*pow(den,p-2,p)%p
        for k in range(n): coef[k]=(coef[k]+f*num[k])%p
    return coef
def ev(c,x): return sum(ci*pow(x,k,p) for k,ci in enumerate(c))%p
chunks={};bad=[]
for tag,sh in G.items():
    found=None
    for drop in itertools.combinations(range(len(sh)),2):
        keep=[s for i,s in enumerate(sh) if i not in drop]
        rows=[]
        ok=True
        for col in range(20):
            pts=[(s[1],s[2][col]) for s in keep]
            c=interp(pts[:8])
            if any(ev(c,x)!=y for x,y in pts[8:]) or any(ci>255 for ci in c[:8]): ok=False;break
            rows.append(c[:8])
        if ok: found=(drop,rows);break
    drop,rows=found;bad+=[sh[i][0] for i in drop]
    data=bytes(rows[col][r] for r in range(8) for col in range(20))
    idx,ln=data[0],data[1];txt=data[2:2+ln];crc=struct.unpack('>I',data[2+ln:6+ln])[0]
    assert crc==zlib.crc32(data[:2+ln]),tag
    chunks[idx]=txt.decode()
print(sorted(chunks))
ans=''.join(chunks[k] for k in sorted(chunks))+'|'+','.join(sorted(bad));print(ans);open('a17.txt','w').write(ans)
