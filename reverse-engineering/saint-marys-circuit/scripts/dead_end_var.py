import sys,re,base64,hashlib,hmac,zlib,itertools
raw=open(sys.argv[1]).read();tok=bytes.fromhex(open(sys.argv[2]).read().split()[1])
sealed=re.search(r'SEALED9 (.*?)\$end',raw,re.S).group(1);print(len(sealed),repr(sealed[-40:]))
ct=base64.b64decode(''.join(sealed.split()));print(len(ct))
N=bytes.fromhex('3a4eb4ebf37bd800a10df9fc5ed81527')
mods=[tok[i:i+12] for i in range(0,192,12)]
def delta(m): return bytes(a^b for a,b in zip(m,b'\0'+m))
orig=mods; dl=[delta(m) for m in mods]
full=b''.join(dl);cum=[];p=0
for x in full: p^=x; cum.append(p)
def fwd(m):
    o=[];p=0
    for x in m: o.append(x^p);p=x
    return bytes(o)
cands={'orig':tok,'raw':full,'chain':bytes(cum),'revmods':b''.join(mods[::-1]),'rev':tok[::-1],'interleave':bytes(m[i] for i in range(12) for m in mods),
'bitrev':bytes(int(f'{x:08b}'[::-1],2) for x in tok)}
for n,t in cands.items():
  for kn,s in {'hex':t.hex().encode(),'HEX':t.hex().upper().encode(),'bytes':t,'hexnl':t.hex().encode()+b'\n'}.items():
    for kk,key in {'sha':hashlib.sha256(s).digest(),'shahex':hashlib.sha256(s).hexdigest().encode(),'direct':s}.items():
      for nn,no in {'b':N,'h':N.hex().encode()}.items():
        for c in range(2):
          for en in('big','little'):
            ks=hmac.new(key,no+c.to_bytes(4,en),hashlib.sha256).digest()
            h=bytes(a^b for a,b in zip(ct,ks))
            if h[0]==0x78 and (h[0]*256+h[1])%31==0: print('HIT?',n,kn,kk,nn,c,en,h[:8].hex())
