import json,numpy as np,hashlib
d=json.load(open('pages/page14.txt'));o=d['evidence'][0]['json'];L=89;al=o['alphabet']
T=np.array(o['pilot'],float).reshape(32,L);R=np.array(o['recording'],float).reshape(-1,L)
Tn=T/np.linalg.norm(T,axis=1,keepdims=True)
C=R@Tn.T;idx=C.argmax(1);srt=np.sort(C,1)
print(len(R),'margin min',np.min(srt[:,-1]-srt[:,-2]),np.min(srt[:,-1]/np.linalg.norm(R,axis=1)))
m=''.join(al[i] for i in idx);print(m,hashlib.sha256(m.encode()).hexdigest()==o['answer_sha256']);open('a14.txt','w').write(m)
nr=srt[:,-1]/np.linalg.norm(R,axis=1);print(np.round(nr,2))
print(np.round(np.linalg.norm(T,axis=1)),np.round(np.linalg.norm(R,axis=1)))
# self-similarity of pilot templates
G=Tn@Tn.T;np.fill_diagonal(G,0);print('max cross',G.max())
