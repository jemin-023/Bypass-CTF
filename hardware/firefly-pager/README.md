# Firefly Pager

**Category:** Hardware · **Points:** 150

## Challenge Overview

> A courier's pager was pulled off a body at a checkpoint. Its firmware still boots, still "transmits". One routine inside produces the device's one-time code. Another routine, sitting right next to it and just as polished, produces nothing that is ever sent anywhere.
>
> Find the code that is actually reached from reset, not the code that merely compiles.

Target: `firefly_pager.bin`, a raw ARM Cortex-M0 (Thumb) image loaded at address 0, with no OS and no symbols. The device "sends" output by writing bytes to `0x40000000`.

## Initial Insight

There is a decoy routine. Reading the code invites the mistake. Running it from the reset vector does not.

## Approach (emulation)

Emulate in Unicorn from the reset vector and log every byte written to `0x40000000`. Only code that is actually called can write there.

## Key Derivation & Decryption

The first two words of the image are the initial stack pointer and the reset address (`0x9`, Thumb). No key has to be derived by hand, because the firmware computes the code itself.

## Decryption Script

The code below is the saved solving code, copied byte for byte. Paths such as `/tmp/...` are the ones used while solving.

**[`pg.py`](pg.py)**: emulates from reset and prints what is written to `0x40000000`

```python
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
```

## Result

The emulator printed the flag. The decoy routine never ran.

## Flag

`BYPASS_CTF{F0LLOW_THE_C4LL_GR4PH}`
