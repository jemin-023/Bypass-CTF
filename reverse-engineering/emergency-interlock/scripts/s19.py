import json,base64,zlib,io,wave,itertools,numpy as np
E={e['name']:e.get('json') or base64.b64decode(e['base64']) for e in json.load(open('note19.json'))['evidence']}
c=E['terminal-card.json'];AL=c['alphabet'];FR=c['nominal_frequency_candidates']
def rd(b):
    w=wave.open(io.BytesIO(b));return w.getframerate(),w.getnchannels(),np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)
sr,ch,tr=rd(E['training.wav']);_,_,rec=rd(E['recording.wav']);D=len(tr)//32
print(sr,ch,len(tr),D,len(rec));k=D/c['nominal_training_samples'];print('clock',k)
def amps(x,k,trim=0):
    t=np.arange(len(x));F=np.exp(-2j*np.pi*np.outer(np.array(FR)/k/sr,t));w=np.hanning(len(x));return abs(F@(x*w))/w.sum()*2
# verify the clock scan
def conc(k):
    s=0
    for i in range(32):
        a=np.sort(amps(tr[i*D:(i+1)*D],k)**2);s+=a[-2:].sum()
    return s
print(sorted(((conc(q),round(q,4)) for q in np.arange(.94,1.0601,.0025)),reverse=True)[:4],conc(1/k))
book={}
marg=9
for i,s in enumerate(c['training_symbols']):
    a=amps(tr[i*D:(i+1)*D],k);o=np.argsort(a)[::-1];book[s]=tuple(sorted(int(z) for z in o[:2]));marg=min(marg,a[o[1]]/a[o[2]])
print('margin',marg,'distinct',len(set(book.values())))
inv={v:s for s,v in book.items()}
n=6+c['payload_symbols']+7;sols={}
# cumulative demod for fast windows
t=np.arange(len(rec));C=np.c_[np.zeros(len(FR)),np.cumsum(rec*np.exp(-2j*np.pi*np.outer(np.array(FR)/k/sr,t)),axis=1)]
def dec(st,durs):
    p=st;out='';sc=0
    for d in durs:
        g=d//16;a=abs(C[:,p+d-g]-C[:,p+g])/(d-2*g);o=np.argsort(a)[::-1]
        out+=inv.get(tuple(sorted((int(o[0]),int(o[1])))),'?');sc+=a[o[0]]+a[o[1]];p+=d
    return out,sc
res=[]
for dl in c['actual_duration_delta_candidates']:
    for sh in sorted({D,D-dl,D-dl//2,D+dl//2}):
        for order in((sh,sh+dl),(sh+dl,sh)):
            durs=[order[i%2] for i in range(n)]
            for st in range(c['start_interval'][0],c['start_interval'][1]+1,20):
                if st+sum(durs)>len(rec):break
                o,sc=dec(st,durs)
                if o.startswith(c['sync']):res.append((round(sc),st,order,dl,o))
res.sort(reverse=True);print(len(res))
for r in res[:4]:print(r)
for r in res:
    o=r[4];m=o[6:70];d=o[70:]
    if '?' in m+d:continue
    v=0
    for q in d:v=v*32+AL.index(q)
    if v==zlib.crc32(m.encode()):
        print('CRC OK',r);open('a19.txt','w').write(m+'|'+','.join(f'{FR[book[s][0]]}/{FR[book[s][1]]}' for s in AL));break
