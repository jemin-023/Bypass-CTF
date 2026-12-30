import sys,json
d=json.load(open(sys.argv[1])); W,H=d['width'],d['height']
for swap in (False,True):
    holes={tuple(h[::-1]) if swap else tuple(h) for h in d['holes']}
    board={(x,y) for x in range(W) for y in range(H)}-holes
    pieces=d['pieces']; anch={k:tuple(v[::-1]) if swap else tuple(v) for k,v in d['anchors'].items()}
    print('cells',len(board),'piece cells',sum(len(v) for v in pieces.values()))
    def orients(cells):
        out=set()
        for r in range(4):
            for f in (0,1):
                pts=[(x,y) for x,y in cells]
                if f: pts=[(-x,y) for x,y in pts]
                for _ in range(r): pts=[(-y,x) for x,y in pts]
                mx=min(p[0] for p in pts); my=min(p[1] for p in pts)
                out.add(frozenset((x-mx,y-my) for x,y in pts))
        return out
    place={}
    for k,c in pieces.items():
        pl=[]
        for o in orients(c):
            for dx in range(W):
                for dy in range(H):
                    s=frozenset((x+dx,y+dy) for x,y in o)
                    if s<=board and anch[k] in s: pl.append(s)
        place[k]=pl
    sols=[]
    order=sorted(pieces,key=lambda k:len(place[k]))
    def dfs(i,used,cur):
        if len(sols)>1: return
        if i==len(order):
            if used==board: sols.append(dict(cur))
            return
        k=order[i]
        for s in place[k]:
            if not (s&used): cur[k]=s; dfs(i+1,used|s,cur); del cur[k]
    dfs(0,frozenset(),{})
    print(swap,len(sols))
    if len(sols)==1:
        s=sols[0]
        ans='|'.join(k+':'+','.join('%d.%d'%(x,y) for x,y in sorted(s[k],key=lambda p:(p[1],p[0]))) for k in sorted(s))
        print(ans); open('/root/w/a18_%d.txt'%swap,'w').write(ans)
