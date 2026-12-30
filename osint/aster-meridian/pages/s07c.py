import pickle;from collections import defaultdict
U,br,anc,L=pickle.load(open('u7.pkl','rb'))
rc=lambda x:x[::-1].translate(str.maketrans('ACGT','TGCA'))
start=next(i for i,u in enumerate(U) if anc in u[3])
out=defaultdict(list)
for i,u in enumerate(U):out[u[0]].append(i)
rem=[u[2] for u in U];tot=sum(rem);res=[]
def dfs(path,node):
  if len(path)==tot:
    if node==U[start][0]:res.append(path[:])
    return
  for i in out[node]:
    if rem[i]:
      rem[i]-=1;path.append(i);dfs(path,U[i][1]);path.pop();rem[i]+=1
rem[start]-=1;dfs([start],U[start][1])
print('circuits',len(res))
def seq(p):
  s=''.join(U[i][3][16:] for i in p)  # each unitig contributes its edges' last chars
  s=s[-15:]+s if False else s
  return s
good=set()
for p in res:
  s=seq(p);assert len(s)==L,len(s)
  i=(s+s).find(anc);s=(s+s)[i:i+L];ss=s+s
  ok=True
  for b in br:
    l,r,d=b['left'],b['right'],b['start_distance']
    f=any(ss[q:q+17]==l and ss[(q+d)%L:(q+d)%L+17]==r for q in range(L))
    g=any(ss[q:q+17]==rc(r) and ss[(q+d)%L:(q+d)%L+17]==rc(l) for q in range(L))
    if not(f or g):ok=False;break
  if ok:good.add(s)
print(len(good))
if len(good)==1:
  a1=open('a07_1.txt').read();open('a07.txt','w').write(a1+'\n'+good.pop())
