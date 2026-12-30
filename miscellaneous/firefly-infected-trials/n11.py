from lib import *
d=D(11);O=d['probes'];R=[];tot=0
for i in range(len(O[0][1])):
    c=sorted((sum(y[i]!=(x[a] if x[c] else x[b]) for x,y in O),(a,b,c)) for a,b,c in itertools.permutations(range(d['inputs']),3))
    tot+=c[0][0];R.append(list(c[0][1]));print(c[:2])
print(tot);ans(11,R)
