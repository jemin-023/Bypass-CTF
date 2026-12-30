import g,sys,json,io,contextlib,os,re
REG={}
def build():
  a=g.ans()
  for i in sorted(map(int,a)):
    if not os.path.exists(f'/tmp/s/s{i}.py'):continue
    for k,x in enumerate(json.load(open(f'/tmp/d/{i}.json'))):REG.setdefault(x['record'],(i,k,x['specification']))
def solve(rec):
  i,k,sp=REG[rec['record']]
  if sp.split('\n')[0]!=rec['specification'].split('\n')[0]:print('SPEC DIFF',rec['record'])
  old=json.load(open(f'/tmp/d/{i}.json'));l=[x['observations'] for x in old];l[k]=rec['observations'];caps=[]
  src=open(f'/tmp/s/s{i}.py').read().replace('from g import *','from g import *\nL=_L;save=_S')
  ns={'_L':lambda n:l,'_S':lambda n,v:caps.append(v[k]),'__name__':'x'}
  buf=io.StringIO()
  try:
    with contextlib.redirect_stdout(buf):exec(compile(src,f's{i}','exec'),ns)
  except Exception as e:
    import traceback;print('ERR',rec['record'],i,k,repr(e),buf.getvalue()[-800:]);traceback.print_exc()
  r=[]
  for c in caps:
    if c not in r:r.append(c)
  # sha check
  for q in rec['observations']:
    h=q.get('json',{}).get('answer_sha256') if isinstance(q.get('json'),dict) else None
    if h:r=[c for c in r if g.sha(c)==h]
  return r
if __name__=='__main__':
  import itertools
  known={}
  i=int(sys.argv[1]);man=sys.argv[2:]
  while 1:
    build();X=json.load(open(f'/tmp/d/{i}.json'));C=[];miss=[]
    for k,x in enumerate(X):
      pf=f'/tmp/d/m{i}_{k}.txt'
      if os.path.exists(pf):C.append([open(pf).read()]);continue
      if x['record'] in REG:c=solve(x);print(i,x['record'],[z[:60] for z in c]);C.append(c)
      else:miss.append((k,x['record']));C.append(None)
      if C[-1] and len(C[-1])==1:open(pf,'w').write(C[-1][0])
    if miss or any(not c for c in C):print('NEED',i,miss);g.show(i);break
    ok=0
    for cb in itertools.product(*C):
      with contextlib.redirect_stdout(io.StringIO()) as b:g.save(i,list(cb))
      if 'OPENED' in b.getvalue() or 'RAW' in b.getvalue():ok=1;print(b.getvalue()[:12] if 'OPENED' in b.getvalue() else b.getvalue());break
    if not ok:print('FAILED',i,[len(c) for c in C]);break
    if 'RAW' in b.getvalue():break
    i+=1
