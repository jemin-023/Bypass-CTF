import sys, json, importlib
sys.path.insert(0,'/home/Jemin/bench/crypto/saltlake')
from lib import *
import solvers
j=json.load(open(sys.argv[1])); outdir=sys.argv[2]
rec=j['first_experiment']; pages={e['number']:e for e in j['sealed_experiments']}
n=1; answers=[]
while True:
    fn=getattr(solvers,'s_'+rec['id'],None)
    if fn is None:
        print('NEED SOLVER for',rec['id']); print(json.dumps(rec)[:6000]); break
    cands=fn(rec['observations']) if 'observations' in rec else fn(rec)
    nxt=pages[n+1]; pt=None
    for c in cands:
        pt=open_page(c,nxt)
        if pt is not None: ans=c; break
    if pt is None: print('NO CANDIDATE VERIFIED for',rec['id'],'cands',str(cands)[:500]); break
    answers.append(ans); n+=1
    open(f'{outdir}/page{n:02d}.txt','wb').write(pt)
    print(rec['id'],'->',canon(ans)[:120])
    if n==45: print('FINAL TOKEN', pt); break
    rec=json.loads(pt)
