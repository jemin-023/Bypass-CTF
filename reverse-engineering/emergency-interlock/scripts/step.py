# usage: step.py N ANSWERFILE  -> unseal note N with previous answer, save + summarise
import sys,json,io,contextlib,hashlib
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    import decode as D
n=int(sys.argv[1]); ans=open(sys.argv[2]).read().rstrip('\n') if len(sys.argv)>2 else D.token
try: pt=D.unseal(n,ans)
except Exception as e: print('WRONG ANSWER',e); sys.exit(1)
assert hashlib.sha256(pt).hexdigest()==D.notes['pages'][n-1]['sha256']; print('SHA OK',len(pt))
open(f'note{n}.json','wb').write(pt)
try: j=json.loads(pt)
except Exception: print(pt.decode()); sys.exit()
def summ(x,d=0):
    if isinstance(x,dict):
        return {k:summ(v,d+1) for k,v in x.items()}
    if isinstance(x,list): 
        return [summ(v,d+1) for v in x[:3]]+([f'...{len(x)} items'] if len(x)>3 else []) if not all(isinstance(v,(int,float)) for v in x) or len(x)>40 else x
    if isinstance(x,str) and len(x)>600: return x[:300]+f'...[{len(x)} chars]'
    return x
print(j.pop('description',''));print({k:v for k,v in j.items() if k!='evidence'})
for e in j.get('evidence',[]): print('##',json.dumps(summ(e)))
