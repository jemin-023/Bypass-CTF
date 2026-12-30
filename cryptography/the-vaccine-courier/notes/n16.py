import base64, zlib, hashlib
def solve(j):
    card=j['evidence'][0]['json']; B=card['block_bytes']; K=card['data_lanes']
    sh={}
    for e in j['evidence'][1:]:
        raw=base64.b64decode(e['base64']); assert len(raw)==3+B+4
        if zlib.crc32(raw[:3+B])!=int.from_bytes(raw[3+B:],'big'): continue
        st=int.from_bytes(raw[:2],'big'); ln=raw[2]
        assert (st,ln) not in sh; sh[(st,ln)]=raw[3:3+B]
    out=b''
    for st in range(card['stripes']):
        lanes={l:sh[(st,l)] for l in range(K+1) if (st,l) in sh}
        miss=[l for l in range(K+1) if l not in lanes]; assert len(miss)==1
        x=bytearray(B)
        for blk in lanes.values():
            for i,b in enumerate(blk): x[i]^=b
        lanes[miss[0]]=bytes(x)
        out+=b''.join(lanes[l] for l in range(K))
    out=out[:card['size']]
    assert out[card['size']:].strip(b'\0')==b'' and hashlib.sha256(out).hexdigest()==card['archive_sha256']
    return out[256:256+48].decode('ascii')
