from lib import *;from collections import Counter,defaultdict
import sys;sys.setrecursionlimit(100000)
A=load(7);s=A[1][1]['short-reads.json'];br=A[1][1]['paired-reads.json']['bridges']
L=s['length'];k=17;rc=lambda x:x[::-1].translate(str.maketrans('ACGT','TGCA'))
can=lambda x:min(x,rc(x))
cnt=Counter(can(r) for r in s['reads'])
mult={x:round(c/6) for x,c in cnt.items() if round(c/6)>0}
print('total mult',sum(mult.values()),Counter(mult.values()),'pal',sum(x==rc(x) for x in mult))
# orient: BFS from anchor over 16-mer overlaps
E_=Counter()
for x,m in mult.items():
  E_[x]+=m;E_[rc(x)]+=m
out=defaultdict(list)
for e in E_:out[e[:-1]].append(e)
# component containing anchor
seen=set();st=[s['anchor']]
while st:
  e=st.pop()
  if e in seen:continue
  seen.add(e)
  for f in out[e[1:]]:st.append(f)
  for f in [g for g in E_ if g[1:]==e[:-1]] if False else []:pass
both=[e for e in seen if rc(e) in seen];print('reach',len(seen),'with rc also',len(both))
M={e:E_[e] for e in seen}
outn=defaultdict(list);indeg=Counter()
for e in M:outn[e[:-1]].append(e);indeg[e[1:]]+=M[e]
nodes={e[:-1] for e in M}|{e[1:] for e in M}
od={v:sum(M[e] for e in outn[v]) for v in nodes}
print('unbalanced',sum(od[v]!=indeg[v] for v in nodes))
# unitigs: chains through nodes with single in & single out edge-type and same multiplicity
inl=defaultdict(list)
for e in M:inl[e[1:]].append(e)
simple=lambda v:len(outn[v])==1 and len(inl[v])==1
uni=[];used=set()
for e in M:
  if e in used:continue
  # walk back
  st=e
  while simple(st[:-1]) and M[inl[st[:-1]][0]]==M[st] and inl[st[:-1]][0]!=e:st=inl[st[:-1]][0]
  path=[st];used.add(st)
  while simple(path[-1][1:]) and M[outn[path[-1][1:]][0]]==M[path[-1]] and outn[path[-1][1:]][0] not in used:
    path.append(outn[path[-1][1:]][0]);used.add(path[-1])
  uni.append(path)
print('unitigs',len(uni),sorted(Counter((len(u),M[u[0]]) for u in uni).items()))
U=[(u[0][:-1],u[-1][1:],M[u[0]],u[0][:-1]+''.join(x[-1] for x in u)) for u in uni]
import pickle;pickle.dump((U,br,s['anchor'],L),open('u7.pkl','wb'))
for i,u in enumerate(U):print(i,u[2],len(u[3]),u[0][:6],u[1][:6], s['anchor'] in u[3])
