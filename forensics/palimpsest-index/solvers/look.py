import collections,zlib,sys
d=open('/root/w/archive.bin','rb').read()
print(d[:1536])
S=[d[i:i+512] for i in range(0,len(d),512)]
def ok(s): return zlib.crc32(s[:508])==int.from_bytes(s[508:],'big')
c=collections.Counter()
runs=[];prev=None
for i,s in enumerate(S):
    m=s[:4]; k=(m if all(32<=b<127 for b in m) else b'?',ok(s)); c[k]+=1
    if k!=prev: runs.append((i,k)); prev=k
print(c.most_common(40)); print(len(runs),runs[:60]); print(runs[-20:])
