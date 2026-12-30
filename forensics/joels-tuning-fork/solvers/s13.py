import json,numpy as np,hashlib
d=json.load(open('pages/page13.txt'));o=d['evidence'][0]['json'];B=o['block_samples'];k=o['bin']
def ph(x):
    x=np.array(x,float).reshape(-1,B);return np.angle(np.fft.fft(x,axis=1)[:,k])
def inc(p): return np.round(np.mod(np.diff(p),2*np.pi)/(np.pi/2)).astype(int)%4
pp=ph(o['pilot']);ip=inc(pp)
mp={}
for q,s in zip(ip,o['pilot_text'][1:]): mp.setdefault(q,set()).add(s)
print(mp)
# also check first pilot symbol vs absolute phase
print('pilot abs phase0',pp[0]/(np.pi/2))
m={q:int(next(iter(v))) for q,v in mp.items()}
it=inc(ph(o['target']));sy=[m[q] for q in it]
by=bytes(int(''.join('%d'%(s>>1&1)+'%d'%(s&1) for s in sy[i:i+4]),2) for i in range(0,len(sy),4))
print(by,hashlib.sha256(by.rstrip(b'\0')).hexdigest()==o['answer_sha256'],hashlib.sha256(by).hexdigest()==o['answer_sha256'])
open('a13.txt','wb').write(by)
