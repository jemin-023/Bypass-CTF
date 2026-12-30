import json,hashlib,sys
sys.path.insert(0,'/root/work/scripts')
d=json.load(open('pages/page08.txt'));o=d['evidence'][0]['json'];p=o['p'];P=o['probes'];n=17
exec(open('/root/work/scripts/s7.py').read().split('rows=[]')[0].split("P=o['probes']")[1])  # solve()
def conv(k,x,dirn): return [sum(k[j]*x[(i-j*dirn)%n] for j in range(n))%p for i in range(n)]
for dirn in (1,-1):
    ks={}
    for x,y in P:
        M=[[x[(i-j*dirn)%n] for j in range(n)] for i in range(n)]
        k=solve(M,y)
        if k: ks[tuple(k)]=ks.get(tuple(k),0)+1
    k,c=max(ks.items(),key=lambda t:t[1]);print(dirn,c,len(P))
    if c>2:
        out=[]
        for y in o['target']:
            M=[[0]*n for _ in range(n)]
            # y=conv(k,x): M[i][m]=coef of x[m]
            for i in range(n):
                for j in range(n): M[i][(i-j*dirn)%n]=(M[i][(i-j*dirn)%n]+k[j])%p
            out+=solve(M,y)
        while out and out[-1]==0: out.pop()
        m=bytes(out);print(m,hashlib.sha256(m).hexdigest()==o['answer_sha256'])
        open('/root/work/a8.txt','wb').write(m)
