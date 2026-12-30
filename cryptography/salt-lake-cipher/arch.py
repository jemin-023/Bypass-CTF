import hashlib, zlib, json
def open_entry(hexct,seq,prev,domain=b'AC'):
    ct=bytes.fromhex(hexct)
    ks=hashlib.shake_256(domain+seq.to_bytes(4,'big')+prev.encode()).digest(len(ct))
    try: return zlib.decompress(bytes(a^b for a,b in zip(ct,ks)))
    except zlib.error: return None
