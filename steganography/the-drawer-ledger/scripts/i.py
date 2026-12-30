import sys,json,hashlib,hmac
J=json.load(open(sys.argv[1]+'/plain.bin'));N=1024
V=[]
for v in J['views']:
    b=bytes.fromhex(v['data']);t=[0]*N
    for j in range(N):t[(v['a']*j+v['b'])%N]=b[j>>3]>>(7-j%8)&1
    V.append(t)
M=[int(sum(z)>=2) for z in zip(*V)];w=M[:];co={}
for d in range(4,-1,-1):
    for m in [m for m in range(N) if m.bit_count()==d]:
        cn=[0]*N
        for x in range(N):cn[x&~m]^=w[x]
        ones=sum(cn[y] for y in range(N) if y&m==0);co[m]=int(2*ones>(N>>d))
    for m,c in co.items():
        if c and m.bit_count()==d:
            for x in range(N):w[x]^=(x&m==m)
print('distance',sum(w),[sum((a^b^e) for a,b,e in zip(M,w,t)) for t in V])
key=hashlib.sha256(json.dumps([[m,co[m]] for m in sorted(co)],separators=(',',':')).encode()).digest();E=J['sealed'];ct=bytes.fromhex(E['ciphertext'])
ks=b''.join(hmac.new(key,i.to_bytes(4,'big'),hashlib.sha256).digest() for i in range(len(ct)//32+1))
pt=bytes(a^b for a,b in zip(ct,ks));print(hashlib.sha256(pt).hexdigest()==E['sha256'],pt)
