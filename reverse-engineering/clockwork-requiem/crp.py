import sys;sys.path.insert(0,'/tmp/s')
import pickle,struct,hashlib,zlib,json
S_=pickle.load(open('/tmp/cr/S.pkl','rb'));AV=S_['ARCV'];EN=[];_i=0
while _i<len(AV):
  _n=struct.unpack('>I',AV[_i:_i+4])[0];EN.append(AV[_i+4:_i+4+_n]);_i+=4+_n
def wop(n,prev):
  c=EN[n-1];k=hashlib.shake_256(b'CR'+struct.pack('>I',n)+prev.encode()).digest(len(c));return zlib.decompress(bytes(x^y for x,y in zip(c,k)))
def tlv(b):
  i=4 if b[:4]==b'CVM4' else 0;R=[]
  while i<len(b):
    t=b[i:i+4];n=struct.unpack('>I',b[i+4:i+8])[0];R.append((t.decode('latin1'),b[i+8:i+8+n]));i+=8+n
  return R
