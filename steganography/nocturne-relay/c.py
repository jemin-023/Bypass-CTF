import sys,numpy as np
d=open(sys.argv[1],'rb').read()
a=np.frombuffer(d[308:308+1686780],'<i2').reshape(-1,2).astype(float)
F=[697,770,852,941,1209,1336,1477,1633];K="123A456B789C*0#D"
W=240;H=40;t=np.arange(W)/8000;E=np.exp(-2j*np.pi*np.outer(t,F))*np.hanning(W)[:,None]
e=np.array([a[i:i+80].std() for i in range(0,len(a),80)])
q=[i for i in range(len(e)) if e[i]<1300]
g=[];
for i in q:
  if g and i==g[-1][1]+1:g[-1][1]=i
  else:g.append([i,i])
print('quiet',[(x*80,(y+1)*80) for x,y in g if y-x>1][:80])
for nm,x in(('M',a.mean(1)),('S',(a[:,0]-a[:,1])/2)):
  st=np.arange(0,len(x)-W,H);X=np.lib.stride_tricks.sliding_window_view(x,W)[st];P=abs(X@E)
  s=[]
  for p in P:
    r=np.sort(p[:4]);c=np.sort(p[4:])
    s.append(K[p[:4].argmax()*4+p[4:].argmax()] if min(r[-1],c[-1])>5000 and r[-2]<.5*r[-1] and c[-2]<.5*c[-1] else '.')
  o=[];i=0
  while i<len(s):
    j=i
    while j<len(s) and s[j]==s[i]:j+=1
    o.append((s[i],i*H+W//2,j-i));i=j
  o=[z for z in o if z[0]!='.' and z[2]>2]
  print(nm,len(o),''.join(z[0] for z in o));print(o[:110])
