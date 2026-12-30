import csv,json,hashlib,hmac,base64,zlib,struct,os,sys
D=os.path.dirname(os.path.abspath(__file__))
csv.field_size_limit(10**9)
R=list(csv.DictReader(open('C:/Users/TARUN/Downloads/Seraphite_Headcount.csv',encoding='utf-8')))
census=[json.loads(r['data']) for r in R if r['kind']=='census']
nb=json.loads([r for r in R if r['kind']=='notebook'][0]['data'])
def body(n): return base64.b64decode(''.join(r['data'] for r in sorted((r for r in R if r['kind']=='body' and r['index'].split(':')[0]==str(n)),key=lambda r:int(r['index'].split(':')[1]))))
def page(n): return json.loads([r for r in R if r['kind']=='page' and r['index']==str(n)][0]['data'])
def dec(n,prev):
    k=hashlib.sha256(prev.encode()+bytes.fromhex(nb['salt'])).digest(); b=body(n); ks=b''; c=0
    while len(ks)<len(b): ks+=hmac.new(k,struct.pack('>HI',n,c),hashlib.sha256).digest(); c+=1
    p=zlib.decompress(bytes(x^y for x,y in zip(b,ks)))
    assert hashlib.sha256(p).hexdigest()==page(n)['sha256']; return p
def note(n): return json.loads(open(f'{D}/note{n}.txt',encoding='utf-8').read())
def ans(n,a):
    if not isinstance(a,str): a=json.dumps(a,separators=(',',':'))
    try: p=dec(n+1,a)
    except Exception as e: print('WRONG',n,repr(e),a[:200]); return False
    open(f'{D}/a{n}.txt','w',encoding='utf-8',newline='').write(a)
    open(f'{D}/note{n+1}.txt','wb').write(p)
    s=p.decode(); print('OK',n,a[:200]); print(len(s),s[:3500]); 
    if len(s)>3500: print('.....',s[-1200:])
    return True
