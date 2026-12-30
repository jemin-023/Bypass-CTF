import sys,json,numpy as np
sys.path.insert(0,"/home/Jemin/bench/wave3/mercy")
from passes import *; from graph import *
meta=json.load(open(sys.argv[2]))
d=open(sys.argv[1],"rb").read()
x=np.frombuffer(d[1082:],dtype="<i2").reshape(-1,2).astype(int)[3292800:]
ps=parse_passes(x,meta)
lat=meta['sweep_registry']['coefficient_lattice']; reg=meta['intersection_register']
allE={}; allC={}
for b in range(24):
    S,mr,me=recover_sources(ps,b)
    mode=mode_for(meta,b)
    clock,rho,coefs,dev,res=bank_coeffs(S,mode,lat)
    E=bank_edges(b,mode,rho,coefs,reg,lat)
    allE[b]=E; allC[b]=sorted(coefs)
    print(b,mode['mode'],'res',mr,'clock',clock,'rho',rho,'dev',round(dev,3),'fitres',round(res,2),'edges',len(E),[(e[5],e[6]) for e in E])
json.dump(allE,open(sys.argv[3],"w")); json.dump(allC,open(sys.argv[3].replace("edges","coefs"),"w"))
