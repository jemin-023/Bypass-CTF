import sys
sys.stdout.reconfigure(encoding="utf8")
import json,struct,hashlib,hmac,base64,zlib,os,random,itertools
from collections import Counter,defaultdict
H=os.path.dirname(os.path.abspath(__file__))
J=json.loads(open(os.path.join(H,'Firefly_Infected_Trials.json'),encoding='utf8').read())
def canon(a,s=True): return json.dumps(a,separators=(',',':'),ensure_ascii=True,sort_keys=s)
def dec(n,a):
    pg=[p for p in J['sealed_experiments'] if p['number']==n][0]
    ct=bytes.fromhex(pg['ciphertext'])
    for s in(True,False):
        k=hashlib.sha256(canon(a,s).encode()).digest();ks=b'';c=0
        while len(ks)<len(ct): ks+=hashlib.sha3_256(k+bytes.fromhex(pg['nonce'])+struct.pack('>I',c)).digest();c+=1
        p=bytes(x^y for x,y in zip(ct,ks))
        if hashlib.sha256(p).hexdigest()==pg['digest']: return p
def note(n): return J['first_experiment'] if n==1 else json.loads(open(f'{H}/note{n}.txt',encoding='utf8').read())
def D(n): return note(n)['data']
def show(n):
    s=open(f'{H}/note{n}.txt',encoding='utf8').read()
    try:N=json.loads(s)
    except Exception:print(s[:3000]);return
    for k,v in N.items():
        if k!='data':print(k,':',v)
    for k,v in N['data'].items() if isinstance(N['data'],dict) else [('data',N['data'])]:
        t=json.dumps(v);print('  ',k,type(v).__name__,len(v) if hasattr(v,'__len__') else '',t[:900])
def ans(n,a):
    """a answers note n; opens and stores note n+1"""
    p=dec(n+1,a)
    if p is None: print('WRONG',n,canon(a)[:300]);return False
    open(f'{H}/a{n}.txt','w',newline='').write(canon(a))
    open(f'{H}/note{n+1}.txt','wb').write(p)
    print('OK',n,canon(a)[:200]);show(n+1);return True
