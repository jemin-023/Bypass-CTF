import json,sys
d=json.load(open(sys.argv[1])); L=int(sys.argv[2]) if len(sys.argv)>2 else 500
print({k:v for k,v in d.items() if k!='evidence'})
def s(o,p=''):
    if isinstance(o,dict):
        if len(json.dumps(o))<L: print(p,json.dumps(o)); return
        for k,v in list(o.items())[:12]: s(v,p+'/'+str(k))
        if len(o)>12: print(p,'... keys',len(o))
    elif isinstance(o,list):
        if len(json.dumps(o))<L: print(p,json.dumps(o)); return
        print(p,'list',len(o))
        for v in o[:4]: print('   ',json.dumps(v)[:L])
    else: print(p,str(o)[:L*4])
for e in d.get('evidence',[]): print('##',e['name'],[k for k in e]); [s(v,k) for k,v in e.items() if k!='name']
