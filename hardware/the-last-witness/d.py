import itertools
r=open('../x/reader.bin','rb').read()
pr=[l.strip().split(',') for l in open('../x/code-probe.csv')][1:]
pr=[(int(a,16),int(b,16)) for a,b in pr]
A={0:3,2:0,4:4,5:11,6:6,8:5,9:9,10:12,11:7};D={1:2,6:5}
ua=[i for i in range(15) if i not in A];fa=[i for i in range(15) if i not in A.values()]
ud=[i for i in range(8) if i not in D];fd=[i for i in range(8) if i not in D.values()]
print(ua,fa,ud,fd)
dps=[{**D,**dict(zip(ud,p))} for p in itertools.permutations(fd)]
n=0;outs={}
for p in itertools.permutations(fa):
  m={**A,**dict(zip(ua,p))}
  v=[r[sum(((a>>i)&1)<<m[i] for i in m)] for a,_ in pr]
  if any(bin(x).count('1')!=bin(b).count('1') for x,(_,b) in zip(v,pr)):continue
  for d in dps:
    if all(sum(((x>>d[i])&1)<<i for i in d)==b for x,(_,b) in zip(v,pr)):
      o=bytes(sum(((r[sum(((a>>i)&1)<<m[i] for i in m)]>>d[i])&1)<<i for i in d) for a in range(32768))
      print(m,d,o[:16].hex(), o.count(255),o.count(0)); open(f'rom{n}.bin','wb').write(o);n+=1
