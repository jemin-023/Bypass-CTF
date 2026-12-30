import json,numpy as np,zlib
d=json.load(open('pages/page06.txt'));ev={e['name']:e['json'] for e in d['evidence']}
tr=ev['known-experiments.json']['training'];cap=ev['capture.json']
par=[bin(i).count('1')&1 for i in range(32)]
def xs(inp):
    h=0;o=[]
    for b in inp:
        x=(h<<1)|b;o.append(x);h=x&15
    return o
best=[]
for ch in range(3):
    sc={}
    for m in range(1,32):
        for p in (0,1):
            ag=0;tot=0
            for t in tr:
                X=xs([int(c) for c in t['input']]);out=t['output']
                for k,x in enumerate(X):
                    ag+= (par[x&m]^p)==int(out[3*k+ch]);tot+=1
            sc[(m,p)]=ag/tot
    bm=max(sc,key=sc.get);print(ch,bm,sc[bm],sorted(sc.values())[-2]);best.append(bm)
masks=[b[0] for b in best];pols=[b[1] for b in best]
enc=[int(c) for c in cap['encoded']];n=len(enc)//3
INF=10**9;metric=[0]+[INF]*15;paths=[[] for _ in range(16)]
for k in range(n):
    r=enc[3*k:3*k+3];nm=[INF]*16;npth=[None]*16
    for s in range(16):
        if metric[s]>=INF: continue
        for b in (0,1):
            x=(s<<1)|b;ns=x&15
            cost=sum((par[x&masks[c]]^pols[c])!=r[c] for c in range(3))
            if metric[s]+cost<nm[ns]: nm[ns]=metric[s]+cost;npth[ns]=paths[s]+[b]
    metric,paths=nm,npth
bits=paths[0][:-4];print('errors',metric[0],len(bits))
by=bytes(int(''.join(map(str,bits[i:i+8])),2) for i in range(0,len(bits),8))
msg,crc=by[:-4],by[-4:];print(msg,crc==zlib.crc32(msg).to_bytes(4,'big'))
ans=msg.decode()+'|'+','.join(map(str,masks))+'|'+''.join(map(str,pols));print(ans);open('a6.txt','w').write(ans)
