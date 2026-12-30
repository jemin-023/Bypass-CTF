"""Rebuild committed patient chains -> token -> unlock sealed notes.
Usage: solve.py DB [answer1 answer2 ...]"""
import sqlite3,sys,json,hashlib,hmac,struct,base64,zlib
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda o:json.dumps(o,separators=(',',':'),ensure_ascii=True).encode()
db=sqlite3.connect('file:'+sys.argv[1]+'?mode=ro&immutable=1',uri=True)
rows=db.execute('select id,generation,before,after,patch,crc from patient').fetchall()
good=[r for r in rows if zlib.crc32(r[4].encode())==r[5]]
print('rows',len(rows),'good crc',len(good))
Z='0'*64; final=[]
def walk(i,h,seen):
    """All chains (as patch lists) from hash h back to zero."""
    if h==Z: return [[]]
    if h in seen: return []
    prev={(r[2],r[4].strip()) for r in good if r[0]==i and r[3]==h}
    return [c+[(p,h)] for b,p in prev for c in walk(i,b,seen|{h})]
for i,t in sorted(db.execute('select id,terminal from commits')):
    ok=[]
    for ch in walk(i,t,frozenset()):
        cells=None
        for p,h in ch:
            p=json.loads(p)
            if p[0]=='base': cells=list(p[1])
            else: cells[p[1]]+=p[2]
            if H(J(cells))!=h: break
        else: ok.append((cells,len(ch)))
    if len({str(o[0]) for o in ok})!=1: print('PROBLEM',i,ok); continue
    print(i,ok[0]); final.append([i,ok[0][0]])
token=H(J(final)); print('ids',len(final),'token',token)
notes=json.loads(db.execute('select body from sealed_notes').fetchone()[0])
print({k:v for k,v in notes.items() if k!='pages'}); print('pages',[{k:(v if k!='body' else len(v)) for k,v in p.items()} for p in notes['pages']])
import os
salt=bytes.fromhex(notes["salt"]); answers=[token]
while os.path.exists(f"a{len(answers)}.txt"): answers.append(open(f"a{len(answers)}.txt").read())
for a,p in zip(answers,notes['pages']):
    n=p['number']; key=hashlib.sha256(a.encode()+salt).digest(); ct=base64.b64decode(p['body'])
    ks=b''.join(hmac.new(key,struct.pack('>HI',n,c),hashlib.sha256).digest() for c in range(len(ct)//32+1))
    try: pt=zlib.decompress(bytes(x^y for x,y in zip(ct,ks)))
    except zlib.error as e: print('NOTE',n,'WRONG ANSWER',repr(a),e); break
    print(f'\n=== NOTE {n} sha_ok={H(pt) in [v for v in p.values()]} len={len(pt)}')
    open(f'note{n}.txt','wb').write(pt)
