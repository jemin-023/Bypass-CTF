import collections
T=[];t=0;v=None
for l in open('/tmp/ho/handout/capture.vcd'):
  l=l.strip()
  if l.startswith('#'):t=int(l[1:])
  elif l.endswith('d') and l[0] in '01':T.append((t,int(l[0])))
print(len(T),T[:5])
D=[(T[i+1][0]-T[i][0],T[i][1]) for i in range(len(T)-1)]
m=min(d for d,_ in D);print('min',m)
print(sorted(collections.Counter(round(d/m,1) for d,_ in D).items())[:40])
bits=''
for i in range(len(T)-1):
  n=round((T[i+1][0]-T[i][0])/m);bits+=str(T[i][1])*n
print(len(bits),T[-1][0]/m)
print(bits[:600])
open('/tmp/ho/bits.txt','w').write(bits)
