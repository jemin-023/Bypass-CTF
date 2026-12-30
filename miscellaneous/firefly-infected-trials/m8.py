from lib2 import *
d=obs(8,0)[0];n=25;L=d['label_calibration'];pm=[]
for s in range(n):
    C=Counter(v for i,e in L for v in range(n) if i[v]==e[s]);v,c=C.most_common(1)[0];assert c>=13,C;pm.append(v)
assert sorted(pm)==list(range(n))
T=d['probe_tests'];P=1000003;rnd=random.Random(1);sol={}
while len(sol)<n:
    S=rnd.sample(T,n);M=[[v%P for v in t['probe']]+[v%P for v in t['measured']] for t in S]
    try:
        for i in range(n):
            p=next(r for r in range(i,n) if M[r][i]);M[i],M[p]=M[p],M[i];k=pow(M[i][i],-1,P);M[i]=[v*k%P for v in M[i]]
            for r in range(n):
                if r!=i and M[r][i]:f=M[r][i];M[r]=[(x-f*y)%P for x,y in zip(M[r],M[i])]
    except StopIteration:continue
    for c in range(n):
        x=[M[i][n+c] for i in range(n)]
        if c not in sol and set(x)<={0,1}:
            e=sum(sum(a*b for a,b in zip(x,t['probe']))!=t['measured'][c] for t in T)
            if e<=6:sol[c]=x
A={pm[c]:x for c,x in sol.items()}
print('sym',all(A[i][j]==A[j][i] for i in range(n) for j in range(n)),'loops',sum(A[i][i] for i in range(n)))
c1=','.join(f'V{i:02}>V{j:02}' for i in range(n) for j in range(i+1,n) if A[i][j])+'|'+','.join(map(str,pm))
d=obs(8,1)[0];N=d['names'];C2=[]
for mode in(0,1):
    R=[]
    chk=lambda c,x,y:{'distance':abs(x-y)==c['value'],'before':(x<y) if mode==0 else (x<y)==bool(c['value']),'parity':abs(x-y)%2==c['value'],'gap':abs(x-y)>=c['value']}[c['kind']]
    def go(i,pos):
        if i==10:R.append(','.join(sorted(N,key=pos.get)));return
        for s in range(10):
            if s in pos.values():continue
            q={**pos,N[i]:s}
            if all(chk(c,q[c['a']],q[c['b']]) for c in d['constraints'] if c['a'] in q and c['b'] in q and N[i] in(c['a'],c['b'])):go(i+1,q)
    go(0,{});print(mode,len(R));C2+=R
multi(8,[c1],C2)
