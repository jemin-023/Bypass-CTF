# usage: dec.py  -> walks answers.json as far as it goes, writes pages/NN/*
import hashlib,zlib,pickle,json,os
P=pickle.load(open('/root/w/plx.pkl','rb'));ini=open('/root/w/dispatch.txt','rb').read().decode()
B='/mnt/project-files/ctf/palimpsest-index/'
ans=json.load(open(B+'answers.json')) if os.path.exists(B+'answers.json') else {}
prev=ini;show=None
for q in range(1,62):
    ks=hashlib.shake_256(b'PI'+q.to_bytes(4,'big')+prev.encode()).digest(len(P[q]))
    raw=(int.from_bytes(P[q],'big')^int.from_bytes(ks,'big')).to_bytes(len(ks),'big')
    try: pt=zlib.decompress(raw)
    except Exception as e: print('stage',q,'FAILED: bad previous',e);break
    o=B+'pages/%02d/'%q
    print('stage',q,'ok',len(pt))
    os.makedirs(o,exist_ok=True)
    if pt[:4]!=b'PLR4': open(o+'raw','wb').write(pt);print(pt[:200])
    else:
        p=4;files=[]
        while p<len(pt):
            hl=int.from_bytes(pt[p:p+4],'big');fc=int.from_bytes(pt[p+4:p+8],'big');h=pt[p+8:p+8+hl];p+=8+hl;fs=[]
            for _ in range(fc):
                nl=int.from_bytes(pt[p:p+2],'big');sz=int.from_bytes(pt[p+2:p+6],'big');p+=6
                nm=pt[p:p+nl].decode();p+=nl;fs.append((nm,pt[p:p+sz]));p+=sz
            files.append((h,fs))
        for i,(h,fs) in enumerate(files):
            open(o+'rec%d.json'%i,'wb').write(h)
            for nm,b in fs: open(o+'rec%d_'%i+nm.replace('/','_').replace('..','_'),'wb').write(b)
        show=(q,files)
    if str(q) not in ans: break
    prev=ans[str(q)]
if show:
    for h,fs in show[1]:
        print('HEADER',h.decode()[:6000])
        if len(fs)>6: print('NFILES',len(fs),[f[0] for f in fs][:12]); fs=[f for f in fs if f[0].endswith('json')]+fs[:2]
        for nm,b in fs: print('FILE',nm,len(b),(b[:700] if sum(32<=c<127 or c in(9,10) for c in b[:300])>.9*len(b[:300]) else b[:60]))
