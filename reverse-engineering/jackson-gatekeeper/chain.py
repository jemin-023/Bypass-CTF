import sys, json, importlib, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vm
def main(path, upto=21, save=None):
    o,p=vm.load(path); out,_=vm.run_all(o,p); prev=vm.token(out)
    nb=o['notebook']
    for n in range(1,22):
        pt=vm.open_note(nb,n,prev)
        if pt is None: print(f'note {n}: failed to open with answer {prev!r}'); return None
        if save:
            os.makedirs(save,exist_ok=True); open(os.path.join(save,f'note{n:02d}.txt'),'wb').write(pt)
        if n==21 or n>upto: return pt
        j=json.loads(pt)
        mod=importlib.import_module(f'notes.n{n:02d}')
        ans=mod.solve(j)
        if isinstance(ans,list):  # several readings of the spec: keep the one that opens the next sealed note
            ok=[a for a in ans if vm.open_note(nb,n+1,a) is not None]
            print(f'note {n}: {len(ans)} candidate answers, {len(ok)} open note {n+1}: {ok}', file=sys.stderr)
            assert len(ok)==1
            ans=ok[0]
        prev=ans
        print(f'note {n}: answer {prev[:120]}', file=sys.stderr)
if __name__=='__main__':
    r=main(sys.argv[1], int(sys.argv[2]) if len(sys.argv)>2 else 21, sys.argv[3] if len(sys.argv)>3 else None)
    print(r.decode() if r else r)
