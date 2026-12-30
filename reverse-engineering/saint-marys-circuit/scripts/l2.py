import sys,json,re,hashlib,zlib,struct,pickle
raw=open(sys.argv[1]).read()
ctl=json.loads(re.search(r'CONTROL (\{.*?\}) \$end',raw).group(1))
st={};S=[]
for l in raw[raw.index('$enddefinitions'):].split('\n')[1:]:
    if not l or l[0] in '#$': continue
    if l[0]=='b': v,i=l[1:].split(); st[i]=int(v,2)
    else:
        if l=='1A' and st.get('A')==0: S.append((st['B'],st['C'],st['D'],st['E']))
        st['A']=int(l[0])
P=[(r,b) for m,r,b,_ in S if m==0];print(len(P))
# each physical bit = logical bit ^ const
best=[]
for pb in range(8):
    s=sorted(((sum(((b>>pb)&1)==(((r>>lb)&1)^x) for r,b in P),lb,x) for lb in range(8) for x in(0,1)),reverse=True)
    print(pb,s[:3]); best.append(s[0])
def dec(b): return sum((((b>>pb)&1)^best[pb][2])<<best[pb][1] for pb in range(8))
D=bytes(dec(b) for m,_,b,_ in S if m==1)
print(len(D),D,zlib.crc32(D)==ctl['anchor_crc32'])
A=b''.join(e.to_bytes(32,'big') for m,_,_,e in S if m==2)[:ctl['archive_bytes']]
recs=[];o=0
while o<len(A):
    n=struct.unpack('>I',A[o:o+4])[0]; recs.append(A[o+4:o+4+n]); o+=4+n
print([len(r) for r in recs],len(recs),o==len(A))
pickle.dump((D,recs),open(sys.argv[2],'wb'))
