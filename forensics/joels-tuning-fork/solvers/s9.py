import json,itertools,hashlib
d=json.load(open('pages/page09.txt'));o=d['evidence'][0]['json']
P=o['probes']
for pm in itertools.permutations(range(7)):
    f={};g={};ok=True
    for pl,ci in P:
        for b in range(0,len(pl),7):
            for i in range(7):
                a=pl[b+i];c=ci[b+pm[i]]
                if f.setdefault(a,c)!=c or g.setdefault(c,a)!=a: ok=False;break
            if not ok:break
        if not ok:break
    if ok:
        t=o['target'];out=''
        for b in range(0,len(t),7):
            blk=['?']*7
            for i in range(7): blk[i]=g.get(t[b+pm[i]],'?')
            out+=''.join(blk)
        m=out[:o['length']];print(pm,len(f),out,hashlib.sha256(m.encode()).hexdigest()==o['answer_sha256'])
        open('a9.txt','w').write(m)
