"""Low-memory single-process LSB scan. Prints only real signatures / long text."""
import sys,itertools,re,numpy as np
from PIL import Image
D=sys.argv[1];W="i am a good boy".split()
L={k:np.array(Image.open(f"{D}/{k}.png").convert("RGB")) for k in W}
L["joined"]=np.hstack([L[k] for k in W])
R=re.compile(rb"(?i)bypass|ctf\{|\x89PNG\r|PK\x03\x04|[ -~]{16,}")
n=0
for k in ("joined","i","am","good","boy"):
  a=L[k]
  for fl in ("","h","v"):
    x=a[:,::-1] if fl=="h" else a[::-1] if fl=="v" else a
    for tr in (0,1):
      y=x.transpose(1,0,2) if tr else x
      for ch in ((0,1,2),(2,1,0),(0,),(1,),(2,)):
        for bits in ((0,),(1,),(1,0)):
          s=np.stack([(y[...,list(ch)]>>b)&1 for b in bits],-1).reshape(-1)
          for off in range(8):
            for o in("big","little"):
              t=np.packbits(s[off:],bitorder=o).tobytes()
              for m in R.finditer(t):
                n+=1
                if n<60: print(k,fl,tr,ch,bits,off,o,m.start(),t[m.start():m.start()+80],flush=True)
print("hits",n)
