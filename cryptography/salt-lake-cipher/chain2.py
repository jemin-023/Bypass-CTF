import sys, json, re
sys.path.insert(0,'/home/Jemin/bench/crypto/saltlake')
from itertools import product
from arch import open_entry
import solvers2
def fname(rec): return 'c_'+re.sub(r'[^a-z0-9]+','_',rec.lower()).strip('_')
def run(archive, dispatch, outdir=None, verbose=True):
    ents=archive['entries']; prev=dispatch; answers_all=[]
    for k in range(len(ents)):
        pt=open_entry(ents[k],k+1,prev)
        if pt is None: print('FAILED to open entry',k+1); return None
        if outdir: open(f'{outdir}/folio{k+1:02d}.json','wb').write(pt)
        if k==len(ents)-1: return pt.decode()
        f=json.loads(pt); cands=[]
        for c in f['cryptograms']:
            fn=getattr(solvers2,fname(c['record']),None)
            if fn is None:
                print('NEED SOLVER folio',k+1,fname(c['record'])); print(c['specification'])
                for o in c['observations']: print(o['name'],json.dumps(o['json'])[:3000])
                return None
            cs=fn(c)
            hs=[o['json'].get('answer_sha256') for o in c['observations'] if isinstance(o['json'],dict)]
            hs=[h for h in hs if h]
            if hs: cs=[a for a in cs if solvers2.sha(a) in hs]
            if not cs: print('no candidate',k+1,c['record']); return None
            cands.append(cs)
        nxt=None
        for combo in product(*cands):
            pv='\n'.join(combo)
            if k+1<len(ents) and open_entry(ents[k+1],k+2,pv) is not None: nxt=pv; break
        if nxt is None: print('no combo opens folio',k+2); return None
        prev=nxt
        if verbose: print('folio',k+1,'ok:',[a[:60] for a in nxt.split('\n')])
