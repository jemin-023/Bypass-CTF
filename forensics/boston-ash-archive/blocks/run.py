from d import *
res={}
for o,(l,cd) in CAT.items():
  try:
    C=D[l](o,cd);ok=[x for x in C if valid(x)]
    print('OK ' if ok else 'BAD',l,len(C),(C[0][:24].hex() if C else None),len(C[0]) if C else 0)
    if ok:res[o]=ok[0]
  except Exception as e:print('ERR',l,repr(e)[:150])
import pickle;pickle.dump(res,open('/tmp/b/blocks.pkl','wb'));print(len(res))
