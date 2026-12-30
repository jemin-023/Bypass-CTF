# Tweaked — Writeup

**Category:** Reversing
**Flag:** `BYPASS_CTF{tw34k3d_sb0x_n0t_4es_tr4c3_m3_1f_u_c4n}`

Challenge file: `tweaked` (ELF 64-bit PIE, x86-64, not stripped, 16736 bytes).

---

## 1. Initial Insight

The whole investigation was three commands: `strings`/`nm`, an `objdump -d` of `boot` and `main`, and one small Python script.

`strings` and `nm` already tell most of the story. Strings include `flag: `, `Access granted.`, `Incorrect.`, `Correct! The flag is %s`, and imports of `ptrace`, `fgets`, `strncpy`. The symbol table lists `verify_license`, and both encrypted and decrypted tables side by side:

| Encrypted (in .rodata) | Plain (in .bss, filled at runtime) |
|---|---|
| `eSBOX` @0x21e0 (256 B) | `SBOX` @0x4160 |
| `eK1` @0x21a0 (50 B) | `K1` @0x4120 |
| `eK2` @0x2160 (50 B) | `K2` @0x40e0 |
| `eR` @0x2120 (50 B) | `R` @0x40a0 |
| `eTGT` @0x20e0 (50 B) | `TGT` @0x4060 |

There is also a function `boot` and a variable `ready`. `boot` is a constructor (it runs before `main`), so the tables in .bss are filled at load time and a static look at .bss shows nothing. The tables only exist in .rodata in encrypted form.

## 2. Mathematical / Technical Approach

**`boot` (anti-debug + table decryption).** From the disassembly:

```
call   ptrace@plt            ; ptrace(0,0,0,0)  = PTRACE_TRACEME
mov    ecx,0x3c              ; key = 0x3c
cmp    rax,-1
mov    eax,0xffffffc3
cmove  ecx,eax               ; if ptrace failed (a tracer is attached) key = 0xc3
... for i in 0..255: SBOX[i] = eSBOX[i] ^ key
... for i in 0..49:  K1[i], K2[i], R[i], TGT[i] = eK1[i]^key, eK2[i]^key, eR[i]^key, eTGT[i]^key
mov    DWORD [ready],1
```

`PTRACE_TRACEME` fails with -1 when the process is already being traced (gdb, strace). The XOR key is therefore 0x3c normally and 0xc3 under a debugger. In the debugger case every table decrypts to garbage, so a debugger gives a wrong flag: that is the "trace me if you can" part. Static analysis sidesteps this.

**`main`.** If there is an argument it is used, otherwise `fgets` reads a line. Then it computes `x = strlen(in) + 0x9E3779B9` (the `-0x61c88647` golden-ratio constant) and tests `(x*x - x) & 1`. If non-zero it calls `verify_license`, and (if that returns non-zero) prints `Access granted.`. But `x*x - x = x(x-1)` is a product of two consecutive integers, so it is always even. The branch is dead code, a decoy.

The real check (only if `ready` is set and `strlen == 0x32 = 50`) is, for each i in 0..49:

    rol8( (SBOX[in[i]] + K1[i]) mod 256 , R[i] ) XOR K2[i]  ==  TGT[i]

in the assembly: `movzx ecx,in[i]; movzx eax,K1[i]; add al,SBOX[ecx]; mov cl,R[i]; rol al,cl; xor al,K2[i]; cmp al,TGT[i]`.

**Inversion.** Every step is invertible per byte, and bytes are independent, so no solver (z3, angr) is needed. For each i:

1. `x = TGT[i] XOR K2[i]`
2. `x = ror8(x, R[i] & 7)` (x86 `rol r8,cl` rotates by cl mod 8 in effect, hence `& 7`)
3. `x = (x - K1[i]) mod 256`
4. `in[i] = SBOX^-1[x]` (the decrypted S-box is a permutation of 0..255: the "tweaked" non-AES S-box, so the inverse is a simple lookup)

Tables are read straight from the file (offsets are file offsets = .rodata VMAs here) and XOR-decrypted with the key, trying both 0x3c and 0xc3.

## 3. Implementation

### `solve.py` (the script used to solve it)

```python
import sys
d=open(sys.argv[1],'rb').read()
def g(o,n,k): return [b^k for b in d[o:o+n]]
for k in (0x3c,0xc3):
  S=g(0x21e0,256,k);K1=g(0x21a0,50,k);K2=g(0x2160,50,k);R=g(0x2120,50,k);T=g(0x20e0,50,k)
  inv={}
  for i,v in enumerate(S): inv.setdefault(v,i)
  out=''
  for i in range(50):
    x=T[i]^K2[i]; r=R[i]&7; x=((x>>r)|(x<<(8-r)))&0xff; x=(x-K1[i])&0xff
    out+=chr(inv.get(x,63))
  print(hex(k),len(set(S)),out)
```

Run: `python3 -I solve.py tweaked`. It never executes the binary; it only reads bytes. The second column printed is the number of distinct S-box values (256 means a valid permutation, a good sign that the key is right).

### Commands used

```bash
strings -n 5 tweaked | head -60
nm tweaked | grep -v ' U ' | head -40
objdump -d -M intel --no-show-raw-insn tweaked | sed -n '/<boot>:/,/<_start>:/p'
python3 -I solve.py tweaked
```

## 4. Flag Discovery & Verification

Output of the script:

```
0x3c 256 BYPASS_CTF{tw34k3d_sb0x_n0t_4es_tr4c3_m3_1f_u_c4n}
0xc3 256 GgÉÂYÎÀÖË¯¬Ðª_ç¼V+ËfÁ7ÿ çj$ÐcZÙÀ#èñì:
```

- Key 0x3c yields exactly 50 printable characters in the `BYPASS_CTF{...}` format with readable leetspeak ("tweaked sbox not aes trace me if u can"), which matches the challenge name, the S-box tables and the `ptrace` check. Key 0xc3 (debugger case) yields garbage, confirming the anti-debug trap is real.
- The binary was not run to confirm "Correct!".
- Extra verification (static only): I re-implemented the forward check from `main` in Python against the table bytes in the file, and confirmed that the recovered 50-byte flag passes all 50 per-byte comparisons (`rol((SBOX[c]+K1)&0xff, R) ^ K2 == TGT`). I also confirmed the decrypted S-box is a permutation of 0..255 and that `x*x - x` is even for all tested x.

**Flag:** `BYPASS_CTF{tw34k3d_sb0x_n0t_4es_tr4c3_m3_1f_u_c4n}`

## 5. Disconnects / Dead Ends

- No wrong attempts were recorded. The solve went straight from `nm`/`strings` to the disassembly to the solver.
- Traps in the binary, and how they were handled:
  - Anti-debug: `ptrace(PTRACE_TRACEME)` in the constructor switches the XOR key from 0x3c to 0xc3 under a debugger. Dynamic analysis in gdb would show garbage tables and an unsolvable check. Avoided by never running the binary and trying both keys offline.
  - Decoy: the `verify_license` / "Access granted." path is unreachable (`x*x - x` is always even), so reversing that function is a waste of time.
  - Constructor-only table setup: the tables in `.bss` are empty in the file; they must be taken from the `e*` symbols in `.rodata` and decrypted by hand.
- angr/z3 were not necessary because the check is a per-byte invertible function (see the table in Section 2).
- Not covered: the code of `verify_license` itself was never disassembled (it is unreachable, so it did not matter).
