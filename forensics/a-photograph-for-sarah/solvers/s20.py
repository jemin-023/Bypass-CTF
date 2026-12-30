import sys,json,zlib
d=json.load(open(sys.argv[1])); A=d['alphabet']; L=d['original_length']
def ed(a,b):
    prev=list(range(len(b)+1))
    for i,ca in enumerate(a,1):
        cur=[i]
        for j,cb in enumerate(b,1): cur.append(min(prev[j]+1,cur[j-1]+1,prev[j-1]+(ca!=cb)))
        prev=cur
    return prev[-1]
out={}
for rec in d['records']:
    found=set()
    for cp in rec['copies']:
        if len(cp)==L+1: vers={cp[:i]+cp[i+1:] for i in range(len(cp))}
        elif len(cp)==L-1: vers={cp[:i]+ch+cp[i:] for i in range(len(cp)+1) for ch in A}
        else: continue
        for v in vers:
            for i in range(L):
                for ch in A:
                    c=v[:i]+ch+v[i+1:]
                    if zlib.crc32(c.encode())==rec['crc32'] and all(ed(c,x)<=2 for x in rec['copies']): found.add(c)
        if found: break
    print(rec['index'],found); assert len(found)==1
    out[rec['index']]=found.pop()
ans=''.join(out[i] for i in sorted(out)); print(ans); open('/root/w/a20.txt','w').write(ans)
