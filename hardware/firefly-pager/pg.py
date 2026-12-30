from unicorn import *;from unicorn.arm_const import *;import struct
code=open('/tmp/pg/handout/firefly_pager.bin','rb').read()
sp,rst=struct.unpack('<II',code[:8]);print(hex(sp),hex(rst))
mu=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
mu.mem_map(0,0x10000);mu.mem_write(0,code);mu.mem_map(0x20000000,0x10000);mu.mem_map(0x40000000,0x1000)
out=bytearray()
def w(uc,acc,addr,size,val,ud):
  if addr==0x40000000:out.append(val&255)
mu.hook_add(UC_HOOK_MEM_WRITE,w,begin=0x40000000,end=0x40000fff)
mu.reg_write(UC_ARM_REG_SP,sp)
try:mu.emu_start(rst|1,0xffff,count=5000000)
except UcError as e:print('stop',e,hex(mu.reg_read(UC_ARM_REG_PC)))
print(bytes(out))
