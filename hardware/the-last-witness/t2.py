from dec import *
for n in(1,2):
  ev,end=load(f'../x/scope-{n}.vcd');sda,scl,inv,tx,ti,bt=C[n]
  u=uart(ev,tx,ti,bt);fr=[]
  for s,b,n9,st in u:
    if n9 or not fr:fr.append([])
    fr[-1].append((s,b,st))
  print(n)
  pt=0
  for f in fr:
    d=[x[1] for x in f];ok=len(d)==16 and crc(d[1:14])==d[14]|d[15]<<8
    print((f[0][0]-pt)//1000,f[0][0]//1000,'OK ' if ok else 'BAD',bytes(d[1:]).hex(),''if all(x[2] for x in f) else 'stop!');pt=f[0][0]
