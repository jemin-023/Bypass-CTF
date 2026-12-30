import json, hashlib, hmac
def _w(e):
    bank,mode,rho,a,b,src,dst,tag,g,area=e
    return area,(bank+1)*(area+19*tag+7*g+11*src+13*dst)
def find_routes(allE,meta,split=14):
    """Meet-in-the-middle: forward over banks [0,split), backward DFS over [split,24)."""
    rt=meta['route']; c1,c2=rt['checks']; m1,m2=c1['modulus'],c2['modulus']
    fwd={}
    def dfs_f(b,node,s1,s2,path):
        if b==split:
            fwd.setdefault((node,s1,s2),[]).append(tuple(path)); return
        for i,e in enumerate(allE[b]):
            if (b==0 and e[5]!=rt['start']) or (b>0 and e[5]!=node): continue
            w1,w2=_w(e); dfs_f(b+1,e[6],(s1+w1)%m1,(s2+w2)%m2,path+[i])
    dfs_f(0,None,0,0,[])
    hits=[]
    def dfs_b(b,node,s1,s2,path):
        # path holds edges for banks b+1..23 (reversed); node = required destination of bank b edge
        if b<split:
            key=(node,(c1['value']-s1)%m1,(c2['value']-s2)%m2)
            for fp in fwd.get(key,[]):
                hits.append([allE[k][i] for k,i in enumerate(fp)]+[allE[split+k][i] for k,i in enumerate(reversed(path))])
            return
        for i,e in enumerate(allE[b]):
            if e[6]!=node: continue
            w1,w2=_w(e); dfs_b(b-1,e[5],(s1+w1)%m1,(s2+w2)%m2,path+[i])
    dfs_b(23,rt['finish'],0,0,[])
    return hits, sum(len(v) for v in fwd.values())
def decrypt(material,meta):
    ser=json.dumps(material,separators=(',',':'),ensure_ascii=True)
    key=hashlib.sha256(ser.encode()).digest()
    ct=bytes.fromhex(meta['sealed_audit']['ciphertext_hex'])
    ks=bytearray(); c=0
    while len(ks)<len(ct):
        ks+=hmac.new(key,c.to_bytes(4,'big'),hashlib.sha256).digest(); c+=1
    pt=bytes(x^y for x,y in zip(ct,ks))
    return pt, hashlib.sha256(pt).hexdigest()==meta['sealed_audit']['plaintext_sha256']
