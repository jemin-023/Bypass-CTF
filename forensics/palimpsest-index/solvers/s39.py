import sys;sys.path.insert(0,'/root')
from lib import *
def seg(q,start,end,rec,nq,nrec):
    s=open(f'/root/s{q:02d}.py').read();a=s.index(start);b=s.index(end,a)
    return s[a:b].replace(f'load({q},{rec}',f'load({nq},{nrec}')
def gates():
    exec(seg(37,"g=load(37,1","trysave(37",1,39,0),globals());return r
def road():
    global rnd,random
    import random;rnd=random.Random(2)
    exec(seg(22,"o=load(22,1)","trysave(22",1,39,1).replace("len(C)-6: break","len(C)-6: break"),globals());return A
if __name__=='__main__': trysave(39,[gates(),road()])
