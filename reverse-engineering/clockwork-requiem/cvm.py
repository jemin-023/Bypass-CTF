import pickle,collections,itertools
S=pickle.load(open('/tmp/cr/S.pkl','rb'))
A=S['ASMB'];P=[(A[k:k+3],A[k+3:k+6]) for k in range(0,len(A),6)]
FM=[]
for i in range(3):
  FM.append(max(((sum(l[p]^m==ph[i] for l,ph in P),p,m) for p in range(3) for m in range(256)))[1:])
def dec(ph):
  l=[0]*3
  for i,(p,m) in enumerate(FM):l[p]=ph[i]^m
  return tuple(l)
T=S['TRCE'];TR=[];i=0
while i<len(T):
  c=T[i];bf=T[i+1:i+81];pr=T[i+81:i+81+3*c];ex=T[i+81+3*c:i+161+3*c];i+=161+3*c
  TR.append((list(bf),[dec(pr[k:k+3]) for k in range(0,len(pr),3)],list(ex)))
rol=lambda x,r:((x<<(r%8))|(x>>(8-r%8)))&255 if r%8 else x
NAMES=['XOR','ADD','ROL','SWAP','MIX','MUL','XORMIX']
def step(c,nm,a,b):
  if nm=='XOR':c[a]^=b
  elif nm=='ADD':c[a]=(c[a]+b)&255
  elif nm=='ROL':c[a]=rol(c[a],b)
  elif nm=='SWAP':c[a],c[b]=c[b],c[a]
  elif nm=='MIX':c[a]=(c[a]+c[b])&255
  elif nm=='MUL':c[a]=c[a]*(2*b+1)&255
  elif nm=='XORMIX':c[a]^=c[b]
def run(bf,prog,mp):
  c=list(bf)
  for op,a,b in prog:step(c,mp[op],a,b)
  return c
