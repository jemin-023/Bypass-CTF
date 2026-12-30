# Clockwork Requiem

**Category:** Reverse Engineering · **Points:** 250

## Challenge Overview

A custom `.cvm` file describing an 80-cell byte machine: an assembler section, 100 sample traces, a stored program and an encrypted archive of 61 records.

## Initial Insight

The instruction set is undocumented, but the traces show inputs and outputs. That is enough to learn the machine, and every instruction it has can be undone.

## Approach (virtual machine reversing)

1. The assembler section fixes how each instruction's three fields are permuted and XOR-masked. We pick the permutation and mask that agree with the most sample pairs.
2. There are seven operations (XOR, ADD, ROL, SWAP, MIX, MUL, XORMIX), so 7! = 5040 ways to assign opcodes. Only one fits the 100 traces, which also fixes the output permutation and masks.
3. Run the stored program backwards from the final cell values to get the dispatch frame. Its CRC matched.
4. Open the 61 records in order.

## Key Derivation & Decryption

```
keystream = SHAKE256("CR" || u32be(n) || previous)
record_n  = zlib.decompress(entry_n XOR keystream)
```

## Decryption Script

The code below is the saved solving code, copied byte for byte. Paths such as `/tmp/...` are the ones used while solving.

**[`cvm.py`](cvm.py)**: decodes the instruction fields and traces, and runs the machine

```python
import pickle,collections,itertools
S=pickle.load(open('/tmp/cr/S.pkl','rb'))
A=S['ASMB'];P=[(A[k:k+3],A[k+3:k+6]) for k in range(0,len(A),6)]
FM=[]
for i in range(3):
  FM.append(max(((sum(l[p]^m==ph[i] for l,ph in P),p,m) for p in range(3) for m in range(256)))[1:])
def dec(ph):
  l=[0]*3
  for i,(p,m) in enumerate(FM):l[p]=ph[i]^m
  return tuple(l)
T=S['TRCE'];TR=[];i=0
while i<len(T):
  c=T[i];bf=T[i+1:i+81];pr=T[i+81:i+81+3*c];ex=T[i+81+3*c:i+161+3*c];i+=161+3*c
  TR.append((list(bf),[dec(pr[k:k+3]) for k in range(0,len(pr),3)],list(ex)))
rol=lambda x,r:((x<<(r%8))|(x>>(8-r%8)))&255 if r%8 else x
NAMES=['XOR','ADD','ROL','SWAP','MIX','MUL','XORMIX']
def step(c,nm,a,b):
  if nm=='XOR':c[a]^=b
  elif nm=='ADD':c[a]=(c[a]+b)&255
  elif nm=='ROL':c[a]=rol(c[a],b)
  elif nm=='SWAP':c[a],c[b]=c[b],c[a]
  elif nm=='MIX':c[a]=(c[a]+c[b])&255
  elif nm=='MUL':c[a]=c[a]*(2*b+1)&255
  elif nm=='XORMIX':c[a]^=c[b]
def run(bf,prog,mp):
  c=list(bf)
  for op,a,b in prog:step(c,mp[op],a,b)
  return c
```

**[`crp.py`](crp.py)**: record decryption

```python
import sys;sys.path.insert(0,'/tmp/s')
import pickle,struct,hashlib,zlib,json
S_=pickle.load(open('/tmp/cr/S.pkl','rb'));AV=S_['ARCV'];EN=[];_i=0
while _i<len(AV):
  _n=struct.unpack('>I',AV[_i:_i+4])[0];EN.append(AV[_i+4:_i+4+_n]);_i+=4+_n
def wop(n,prev):
  c=EN[n-1];k=hashlib.shake_256(b'CR'+struct.pack('>I',n)+prev.encode()).digest(len(c));return zlib.decompress(bytes(x^y for x,y in zip(c,k)))
def tlv(b):
  i=4 if b[:4]==b'CVM4' else 0;R=[]
  while i<len(b):
    t=b[i:i+4];n=struct.unpack('>I',b[i+4:i+8])[0];R.append((t.decode('latin1'),b[i+8:i+8+n]));i+=8+n
  return R
```

**[`crauto.py`](crauto.py)**: chain driver

```python
import sys;sys.path.insert(0,'/tmp/s')
from crp import wop,tlv
import oauto,json,os,itertools,io,contextlib,traceback
from g import summ
def CS():
  d={}
  for f in os.listdir('/tmp/s'):
    if f.startswith('cr_') and f.endswith('.py'):d[open('/tmp/s/'+f).readline()[1:].strip()]=f
  return d
def recs(b):
  T=tlv(b);R=[]
  for k in range(0,len(T),2):
    sp=T[k][1].decode();nm,_,rest=sp.partition('\n');R.append({'record':nm,'specification':rest.strip(),'observations':json.loads(T[k+1][1])})
  return R
def solve1(rec):
  C=CS()
  if rec['record'] in C:
    ns={'__name__':'c'};exec(compile(open('/tmp/s/'+C[rec['record']]).read(),C[rec['record']],'exec'),ns)
    r=ns['solve'](rec['observations']);return oauto.shaf(rec,r if isinstance(r,list) else [r])
  try:
    b=io.StringIO()
    with contextlib.redirect_stdout(b):return oauto.solve(rec)
  except Exception as e:print('reuse err',repr(e)[:200]);return None
def main(i):
  while 1:
    p=open(f'/tmp/crr/{i}','rb').read()
    if not p.startswith(b'CVM4'):print('END',i,p[:400]);return
    A=[];need=0
    for k,rec in enumerate(recs(p)):
      f=f'/tmp/crr/a{i}_{k}'
      if os.path.exists(f):A.append(json.load(open(f)));continue
      r=solve1(rec);A.append(r)
      if r:json.dump(r,open(f,'w'))
      print(i,rec['record'],'UNKNOWN' if not r else [str(z)[:60] for z in r])
      if not r:
        need=1;print('\n##',rec['record'],'\n'+rec['specification'])
        for q in rec['observations']:print(' >>',q.get('name'),*(summ(v)[:3000] for a,v in q.items() if a!='name'))
    if need:return
    for cb in itertools.product(*A):
      try:q=wop(i+1,'\n'.join(cb))
      except Exception:continue
      open(f'/tmp/crr/{i+1}','wb').write(q);break
    else:print('FAILED',i,[str(a)[:200] for a in A]);return
    i+=1
if __name__=='__main__':main(int(sys.argv[1]))
```

> **Not saved:** the code that searched the 5040 opcode orderings and ran the program backwards to get the dispatch key, and the step that splits the `.cvm` file into `S.pkl`.

## Result

The checksum on the dispatch frame matched, and all 61 records opened using puzzle types already seen in earlier challenges.

## Flag

`BYPASS_CTF{clockwork_requiem_f38c7f1ac5e4b2e2c79f95b27d2120c6}`
