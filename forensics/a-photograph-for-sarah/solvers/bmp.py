import struct,numpy as np
def load(path):
    d=open(path,'rb').read()
    off=struct.unpack('<I',d[10:14])[0]; w,h=struct.unpack('<ii',d[18:26]); bpp=struct.unpack('<H',d[28:30])[0]
    assert bpp==24
    rs=((w*3+3)//4)*4; H=abs(h)
    a=np.zeros((H,w,3),np.uint8)
    for r in range(H):
        row=np.frombuffer(d[off+r*rs:off+r*rs+w*3],np.uint8).reshape(w,3)
        a[r if h<0 else H-1-r]=row
    return a  # BGR, top-left origin
