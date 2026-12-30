NM=['XOR','ADD','ROL','SWAP','MIX','MUL','XORMIX'];REG={'SWAP','MIX','XORMIX'}
def ex(op,r,a,b,inv=0):
    if op=='XOR':r[a]^=b
    elif op=='XORMIX':r[a]^=r[b]
    elif op=='ADD':r[a]=(r[a]+(-b if inv else b))&255
    elif op=='MIX':r[a]=(r[a]+(-r[b] if inv else r[b]))&255
    elif op=='ROL':
        k=(-b if inv else b)%8;r[a]=((r[a]<<k)|(r[a]>>(8-k)))&255
    elif op=='SWAP':r[a],r[b]=r[b],r[a]
    else:
        m=b|1;r[a]=r[a]*(pow(m,-1,256) if inv else m)&255
