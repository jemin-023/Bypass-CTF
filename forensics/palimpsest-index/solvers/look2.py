import zlib,collections
d=open('/root/w/archive.bin','rb').read()
S=[d[i:i+512] for i in range(0,len(d),512)]
def crcpos(s):
    r=[]
    c=0
    for n in range(4,509):
        if zlib.crc32(s[:n])==int.from_bytes(s[n:n+4],'big'): r.append(n)
    return r
c=collections.Counter()
for i,s in enumerate(S):
    m=s[:4]
    if m in(b'CLK2',b'HIX2',b'PLF2',b'PALM'): c[m,str(crcpos(s))]+=1
    if m==b'PLV4': print(i,s)
print(c)
for m in(b'CLK2',b'HIX2'):
    i=[i for i,s in enumerate(S) if s[:4]==m][:2]
    for j in i: print(j,S[j].hex())
bad=0;P=collections.defaultdict(dict);sz=0
for i,s in enumerate(S):
    if s[:4]==b'PLX4':
        q,p,n,z=[int.from_bytes(s[4+2*k:6+2*k],'big') for k in range(4)]
        if z<=496 and zlib.crc32(s[:12+z])==int.from_bytes(s[12+z:16+z],'big'):
            P[q].setdefault(p,[]).append((i,n,s[12:12+z]))
        else: bad+=1
print('bad',bad,len(P))
for q in sorted(P):
    n={x[1] for v in P[q].values() for x in v}
    print(q,n,len(P[q]),max(len(v) for v in P[q].values()),max(len({x[2] for x in v}) for v in P[q].values()))
i=d.find(b'{"edition"');print(i//512,i%512,d[i-100:i+3000])
