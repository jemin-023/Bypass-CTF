from olp import *
import auto,contextlib,io,traceback
auto.build();NR={}
for i in range(1,21):
  if os.path.exists(f'/tmp/s/n{i}.py'):NR[json.load(open(f'/tmp/n/{i}'))['description'].split('\n')[0]]=i
BY={sp.split('\n')[0]:r for r,(i,k,sp) in auto.REG.items()}
WS={}  # record name -> script w_*.py defining solve(obs)
for f in os.listdir('/tmp/s'):
  if re.match(r'w_.*\.py$',f) if (re:=__import__('re')) else 0:
    WS[open('/tmp/s/'+f).readline()[1:].strip()]=f
def shaf(rec,r):
  for q in rec['observations']:
    h=q['json'].get('answer_sha256') if isinstance(q.get('json'),dict) else None
    if h:r=[c for c in r if sha(c)==h]
  return r
def solve(rec):
  d=rec['specification'].split('\n')[0]
  if rec['record'] in WS:
    ns={'__name__':'w'};exec(compile(open('/tmp/s/'+WS[rec['record']]).read(),WS[rec['record']],'exec'),ns)
    r=ns['solve'](rec['observations']);r=r if isinstance(r,list) else [r]
  elif d in BY:r=auto.solve({**rec,'record':BY[d]})
  elif d in NR:
    i=NR[d];cap=[];src=open(f'/tmp/s/n{i}.py').read().replace('from nb import *','from nb import *\nNL=_N;nsave=_S;nop=_P')
    def P(n,a):cap.append(a);return b''
    b=io.StringIO()
    try:
      with contextlib.redirect_stdout(b):exec(compile(src,f'n{i}','exec'),{'__name__':'__main__','_N':lambda n:{'evidence':rec['observations']},'_S':lambda n,a:cap.append(a),'_P':P})
    except Exception:traceback.print_exc();print(b.getvalue()[-500:])
    r=cap
  else:return None
  return shaf(rec,list(dict.fromkeys(r)))
def main(i):
  while 1:
    p=open(f'/tmp/o/{i}','rb').read()
    try:x=json.loads(p)
    except Exception:print('END',i,p[:500]);return
    A=[];need=0
    for k,c in enumerate(x.get('cases') or x.get('cryptograms') or next(v for v in x.values() if isinstance(v,list))):
      f=f'/tmp/o/a{i}_{k}'
      if os.path.exists(f):A.append(json.load(open(f)));continue
      r=solve(c);A.append(r)
      if r:json.dump(r,open(f,'w'))
      print(i,c['record'],'UNKNOWN' if r is None else [z[:50] for z in r])
      if not r:
        need=1;print('\n##',c['record'],'\n'+c['specification'])
        for q in c['observations'][:9]:print(' >>',q.get('name'),*(summ(v)[:3500] for a,v in q.items() if a!='name'))
    if need:return
    for cb in itertools.product(*A):
      try:q=wop(i+1,'\n'.join(cb))
      except zlib.error:continue
      open(f'/tmp/o/{i+1}','wb').write(q);break
    else:print('FAILED',i,A if len(str(A))<1000 else [len(a) for a in A]);return
    i+=1
if __name__=='__main__':main(int(sys.argv[1]))
