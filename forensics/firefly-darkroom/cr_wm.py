#Three-Plane Watermark
import base64
def solve(o):
  j=o[0]['json'];d=base64.b64decode(j['rgb']);W=j['width'];R=[]
  for sw in (0,1):
    bits=''
    for a,b in j['fiducials']:
      r,c=(a,b) if sw==0 else (b,a);i=(r*W+c)*3
      bits+=str((d[i]^d[i+1]^d[i+2])&1)
    R.append(bytes(int(bits[k:k+8],2) for k in range(0,len(bits),8)).decode('latin1'))
  return R
