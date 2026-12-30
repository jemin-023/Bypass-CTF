import pickle,numpy as np,json,hashlib,hmac,struct
M=pickle.load(open('/tmp/lt/M.pkl','rb'));N=43;BIG=100000;INF=np.int32(2**31-1)
def cost(r,c,lad):
  v=int(M[r,c]);pr=v%16+(4 if lad else 0);se=((131*r+197*c+53*v)^((r+1)*(c+1)))%997;st=(((r+1)*(c+1))^v)%11
  return pr*BIG+se,st
D=np.full((N,N,5,7,3,23,11),INF,dtype=np.int32);D[0,0,0,0,2,0,0]=0
for r in range(N):
  for c in range(N):
    cur=D[r,c]
    if (cur==INF).all():continue
    v=int(M[r,c])
    moves=[(0,1,0,0),(1,0,1,0)]
    if v&16:moves.append((0,3,0,1))
    if v&32:moves.append((3,0,1,1))
    for dr,dc,dr_,lad in moves:
      nr,nc=r+dr,c+dc
      if nr>=N or nc>=N:continue
      cs,st=cost(nr,nc,lad)
      src=cur
      if lad:
        if dr_==0:src=np.concatenate([np.full((1,7,3,23,11),INF,np.int32),cur[:4]],0)  # lr+1
        else:src=np.concatenate([np.full((5,1,3,23,11),INF,np.int32),cur[:,:6]],1)
      # direction change
      d=dr_;new=np.full((5,7,3,23,11),INF,np.int32)
      for pd in range(3):
        s=src[:,:,pd]
        if pd==2 or pd==d:sh=s
        else:sh=np.concatenate([np.full((5,7,1,11),INF,np.int32),s[:,:,:22]],2)
        sh=np.roll(sh,st,axis=3)
        cand=np.where(sh==INF,INF,sh+np.int32(cs))
        new[:,:,d]=np.minimum(new[:,:,d],cand)
      D[nr,nc]=np.minimum(D[nr,nc],new)
best=D[N-1,N-1,4,6,:2,22,5];print(best,best.min()//BIG,best.min()%BIG)
pickle.dump(None,open('/tmp/lt/dummy','wb'))
np.save('/tmp/lt/D.npy',D)
