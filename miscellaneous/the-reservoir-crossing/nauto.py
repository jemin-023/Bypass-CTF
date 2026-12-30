from nb import *
import auto,contextlib,io,os
auto.build();BY={sp.split('\n')[0]:r for r,(i,k,sp) in auto.REG.items()}
i=int(sys.argv[1])
while 1:
  x=NL(i);d=x['description'].split('\n')[0]
  if d not in BY:
    print('NEED',i);nshow(i)
    for e in x['evidence'][:9]:print('>>',e.get('name'),*(summ(v)[:3500] for k,v in e.items() if k!='name'))
    break
  c=auto.solve({'record':BY[d],'specification':x['description'],'observations':x['evidence']});print(i,BY[d],[z[:70] for z in c]);ok=0
  for z in c:
    with contextlib.redirect_stdout(io.StringIO()) as b:ok=nsave(i,z)
    if ok:break
  if not ok:print('FAILED',i);break
  i+=1
  if i>21:break
  if i==21:print(open('/tmp/n/21').read());break
