import sys;sys.path.insert(0,'/tmp/s')
from swp import wop
import re,html
import oauto,json,os,itertools,io,contextlib,traceback
from g import summ
def CS():
  d={}
  for f in os.listdir('/tmp/s'):
    if f.startswith('cr_') and f.endswith('.py'):d[open('/tmp/s/'+f).readline()[1:].strip()]=f
  return d
def recs(b):
  R=[]
  for a in re.findall(r'<article>(.*?)</article>',b.decode(),re.S):
    nm=html.unescape(re.search(r'<h2>(.*?)</h2>',a,re.S).group(1));sp=html.unescape(re.search(r'<pre>(.*?)</pre>',a,re.S).group(1))
    ob=json.loads(re.search(r'<script type="application/json">(.*?)</script>',a,re.S).group(1))
    R.append({'record':nm,'specification':sp.strip(),'observations':ob})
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
    p=open(f'/tmp/swr/{i}','rb').read()
    if b'<article>' not in p:print('END',i,p[:400]);return
    A=[];need=0
    for k,rec in enumerate(recs(p)):
      f=f'/tmp/swr/a{i}_{k}'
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
      open(f'/tmp/swr/{i+1}','wb').write(q);break
    else:print('FAILED',i,[str(a)[:200] for a in A]);return
    i+=1
if __name__=='__main__':main(int(sys.argv[1]))
