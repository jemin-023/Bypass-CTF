import json,base64,struct,zlib,hashlib,sys
sys.setrecursionlimit(10000)
d=json.load(open('pages/page15.txt'));card=d['evidence'][0]['json']
frags=[base64.b64decode(e['base64']) for e in d['evidence'][1:]]
cands=[]
for fi,f in enumerate(frags):
    for rev in 'AB':
        if rev=='A': tag,ordn,ln,crc=struct.unpack('<BBHI',f[:8])
        else: crc,ordn,tag,ln=struct.unpack('>IBBH',f[:8])
        pay=f[8:]
        if ln!=len(pay) or len(pay)%2: continue
        w=(tag^(ordn*29))&255;pay=bytes(b^w for b in pay)
        out=bytearray();ok=True
        for i in range(0,len(pay),2):
            c,v=(pay[i],pay[i+1]) if rev=='A' else (pay[i+1],pay[i])
            if c==0: ok=False;break
            out+=bytes([v])*c
        if not ok: continue
        prev=0;pt=bytearray()
        for b in out: prev=b^prev;pt.append(prev)
        if zlib.crc32(pt)==crc: cands.append((fi,rev,tag,ordn,crc,bytes(pt)))
print(len(cands))
N=card['blocks'];sols=[]
def dfs(chain,tag):
    k=len(chain)
    if k==N:
        if chain[-1][4]==card['terminal_crc32']:
            data=b''.join(c[5] for c in chain)
            if hashlib.sha256(data).hexdigest()==card['archive_sha256']: sols.append(data)
        return
    used={c[0] for c in chain}
    for c in cands:
        if c[2]==tag and c[3]==k%8 and c[0] not in used: dfs(chain+[c],c[4]&255)
dfs([],0)
print(len(sols));print(sols[0][:200]);open('a15.txt','wb').write(sols[0])
