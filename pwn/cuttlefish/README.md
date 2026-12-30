# Cuttlefish

**Category:** Pwn · **Points:** 100

## Challenge Overview

A remote service (`nc 20.207.193.56 9103`) with the challenge binary `cuttlefish` and the exact runtime libc (Ubuntu GLIBC 2.35-0ubuntu3.19) and loader. The binary is a register VM: PIE, stripped, Full RELRO, NX, stack canary, `alarm(60)`.

## Initial Insight

The VM exposes an out-of-bounds array access that is *unmasked* — a raw 64-bit read/write at `B + R[i]*8` with no bounds check — giving both an arbitrary stack leak and an arbitrary stack write. That is enough to leak libc and overwrite the return address with a ROP chain while leaving the canary intact.

## Approach

1. Verify the handoff reverse-engineering against the disassembly (register VM, opcode jump table, seccomp allow-list, stack layout).
2. Use the OOB read to leak libc base and the heap program buffer.
3. Use the OOB write to drop an `open`/`read`/`write` ROP chain over the return address at fixed stack indices, then trigger a `ret`.

## Exploit

Built pwntools-free (raw `socket`/`struct`, run under WSL with the shipped `ld`/libc):

1. **Leak** — the unmasked 64-bit ARB-READ (`B + R[i]*8`) dumps stack slots. `idx45` = `libc_base + 0x29d90` (a `__libc_start_call_main` return) → libc base; `idx36` = `run`'s saved rbp = the malloc'd **program buffer** on the heap.
2. **ROP** — a raw-syscall chain (`pop rax/rdi/rsi/rdx;rbx` + `syscall`) written over the return address at fixed stack indices 39+ via ARB-WRITE, leaving the canary (idx33) untouched:
   `close(0)` → `open("/flag.txt", 0)` → `read(0, buf)` → `write(1, buf)`.
3. Trigger an invalid opcode so the VM `ret`s into the chain.

Two remote-only robustness fixes:

- The first stack-base anchor (`idx37`) pointed into the argv/env region and shifted by 8 bytes under the server's environment. **Fix:** place `/flag.txt` and the read buffer inside the heap program buffer (addressed via `idx36`), so the chain uses only fixed `B`-relative indices — no absolute stack address.
- `read(3, …)` was hardcoded, but the server (socat/inetd) already holds fds 3+, so `open` returned a higher fd and the read blocked. **Fix:** `close(0)` first, so `open` always returns fd 0.

## Decryption Script

The extracted files and final exploit are in the scripts folder (the shipped `libc.so.6`/`ld-linux-x86-64.so.2` are omitted here — use the challenge handout's copies to run locally).

- [`exploit3.py`](exploit3.py) — final working exploit
- [`exploit.py`](exploit.py), [`exploit2.py`](exploit2.py) — earlier iterations
- [`leak.py`](leak.py) — leak probe

Run locally with the shipped libc: `./ld-linux-x86-64.so.2 --library-path . ./cuttlefish`.

## Result

The chain fires on the invalid-opcode `ret` and prints `/flag.txt` read live from the remote.

## Flag

`BYPASS_CTF{ink_vm_r4w_curs0r_oob_st4ck_r0p_f93cff54}`
