import json,itertools,zlib
t=json.load(open('note3.json'))['evidence'][0]['json']
tx=[int(c) for c in t['transmitted_bits']];n=len(tx);L=t['lanes']
order=[i for l in range(L) for i in range(l,n,L)]  # order[k]=raw position of tx k
miss=sorted(k for k,v in t['partial_lengths'].items() if v is None)
books=[]
for p in sorted(set(itertools.permutations(t['erased_length_multiset']))):
    ln=dict(t['partial_lengths']);ln.update(zip(miss,p))
    code=0;prev=0;cb={}
    for l,c in sorted((l,c) for c,l in ln.items()):
        code<<=l-prev;prev=l;cb[(l,code)]=c;code+=1
    books.append((p,cb))
def bursts(w): return [(s,l) for l in t['burst_lengths'] for s in range(w[0],w[1]-l+1)]
sol=[]
for b1 in bursts(t['burst_windows'][0]):
  for b2 in bursts(t['burst_windows'][1]):
    x=tx[:]
    for s,l in(b1,b2):
        for i in range(s,s+l):x[i]^=1
    raw=[0]*n
    for k,i in enumerate(order):raw[i]=x[k]
    for p,cb in books:
        o=[];v=l=0
        for b in raw:
            v=v*2+b;l+=1
            c=cb.get((l,v))
            if c is not None:o.append(c);v=l=0
            elif l>9:break
        if l==0 and len(o)==t['plaintext_length'] and zlib.crc32(''.join(o).encode())==t['crc32']:
            sol.append(''.join(o)+f'|{b1[0]}:{b1[1]},{b2[0]}:{b2[1]}|'+','.join(f'{c}:{q}' for c,q in zip(miss,p)))
print(sol);open('a3.txt','w').write(sol[0])
