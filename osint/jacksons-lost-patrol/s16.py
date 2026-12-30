exec(open('lib.py').read())
J=load(16);A=J[0][0]['json'];B=J[1][0]['json']
cand={a:[l for l,s in A['locations'] if sum(x!=y for x,y in zip(v,s))==11] for a,v in A['aliases']}
sols=[]
def rec(i,used,cur):
    if len(sols)>1:return
    if i==len(A['aliases']):sols.append(cur[:]);return
    for l in cand[A['aliases'][i][0]]:
        if l not in used:rec(i+1,used|{l},cur+[l])
rec(0,set(),[]);print(len(sols));a1=','.join(sols[0])
assert hashlib.sha256(a1.encode()).hexdigest()==A['answer_sha256']
plate={tuple(p) for p in B['unlabelled']};res=None
for sw in (0,1):
  for sx in [2,3,4,5,6,-2,-3,-4,-5,-6]:
    for sy in [2,3,4,5,6,-2,-3,-4,-5,-6]:
        T=[(nm,sx*(y if sw else x),sy*(x if sw else y)) for nm,x,y in B['base']]
        c=collections.Counter((px-x,py-y) for _,x,y in T for px,py in plate)
        t,m=c.most_common(1)[0]
        if m>=23:
            r=','.join(sorted(nm for nm,x,y in T if (x+t[0],y+t[1]) in plate))
            if hashlib.sha256(r.encode()).hexdigest()==B['answer_sha256']:res=r;print('ok',sw,sx,sy,t,m)
assert res
finish(16,[a1,res])
