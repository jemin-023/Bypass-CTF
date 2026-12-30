from lib import *
def show(x,d=0,k=''):
    p='  '*d+str(k)+': '
    if isinstance(x,dict) and len(json.dumps(x))>300:
        print(p,'{',len(x)); it=list(x.items())
        for a,b in it[:12]: show(b,d+1,a)
        if len(it)>12: print('  '*d,' ...',len(it))
    elif isinstance(x,list) and len(json.dumps(x))>300:
        print(p,'[',len(x))
        for i,b in enumerate(x[:3]): show(b,d+1,i)
    else: print(p,json.dumps(x)[:400])
N=note(int(sys.argv[1]))
for k,v in N.items(): show(v,0,k) if k!='description' else print(v)
