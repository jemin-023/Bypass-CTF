import sys,json,numpy as np
d=json.load(open(sys.argv[1])); A=d['alphabet']; out=''
for ref,a,b in d['scans']:
    ref=np.array(ref); best=None
    for k,sc in enumerate((a,b)):
        sc=np.array(sc)
        for s in range(len(ref)):
            m=int((np.roll(ref,-s)==sc).sum())
            if best is None or m>best[0]: best=(m,k,s)
    out+=A[(best[2]-1)%len(A)] if best[2]-1<len(A) else '?'
    if best[0]!=len(ref)-15 or best[2]-1>=len(A): print('warn',best)
print(out); open('/root/w/a15.txt','w').write(out)
