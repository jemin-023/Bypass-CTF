from PIL import Image
import collections, pickle
im=Image.open('out/recovered.png').convert('RGB')
grid=[];glyph={};G=[]
for y in range(96):
    row=[];gr=[]
    for x in range(96):
        c=im.crop((35+10*x,90+10*y,45+10*x,100+10*y))
        px=list(c.getdata())
        bg=collections.Counter(px).most_common(1)[0][0]
        bits=tuple(sum(p)<300 for p in px)
        row.append(bg); gr.append(glyph.setdefault(bits,len(glyph)))
    grid.append(row);G.append(gr)
print(len(glyph), len({c for r in grid for c in r}), collections.Counter(c for r in grid for c in r))
sheet=Image.new('RGB',(12*60,((len(glyph)+11)//12)*60),'white')
from PIL import ImageDraw
d=ImageDraw.Draw(sheet)
for bits,i in glyph.items():
    g=Image.new('L',(10,10),255); g.putdata([0 if b else 255 for b in bits])
    sheet.paste(g.resize((40,40),0),(i%12*60+5,i//12*60+15)); d.text((i%12*60+2,i//12*60+2),str(i),fill='red')
sheet.save('sheet.png')
pickle.dump((grid,G),open('g.pkl','wb'))
