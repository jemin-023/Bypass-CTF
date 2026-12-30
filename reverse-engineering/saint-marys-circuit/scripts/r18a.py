from lib import *
import numpy as np,base64,io,wave
O=sys.argv[1]
d=load(O,18,1)[0]['json'];p=d['p'];A=[];Y=[]
for xs,ys in d['probes']:
    k=1;c=0  # S_i = k*S + c
    for x,y in zip(xs,ys):
        A.append([x,1,k]);Y.append([(y-c)%p]);k=3*k%p;c=(3*c+5*x+y)%p
s=solvep(A,Y,p);print(s);a,b,S=[v[0] for v in s];o=[]
for y in d['target']:x=(y-b-S)*pow(a,-1,p)%p;o.append(x);S=(3*S+5*x+y)%p
a1=bytes(o).decode('latin1');chk(a1,d);open(O+'/a18_1','w').write(a1)
D=load(O,18,3);c=D[1]['json']
def wav(x):
    w=wave.open(io.BytesIO(base64.b64decode(x['base64'])));print(w.getparams());return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)
R=wav(D[0]);T=wav(D[2]);n=len(T)//32;f=n/c['nominal_training_samples'];print(n,f)
F=np.array(c['nominal_frequency_candidates'])
def E(seg):
    t=np.arange(len(seg));return np.abs(np.exp(-2j*np.pi*np.outer(F/f/8000,t))@(seg*np.hanning(len(seg))))/len(seg)
cb={}
for i,s in enumerate(c['training_symbols']):
    e=E(T[i*n:(i+1)*n]);q=np.argsort(-e);cb[s]=tuple(sorted(int(F[j]) for j in q[:2]));print(s,cb[s],np.round(e[q[:4]]))
print(len(set(cb.values())),len(cb))
np.savez(O+'/w18.npz',R=R,f=f);json.dump(cb,open(O+'/cb18.json','w'))
r=np.abs(R).reshape(-1)[:len(R)//50*50].reshape(-1,50).mean(1);print(np.round(r[:30]),np.round(r[-30:]))
