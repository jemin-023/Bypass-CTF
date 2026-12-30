import sys;sys.path.insert(0,'/tmp/s')
import json,os,itertools,zlib
from ws import dec
from fdauto import solve1
from g import summ
def main(i,prev):
  while 1:
    try:p=dec(i,prev)
    except Exception as e:print('DECFAIL',i,e);return
    open(f'/tmp/wsr/{i}','wb').write(p)
    try:J=json.loads(p)
    except Exception:print('END',i,p[:400]);return
    if 'cases' not in J:print('END',i,p[:2000]);return
    A=[];need=0
    for k,rec in enumerate(J['cases']):
      f=f'/tmp/wsr/a{i}_{k}'
      if os.path.exists(f):A.append(json.load(open(f)));continue
      r=solve1(rec);A.append(r)
      if r:json.dump(r,open(f,'w'))
      print(i,rec['record'],'UNKNOWN' if not r else [str(z)[:60] for z in r][:3])
      if not r:need=1;print('##',rec['record'])
    if need:return
    for cb in itertools.product(*A):
      q='\n'.join(cb)
      try:dec(i+1,q) if i<19 else None
      except Exception:continue
      prev=q;open(f'/tmp/wsr/prev{i+1}','w').write(q);break
    else:print('FAILED',i);return
    if i==19:print('LAST prev',prev[:300]);return
    i+=1
if __name__=='__main__':
  i=int(sys.argv[1]);prev=open(f'/tmp/wsr/prev{i}').read() if i>1 else 'DISPATCH-49B3DB2155283054E44965D0376B2853CB38D65D00662998'
  main(i,prev)
