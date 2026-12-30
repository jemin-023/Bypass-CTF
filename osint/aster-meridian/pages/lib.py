import re,json,html,base64,hashlib,sys
def load(k):
  h=open(f'/root/map/p{k:02d}.html').read();arts=[]
  for a in re.findall(r'<article>(.*?)</article>',h,re.S):
    t=html.unescape(re.sub(r'<script.*?</script>','',a,flags=re.S))
    fs={}
    for s in re.findall(r'<script type="application/json">(.*?)</script>',a,re.S):
      for f in json.loads(s):fs[f['name']]=f['json'] if 'json' in f else base64.b64decode(f['base64']) if 'base64' in f else f
    arts.append((t,fs))
  return arts
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def save(k,ans):open(f'/root/map/a{k:02d}.txt','w').write('\n'.join(ans))
def ppm(b):
  import numpy as np
  p=b.split(maxsplit=4);w,h=int(p[1]),int(p[2]);return np.frombuffer(p[4],np.uint8)[:w*h*3].reshape(h,w,3).astype(int)
