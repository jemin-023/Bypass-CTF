#Sparse Quadratic Instrument
from g import *
def solve(o):
  j=o[0]['json'];E=[([1]+x+[x[a]*x[b]%257 for a,b in itertools.combinations(range(7),2)],y) for x,y in j['probes']]
  return ','.join(map(str,rob(E,257,29,len(E)-18)))
