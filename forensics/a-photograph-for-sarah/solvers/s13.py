import sys,json,hashlib,itertools
d=json.load(open(sys.argv[1])); W=d['width']; A=d['alphabet']
for maskop,rev,order in itertools.product(['xor','sub','add','none'],[0,1],['rc','cr']):
    grid={}
    for y,px,m in d['rows']:
        mk=m^17
        v=[ (p^mk) if maskop=='xor' else (p-mk)%32 if maskop=='sub' else (p+mk)%32 if maskop=='add' else p for p in px]
        if y%2==1 and rev: v=v[::-1]
        grid[y]=v
    for idxoff in (0,):
        s=''.join(A[(grid[i//W][i%W] if order=='rc' else grid[i%W][i//W])%32] for i in d['indices'])
        if hashlib.sha256(s.encode()).hexdigest()==d['answer_sha256']: print('OK',maskop,rev,order,s); open('/root/w/a13.txt','w').write(s)
