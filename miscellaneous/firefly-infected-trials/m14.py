from lib2 import *
d=obs(14,0)[0];M={(s,o):(i,n) for s,i,o,n in d['probes']};s=0;c1=''
for o in d['target']:i,s=M[s,o];c1+=str(i)
print(hashlib.sha256(c1.encode()).hexdigest()==d['answer_sha256'])
d=obs(14,1)[0];n=20;T=d['traces'];rnd=random.Random(1);F=[]
for b in range(n):
    while 1:
        r=gf2([x|1<<n|(y>>b&1)<<n+1 for x,y in rnd.sample(T,21)],n+1)
        if r and not r[1] and sum(((x|1<<n)&r[0]).bit_count()&1!=y>>b&1 for x,y in T)<=9:F.append(r[0]);break
out=[]
for y in d['capture']:
    x,N=gf2([(m&(1<<n)-1)|((y>>b&1)^(m>>n))<<n for b,m in enumerate(F)],n);assert not N;out.append(f'{x:05x}')
multi(14,[c1],[','.join(out)])
