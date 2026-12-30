from PIL import Image
import pickle,collections
im=Image.open('out/recovered.png').convert('RGB')
grid,G=pickle.load(open('g.pkl','rb'))
cols=sorted({c for r in grid for c in r})
near=lambda p:min(range(7),key=lambda i:sum((a-b)**2 for a,b in zip(p,cols[i])))
g=[[near(c) for c in r] for r in grid]
org={'A':(1020,112),'B':(1308,112),'C':(1596,112),'D':(1020,438),'E':(1308,438),'F':(1596,438)}
plates={}
for n,(X,Y) in org.items():
    P=[];lab=[]
    for r in range(11):
        row=[]
        for c in range(11):
            cell=im.crop((X+25*c,Y+25*r,X+25*c+25,Y+25*r+25))
            data=[cell.getpixel((i,j)) for i in range(25) for j in range(25)]
            white=sum(min(p)>245 for p in data)
            if white>40: lab.append((r,c)); 
            row.append(near(collections.Counter(p for p in data if not min(p)>245 and sum(p)>250).most_common(1)[0][0]))
        P.append(row)
    plates[n]=P
    best=[]
    for o in range(8):
        def idx(r,c,o=o):
            if o&4: c=10-c
            for _ in range(o&3): r,c=c,10-r
            return r,c
        for y in range(86):
            for x in range(86):
                e=0
                for r in range(11):
                    for c in range(11):
                        a,b=idx(r,c)
                        if g[y+a][x+b]!=P[r][c]: e+=1
                    if e>40: break
                best.append((e,x,y,o))
    best.sort()
    print(n,best[:5],'labels',len(lab),lab)
L=pickle.load(open('L.pkl','rb'))
G_=G
abc='5QHNJ2MZVUT7YOBSWCP3GFKIAE4XR6LD'
pos={'A':(30,2),'B':(16,2),'C':(2,72),'D':(2,30),'E':(30,30),'F':(72,16)}
nums={
'A':'10 15 06 04 13 03 02 12 16 05 01 08 11 14 09 07','B':'07 13 01 15 06 02 08 04 16 14 10 09 05 03 11 12',
'C':'02 05 06 04 11 10 14 07 13 08 09 01 15 12 03','D':'03 13 15 02 14 08 07 05 04 09 01 11 12 10 06',
'E':'03 09 14 05 15 10 11 07 12 08 06 13 04 01 02','F':'03 05 13 01 04 07 12 14 09 10 15 06 02 08 11'}
import base64
words={}
for n,(x,y) in pos.items():
    P=plates[n]
    cells=dict(zip(sorted(c for c,_ in L[n]),nums[n].split()))
    res=[]
    for o in range(8):
        def idx(r,c):
            if o&4: c=10-c
            for _ in range(o&3): r,c=c,10-r
            return r,c
        e=[(r,c) for r in range(11) for c in range(11) if g[y+idx(r,c)[0]][x+idx(r,c)[1]]!=P[r][c]]
        if len(e)<=3:
            ch={}
            for cell,num in cells.items():
                a,b=idx(*cell); ch[int(num)]=abc[G_[y+a][x+b]]
            words[n]=''.join(ch[i] for i in sorted(ch))
            print(n,o,words[n],'bad',e)
s=''.join(words[k] for k in 'ABCDEF')
raw=base64.b32decode(s+'='*(-len(s)%8))
print(raw.decode());open('dispatch.txt','w').write(raw.decode())
