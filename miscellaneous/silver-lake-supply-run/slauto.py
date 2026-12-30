import sys,os,json;sys.path.insert(0,'/tmp/s')
from slp import *
def SS():
  d={}
  for f in os.listdir('/tmp/s'):
    if f.startswith('sl_') and f.endswith('.py'):d[open('/tmp/s/'+f).readline()[1:].strip()]=f
  return d
cur=J['first_docket'];n=1
if len(sys.argv)>1:n=int(sys.argv[1]);cur=json.load(open(f'/tmp/sl/{n}'))
while True:
  S=SS()
  if cur['record'] not in S:print('UNKNOWN',n,json.dumps(cur)[:3000]);break
  ns={};exec(open('/tmp/s/'+S[cur['record']]).read(),ns);r=ns['solve'](cur['data'])
  json.dump(r,open(f'/tmp/sl/a{n}','w'))
  if n+1 not in RD:print('LAST',n,r);break
  p=dec(n+1,r)
  if p is None:print('FAIL',n,cur['record'],str(r)[:300]);break
  print(n,cur['record'],str(r)[:80])
  n+=1;open(f'/tmp/sl/{n}','wb').write(p)
  try:cur=json.loads(p)
  except Exception:print('NONJSON',p[:300]);break
