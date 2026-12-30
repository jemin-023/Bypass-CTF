import sys,json; sys.path.insert(0,'/home/Jemin/bench/crypto/saltlake')
from chain2 import run
j=json.load(open(sys.argv[1]))
print(run(j['archive'],sys.argv[2],sys.argv[3]))
