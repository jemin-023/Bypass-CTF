import numpy as np,json,zlib
d=json.load(open('pages/page03.txt'));card=d['evidence'][1]['json']
rec=np.load('p3_recording.npy').astype(float);tr=np.load('p3_training.npy').astype(float);fs=8000
nom=np.array([375,450,600,825,1125,1350,1425,1500,1725,1875,1950,2250]);act=nom/0.975
def lab_series(x,W):
    t=np.arange(len(x));E=[]
    for f in act:
        c=np.convolve(x*np.exp(-2j*np.pi*f*t/fs),np.ones(W),'valid');E.append(np.abs(c))
    E=np.array(E);return E[:4].argmax(0)*8+E[4:].argmax(0), E
# training codebook
lt,_=lab_series(tr,600)
book={}
for k,ch in enumerate(card['training_symbols']):
    book[lt[k*624+12]]=ch
print(len(book))
lab,E=lab_series(rec,96)
pw=E.max(0)
runs=[];i=0
while i<len(lab):
    j=i
    while j<len(lab) and lab[j]==lab[i]: j+=1
    runs.append((lab[i],i,j-i,pw[i]));i=j
runs=[r for r in runs if r[2]>150]
# merge adjacent same
m=[]
for r in runs:
    if m and m[-1][0]==r[0]: m[-1]=(r[0],m[-1][1],r[1]+r[2]-m[-1][1],0)
    else: m.append(r)
print([ (book.get(r[0],'?'),r[2]) for r in m])
seq=''.join(book[r[0]]*(2 if r[2]>1100 else 1) for r in m)
print(len(seq),seq)
al=card['alphabet']
sync=card['sync'];assert seq.startswith(sync)
msg=seq[6:70];crc=seq[70:77]
v=0
for c in crc: v=v*32+al.index(c)
print(msg,crc,v,zlib.crc32(msg.encode()))
# codebook
inv={v:k for k,v in book.items()}
pairs=[]
for ch in al:
    l=inv[ch];lo,hi=nom[l//8],nom[4+l%8];pairs.append('%d/%d'%(lo,hi))
ans=msg+'|'+','.join(pairs);print(ans);open('a3.txt','w').write(ans)
