from lib import *
d=D(10);f={'MIN':min,'MAX':max,'ADD3':lambda a,b:(a+b)%3,'MUL3':lambda a,b:a*b%3,'SUB3':lambda a,b:(a-b)%3,'EQ':lambda a,b:int(a==b)}
R=[];tot=0;n=d['inputs']
for i,(a,b) in enumerate(d['edges']):
    c=sorted((sum(y[i]!=g((x+y)[a],(x+y)[b]) for x,y in d['probes']),k) for k,g in f.items())
    tot+=c[0][0];R.append(c[0][1]);print(c[:2])
print(tot);ans(10,R)
