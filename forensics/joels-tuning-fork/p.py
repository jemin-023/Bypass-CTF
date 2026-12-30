import sys,struct,json
b=open(sys.argv[1],'rb').read()
i=12
while i<len(b):
    cid=b[i:i+4];sz=struct.unpack('<I',b[i+4:i+8])[0]
    print(cid,sz, b[i+8:i+8+80] if cid!=b'data' else '')
    if cid not in (b'fmt ',b'data'): open('/tmp/ctf/data/chunk_'+cid.decode(errors='replace').strip()+'.bin','wb').write(b[i+8:i+8+sz])
    i+=8+sz+(sz&1)
