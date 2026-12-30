import sys;sys.path.insert(0,'/tmp/s')
import json,os,io,contextlib
from omn import dec,PG
import fdauto,oauto
import glob
def solve(note):
  for f in glob.glob('/tmp/s/om_*.py'):
    key=open(f).readline()[1:].strip()
    if key in note['description']:
      ns={};exec(open(f).read(),ns);r=ns['solve'](note['evidence']);return r if isinstance(r,list) else [r]
  rec={'record':note.get('record',note.get('title','')),'specification':note['description'],'observations':note['evidence']}
  r=fdauto.solve1(rec)
  return r
def main(i,prev):
  while 1:
    p=dec(i,prev);open(f'/tmp/omr/{i}','wb').write(p)
    try:J=json.loads(p)
    except Exception:print('END',i,p[:300]);return
    f=f'/tmp/omr/a{i}'
    if os.path.exists(f):r=json.load(open(f))
    else:
      r=solve(J)
      if r:json.dump(r,open(f,'w'))
    print(i,J['description'][:70],'->',[str(z)[:50] for z in r][:3] if r else 'UNKNOWN')
    if not r:return
    for c in r:
      try:dec(i+1,c) if i<len(PG) else None
      except Exception:continue
      prev=c;open(f'/tmp/omr/prev{i+1}','w').write(c);break
    else:print('FAILED',i);return
    if i==len(PG):print('LAST');return
    i+=1
if __name__=='__main__':
  i=int(sys.argv[1]);main(i,open(f'/tmp/omr/prev{i}').read() if i>1 else open('/tmp/om/token').read())
