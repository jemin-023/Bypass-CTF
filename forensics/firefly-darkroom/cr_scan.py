#Shifted Scanlines
def solve(o):
  j=o[0]['json'];A=j['alphabet'];out=''
  for tr in j['scans']:
    ref=tr[0];best=(-1,)
    for sc in tr[1:]:
      for k in range(len(A)):
        s=k+1;sh=ref[s:]+ref[:s];m=sum(a==b for a,b in zip(sh,sc))
        if m>best[0]:best=(m,k)
    out+=A[best[1]]
  return out
