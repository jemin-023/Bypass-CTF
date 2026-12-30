import itertools, base64
from collections import Counter
from notes.n01 import vmsolve
def solve(j):
    fx=j['evidence'][0]['json']; ct=j['evidence'][1]['json']
    prog=base64.b64decode(j['evidence'][2]['base64']); term=j['evidence'][3]['json']['exported']
    best=None
    for order in itertools.permutations(range(3)):
        masks=[]; 
        for k in range(3):
            c=Counter(bytes.fromhex(f['packed'])[k]^f['logical'][order[k]] for f in fx['fixtures'])
            masks.append(c.most_common(1)[0][0])
        bad=sum(any(bytes.fromhex(f['packed'])[k]^masks[k]!=f['logical'][order[k]] for k in range(3)) for f in fx['fixtures'])
        if best is None or bad<best[0]: best=(bad,order,masks)
    bad,order,masks=best
    assert bad==fx['faults'], best
    def unpack(bs):
        out=[]
        for i in range(0,len(bs),3):
            l=[0,0,0]
            for k in range(3): l[order[k]]=bs[i+k]^masks[k]
            out.append(l)
        return out
    tr=[{'before':t['before'],'instructions':unpack(bytes.fromhex(t['packed_stream'])),'exported_after':t['exported_after']} for t in ct['traces']]
    mp,ex,r=vmsolve(tr,ct['registers'],unpack(prog),term)
    return '|'.join([r.hex(),','.join(map(str,order)),','.join(map(str,masks)),','.join(map(str,ex)),','.join(f'{k}:{mp[k]}' for k in sorted(mp))])
