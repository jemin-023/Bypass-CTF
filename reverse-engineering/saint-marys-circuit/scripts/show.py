import sys,json,pickle
from rec import openrec
def sm(o,d=0,k=''):
    p='  '*d+(k+': ' if k else '')
    if isinstance(o,dict):
        print(p+'{');[sm(v,d+1,str(a)) for a,v in o.items()]
    elif isinstance(o,list):
        s=json.dumps(o)
        if len(s)<700: print(p+s)
        else:
            print(p+f'list[{len(o)}]')
            if all(isinstance(x,dict) and 'name' in x for x in o): [sm(v,d+1) for v in o]
            else:
              for v in o[:3]: print('  '*(d+1)+json.dumps(v)[:500])
    else: s=json.dumps(o);print(p+s[:600]+(f'...({len(s)})' if len(s)>600 else ''))
O=sys.argv[1];n=int(sys.argv[2])
for i,(t,b) in enumerate(openrec(n,open(O+f'/a{n-1}','rb').read())):
    fn=f'{O}/r{n}_{i}_{t.decode()}';open(fn,'wb').write(b);print('=====',fn,len(b))
    if t==b'SPEC': print(b.decode())
    else: sm(json.loads(b))
