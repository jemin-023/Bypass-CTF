import sys
def dis(b,a):
  o=b[a];n=lambda i:b[(a+i)&0x7fff]
  hi,lo=o>>4,o&15
  S={0x80:'P0',0x81:'SP',0x82:'DPL',0x83:'DPH',0x87:'PCON',0x88:'TCON',0x89:'TMOD',0x8a:'TL0',0x8b:'TL1',0x8c:'TH0',0x8d:'TH1',0x90:'P1',0x98:'SCON',0x99:'SBUF',0xa0:'P2',0xa8:'IE',0xb0:'P3',0xb8:'IP',0xd0:'PSW',0xe0:'ACC',0xf0:'B'}
  d=lambda x:S.get(x,'%02Xh'%x)
  bt=lambda x:(d(x&0xf8)+'.%d'%(x&7)) if x>=128 else '%02Xh.%d'%(0x20+(x>>3),x&7)
  rel=lambda i:'%04X'%((a+i+1+(n(i)^128)-128)&0xffff)
  R=('R%d'%(lo-8)) if lo>=8 else '@R%d'%(lo&1)
  if lo==1:
    t='%04X'%(((a+2)&0xf800)|((o>>5)<<8)|n(1)); return 2,('ACALL ' if o&16 else 'AJMP ')+t
  sp={0:(1,'NOP'),2:(3,'LJMP'),3:(1,'RR A'),0x12:(3,'LCALL'),0x13:(1,'RRC A'),0x22:(1,'RET'),0x23:(1,'RL A'),0x32:(1,'RETI'),0x33:(1,'RLC A'),0x73:(1,'JMP @A+DPTR'),0x83:(1,'MOVC A,@A+PC'),0x93:(1,'MOVC A,@A+DPTR'),0x84:(1,'DIV AB'),0xa4:(1,'MUL AB'),0xa3:(1,'INC DPTR'),0xb3:(1,'CPL C'),0xc3:(1,'CLR C'),0xd3:(1,'SETB C'),0xc4:(1,'SWAP A'),0xd4:(1,'DA A'),0xe4:(1,'CLR A'),0xf4:(1,'CPL A'),0xe0:(1,'MOVX A,@DPTR'),0xf0:(1,'MOVX @DPTR,A'),0xe2:(1,'MOVX A,@R0'),0xe3:(1,'MOVX A,@R1'),0xf2:(1,'MOVX @R0,A'),0xf3:(1,'MOVX @R1,A'),4:(1,'INC A'),0x14:(1,'DEC A'),0xa5:(1,'??')}
  if o in(2,0x12):return 3,sp[o][1]+' %02X%02X'%(n(1),n(2))
  if o in sp:return sp[o]
  if o==0x90:return 3,'MOV DPTR,#%02X%02X'%(n(1),n(2))
  J={0x40:'JC',0x50:'JNC',0x60:'JZ',0x70:'JNZ',0x80:'SJMP'}
  if o in J:return 2,J[o]+' '+rel(1)
  if o in(0x10,0x20,0x30):return 3,{16:'JBC',32:'JB',48:'JNB'}[o]+' '+bt(n(1))+','+rel(2)
  B={0x72:'ORL C,',0x82:'ANL C,',0xa0:'ORL C,/',0xb0:'ANL C,/',0xa2:'MOV C,',0xb2:'CPL ',0xc2:'CLR ',0xd2:'SETB '}
  if o in B:return 2,B[o]+bt(n(1))
  if o==0x92:return 2,'MOV '+bt(n(1))+',C'
  if o==0xc0:return 2,'PUSH '+d(n(1))
  if o==0xd0:return 2,'POP '+d(n(1))
  if hi in(4,5,6) and lo in(2,3):
    m={4:'ORL',5:'ANL',6:'XRL'}[hi]; return (2,m+' '+d(n(1))+',A') if lo==2 else (3,m+' '+d(n(1))+',#%02X'%n(2))
  if lo in range(4,16):
    src='#%02X'%n(1) if lo==4 else d(n(1)) if lo==5 else R; L=2 if lo<6 else 1
    if hi in(0,1):return L,['INC ','DEC '][hi]+src
    if hi in(2,3,4,5,6,9,0xe):return L,{2:'ADD',3:'ADDC',4:'ORL',5:'ANL',6:'XRL',9:'SUBB',0xe:'MOV'}[hi]+' A,'+src
    if hi==7:
      if lo==4:return 2,'MOV A,'+src
      if lo==5:return 3,'MOV %s,#%02X'%(d(n(1)),n(2))
      return 2,'MOV %s,#%02X'%(R,n(1))
    if hi==8:
      if lo==5:return 3,'MOV %s,%s'%(d(n(2)),d(n(1)))
      return 2,'MOV %s,%s'%(d(n(1)),R)
    if hi==0xa:return 2,'MOV %s,%s'%(R,d(n(1)))
    if hi==0xb:
      if lo==4:return 3,'CJNE A,#%02X,%s'%(n(1),rel(2))
      if lo==5:return 3,'CJNE A,%s,%s'%(d(n(1)),rel(2))
      return 3,'CJNE %s,#%02X,%s'%(R,n(1),rel(2))
    if hi==0xc:return L,'XCH A,'+src if lo!=6 and lo!=7 else 'XCH A,'+R
    if hi==0xd:
      if lo==5:return 3,'DJNZ %s,%s'%(d(n(1)),rel(2))
      if lo<8:return 1,'XCHD A,'+R
      return 2,'DJNZ %s,%s'%(R,rel(1))
    if hi==0xf:return L,'MOV '+src+',A'
  return 1,'db %02X'%o
if __name__=='__main__':
  b=open(sys.argv[1],'rb').read()
  a=int(sys.argv[2],16);e=int(sys.argv[3],16)
  while a<e:
    if all(x==255 for x in b[a:a+4]): a+=1;continue
    l,s=dis(b,a);print('%04X %-9s %s'%(a,b[a:a+l].hex(),s));a+=l
