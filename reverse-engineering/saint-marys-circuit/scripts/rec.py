import sys,hashlib,zlib,pickle,struct,os
D,recs=pickle.load(open(sys.argv[1] if sys.argv[1].endswith('pkl') else sys.argv[1]+'/recs.pkl','rb'))
def openrec(n,prev):
    c=recs[n-1];ks=hashlib.shake_256(b'QC'+struct.pack('>I',n)+prev).digest(len(c))
    p=zlib.decompress((int.from_bytes(c,'big')^int.from_bytes(ks,'big')).to_bytes(len(c),'big'))
    assert p[:4]==b'FWR3',p[:20]
    out=[];o=4
    while o<len(p):
        t=p[o:o+4];n2=struct.unpack('>I',p[o+4:o+8])[0];out.append((t,p[o+8:o+8+n2]));o+=8+n2
    return out
if __name__=='__main__':
    n=int(sys.argv[2]);prev=open(sys.argv[3],'rb').read() if len(sys.argv)>3 else D
    for i,(t,b) in enumerate(openrec(n,prev)):
        fn=f'{os.path.dirname(sys.argv[1])}/r{n}_{i}_{t.decode()}';open(fn,'wb').write(b)
        print(fn,len(b));print(b[:6000].decode('utf8','replace'))
