import json, hashlib
M=0xffff
def load(path):
    d=open(path,'rb').read()
    assert d[:6]==b'JGATE4'
    n=int.from_bytes(d[7:11],'little')
    o=json.loads(d[11:11+n].decode())
    prog=d[11+n:]
    return o,prog

def step(op,arg,st,rg,pc):
    st=list(st); rg=list(rg); npc=pc+1
    if op=='PUSH': st.append(arg)
    elif op=='LOAD': st.append(rg[arg%8])
    elif op=='SAVE': rg[arg%8]=st.pop()
    elif op in('ADD','SUB','XOR','AND','OR','MUL'):
        b=st.pop(); a=st.pop()
        r={'ADD':a+b,'SUB':a-b,'XOR':a^b,'AND':a&b,'OR':a|b,'MUL':a*b}[op]
        st.append(r&M)
    elif op=='ROT':
        x=st.pop(); k=arg%16; st.append(((x<<k)|(x>>(16-k)))&M)
    elif op=='DUP': st.append(st[-1])
    elif op=='SWAP': st[-1],st[-2]=st[-2],st[-1]
    elif op=='DROP': st.pop()
    elif op=='NEG': st.append((-st.pop())&M)
    elif op=='SELECT':
        c=st.pop(); b=st.pop(); a=st.pop(); st.append(a if c else b)
    elif op=='JNZ':
        c=st.pop()
        if c: npc=arg
    else: raise ValueError(op)
    return st,rg,npc

def infer(o):
    ops=list(o['possible_operations'])
    maps=[]
    for m in o['modules']:
        cand={}
        for c in m['calibration']:
            opc,arg=c['word']; b=c['before']; a=c['after']
            ok=set()
            for op in ops:
                try:
                    r=step(op,arg,*b)
                except Exception: continue
                if [r[0],r[1],r[2]]==a: ok.add(op)
            cand[opc]=cand.get(opc,set(ops))&ok
        maps.append(cand)
    return maps

def run_all(o,prog,maxsteps=10**6,trace=False):
    maps=infer(o); out=[]; info=[]
    for mi,m in enumerate(o['modules']):
        mp={k:next(iter(v)) for k,v in maps[mi].items()}
        for P in m['programs']:
            base=P['offset']; n=P['words']
            words=[(prog[base+3*i],int.from_bytes(prog[base+3*i+1:base+3*i+3],'little')) for i in range(n)]
            unk=[(i,w) for i,w in enumerate(words) if w[0] not in mp]
            st=list(P['initial_stack']); rg=list(P['initial_registers']); pc=0; steps=0
            while 0<=pc<n:
                opc,arg=words[pc]
                st,rg,pc=step(mp[opc],arg,st,rg,pc); steps+=1
                if steps>maxsteps: raise RuntimeError('loop')
            out.append([st,rg,pc]); info.append((mi,base,steps,unk))
    return out,info

def token(out):
    return hashlib.sha256(json.dumps(out,separators=(',',':')).encode()).hexdigest()

import hmac, base64, zlib, struct
def open_note(nb,n,prev):
    page=nb['pages'][n-1]; assert page['number']==n
    salt=bytes.fromhex(nb['salt'])
    key=hashlib.sha256(prev.encode()+salt).digest()
    body=base64.b64decode(page['body'])
    ks=b''; c=0
    while len(ks)<len(body):
        ks+=hmac.new(key,struct.pack('>HI',n,c),hashlib.sha256).digest(); c+=1
    x=bytes(a^b for a,b in zip(body,ks))
    try: pt=zlib.decompress(x)
    except Exception: return None
    if hashlib.sha256(pt).hexdigest()!=page['sha256']: return None
    return pt
