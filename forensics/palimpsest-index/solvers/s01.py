import json,itertools
P='/mnt/project-files/ctf/palimpsest-index/pages/01/'
t=json.load(open(P+'rec0_tracks.json'));print({k:v for k,v in t.items() if k!='frames'},[(f['tick'],len(f['points'])) for f in t['frames']])
t2=json.load(open(P+'rec1_observations.json'));print({k:(v if k!='probes' else len(v)) for k,v in t2.items()})
F=[(f['tick'],{tuple(p) for p in f['points']}) for f in t['frames']]
x0,y0=t['anchored_position'];A=[]
for vx in range(-20,21):
 for vy in range(-20,21):
  for ax in range(-3,4):
   for ay in range(-3,4):
    c=[(x0+vx*k+ax*k*(k-1)//2,y0+vy*k+ay*k*(k-1)//2) for k,_ in F]
    if all(p in s for p,(k,s) in zip(c,F)): A.append(f"{x0},{y0},{vx},{vy},{ax},{ay}|"+';'.join(f'{a},{b}' for a,b in c))
print(A)
import hashlib
pr=t2['probes'];al=t2['alphabet']
from itertools import permutations
sol=[]
for perm in permutations(range(7)):
    m={};ok=True
    for a,b in pr:
        for i in range(0,len(a),7):
            for j in range(7):
                if m.setdefault(b[i+j],a[i+perm[j]])!=a[i+perm[j]]: ok=False;break
            if not ok:break
        if not ok:break
    if ok:
        T=t2['target'];o=''
        for i in range(0,len(T),7):
            bl=[None]*7
            for j in range(7): bl[perm[j]]=m[T[i+j]]
            o+=''.join(bl)
        for k in (len(o),t2['length']):
            print(o[:k],hashlib.sha256(o[:k].encode()).hexdigest()==t2['answer_sha256'])
            if hashlib.sha256(o[:k].encode()).hexdigest()==t2['answer_sha256']: open('/root/ans','w').write(A[0]+'\n'+o[:k])
