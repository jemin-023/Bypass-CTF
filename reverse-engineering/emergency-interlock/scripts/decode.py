import re,json,base64,hashlib,hmac,struct,zlib
import os
L=open(os.environ.get('VCD','/home/Jemin/bench/Emergency_Interlock.vcd')).read()
ctl=json.loads(re.search(r'CONTROL4 (\{.*?\}) \$end',L,re.S)[1])
notes=json.loads(base64.b64decode(re.search(r'\$comment NOTES4 (\S+)',L)[1]))
body=L.split('$enddefinitions $end')[1]
body=re.sub(r'\$comment.*?\$end','',body,flags=re.S)
S={};samples=[];prev=None
def snap():
    if S: samples.append(dict(S))
for ln in body.splitlines():
    ln=ln.strip()
    if not ln or ln[0]=='$': continue
    if ln[0]=='#': snap(); continue
    if ln[0]=='b': v,i=ln[1:].split(); S[i]=int(v,2)
    else: S[ln[1:]]=ln[0]
snap()
edges={m['module']:m for m in ctl['modules']}
words={m:[] for m in edges}
p=None
for s in samples:
    if p and p['!']!=s['!']:
        m=s['%']; e='rising' if s['!']=='1' else 'falling'
        if e==edges[m]['sampling_edge']:
            if s['#']=='1': words[m].append([s['$'],[int(s['&'])]])
            elif s['"']=='1': words[m][-1][1].append(int(s['&']))
    p=s
tok=b''
for m,ws in words.items():
    tr=[w for c,w in ws if c=='1']; da=[w for c,w in ws if c=='0']
    ok=[]
    for t in (0,1):
        for o in('msb','lsb'):
            def dec(w):
                b=[int((w[i]!=w[i+1])==bool(t)) for i in range(len(w)-1)]
                d=b[:8] if o=='msb' else b[:8][::-1]
                return int(''.join(map(str,d)),2),sum(b)%2
            r=[dec(w) for w in tr]
            if [x[0] for x in r]==edges[m]['training_bytes'] and not any(x[1] for x in r): ok.append((t,o,[dec(w) for w in da]))
    print(m,{len(w) for c,w in ws},len(tr),len(da),[(a,b,'parity bad:',sum(x[1] for x in d)) for a,b,d in ok])
    if len(ok)==1: tok+=bytes(x[0] for x in ok[0][2])
token=tok.hex(); print('token',len(tok),token)
print('salt/rule',notes['salt'],notes['rule']); print({k:(v if k not in('pages','rule') else '...') for k,v in notes.items()})
print([(q['number'],{k:v for k,v in q.items() if k!='body'},len(q['body'])) for q in notes['pages']])
def unseal(n,ans):
    pg=notes['pages'][n-1]; key=hashlib.sha256(ans.encode()+bytes.fromhex(notes['salt'])).digest()
    c=base64.b64decode(pg['body']); ks=b''; i=0
    while len(ks)<len(c): ks+=hmac.new(key,struct.pack('>HI',n,i),hashlib.sha256).digest(); i+=1
    return zlib.decompress(bytes(a^b for a,b in zip(c,ks)))
if __name__=='__main__':
    pass
