import base64, struct, zlib, hashlib
def parse(raw):
    out=[]
    if len(raw)<8: return out
    for rev in 'AB':
        if rev=='A': tag,ordn,L,crc=struct.unpack('<BBHI',raw[:8])
        else: crc,ordn,tag,L=struct.unpack('>IBBH',raw[:8])
        pay=raw[8:]
        if L!=len(pay) or L%2: continue
        w=(tag^(ordn*29))&255; pay=bytes(b^w for b in pay)
        runs=[]; ok=True; exp=bytearray()
        for i in range(0,L,2):
            cnt,val=(pay[i],pay[i+1]) if rev=='A' else (pay[i+1],pay[i])
            if cnt==0: ok=False;break
            exp+=bytes([val])*cnt
        if not ok: continue
        pt=bytearray(); prev=0
        for dlt in exp: prev^=dlt; pt.append(prev)
        pt=bytes(pt)
        if zlib.crc32(pt)==crc: out.append((tag,ordn,crc,pt))
    return out
def solve(j):
    card=j['evidence'][0]['json']; blocks=[]
    for e in j['evidence'][1:]:
        blocks+=parse(base64.b64decode(e['base64']))
    N=card['blocks']; sols=[]
    blocks=list(set(blocks))
    def dfs(pos,tag,chain):
        if len(sols)>5: return
        if pos==N:
            if chain[-1][2]==card['terminal_crc32']:
                arc=b''.join(b[3] for b in chain)
                if hashlib.sha256(arc).hexdigest()==card['archive_sha256']: sols.append(arc)
            return
        for b in blocks:
            if b[0]==tag and b[1]==pos%8: dfs(pos+1,b[2]&255,chain+[b])
    dfs(0,0,[])
    assert len(sols)==1, len(sols)
    return sols[0].decode()
