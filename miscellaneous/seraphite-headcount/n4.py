from lib import *
J=note(4)['evidence'][0]['json']; W,H=J['width'],J['height']
board={(x,y) for x in range(W) for y in range(H)}-{tuple(h) for h in J['holes']}
pl={}
for k,c in J['pieces'].items():
    s=set(); c=[tuple(q) for q in c]
    for f in(0,1):
        c=[(-x,y) for x,y in c]
        for r in range(4):
            c=[(-y,x) for x,y in c]
            for x,y in c:
                ax,ay=J['anchors'][k]; t=frozenset((a-x+ax,b-y+ay) for a,b in c)
                if t<=board and not any(tuple(J['anchors'][q]) in t for q in J['pieces'] if q!=k): s.add(t)
    pl[k]=s
sol=[]
def rec(un,left,acc):
    if len(sol)>5: return
    if not un:
        if not left: sol.append(dict(acc))
        return
    best=None
    for q in un:
        o=[(k,t) for k in left for t in pl[k] if q in t and t<=un]
        if best is None or len(o)<len(best): best=o
        if len(o)<2: break
    for k,t in best: rec(un-t,left-{k},acc+[(k,t)])
print({k:len(v) for k,v in pl.items()},len(board),sum(map(len,J['pieces'].values())))
rec(frozenset(board),frozenset(pl),[]); print(len(sol))
for s in sol: ans(4,'|'.join(k+':'+','.join(f'{x}.{y}' for x,y in sorted(s[k],key=lambda p:(p[1],p[0]))) for k in sorted(s)))
