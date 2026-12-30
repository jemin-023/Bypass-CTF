import json,hashlib
D=json.load(open('note15.txt'))['evidence'][0]['json']; F={k:bytes.fromhex(v) for k,v in D['initial'].items()}; J=sorted(D['journal'],key=lambda e:e[0]); C={}
print({e[1]:e for e in J}, len({e[0] for e in J})==len(J), J[0][0],J[-1][0])
for e in J:
    op=e[1]
    if op=='xor': b=bytearray(F[e[2]]); [b.__setitem__(e[3]+i,b[e[3]+i]^x) for i,x in enumerate(bytes.fromhex(e[4]))]; F[e[2]]=bytes(b)
    elif op=='rename': F[e[3]]=F.pop(e[2])
    elif op=='checkpoint': C[e[2]]=dict(F)
    elif op=='rollback': F=dict(C[e[2]])
    else: raise SystemExit(e)
A=F[D['target']].hex(); ok=hashlib.sha256(A.encode()).hexdigest()==D['answer_sha256']; print(ok,A)
if ok: open('a15.txt','w').write(A)
