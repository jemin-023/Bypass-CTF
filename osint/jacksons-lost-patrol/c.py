from PIL import Image
im=Image.open('out/recovered.png').convert('RGB')
W=(251,248,235)
org={'A':(1020,112),'B':(1308,112),'C':(1596,112),'D':(1020,438),'E':(1308,438),'F':(1596,438)}
import pickle
L={}
tiles=[]
for n,(X,Y) in org.items():
    pts={(x,y) for x in range(X,X+275) for y in range(Y,Y+275) if im.getpixel((x,y))==W}
    out=[]
    while pts:
        s=[pts.pop()];comp=[s[0]]
        while s:
            x,y=s.pop()
            for dx in range(-3,4):
              for dy in range(-3,4):
                q=(x+dx,y+dy)
                if q in pts: pts.remove(q);s.append(q);comp.append(q)
        xs=[p[0] for p in comp];ys=[p[1] for p in comp]
        box=(min(xs),min(ys),max(xs)+1,max(ys)+1)
        cell=(((box[1]+box[3])//2-Y)//25,((box[0]+box[2])//2-X)//25)
        out.append((cell,box))
    L[n]=out
    print(n,len(out),{(b[2]-b[0],b[3]-b[1]) for _,b in out})
    tiles+= [(n,c,b) for c,b in out]
sheet=Image.new('RGB',(16*100,6*70),'white')
from PIL import ImageDraw
d=ImageDraw.Draw(sheet)
k={}
for n,c,b in sorted(tiles):
    r='ABCDEF'.index(n);i=k.get(n,0);k[n]=i+1
    sheet.paste(im.crop(b).resize(((b[2]-b[0])*4,(b[3]-b[1])*4),0),(i*100+5,r*70+15))
    d.text((i*100+5,r*70+2),f'{n} {c}',fill='black')
sheet.save('labels.png');pickle.dump(L,open('L.pkl','wb'))
