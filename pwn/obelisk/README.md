# Obelisk

**Category:** Pwn · **Points:** 100

## Challenge Overview

A remote service (`20.207.193.56:9104`) with handout `obelisk-handout.tar.gz`. `obelisk` is a seccomp-sandboxed stack/register machine: it reads a length-prefixed program and runs it one 4-byte instruction at a time (`[opcode^0x5a][a][b][c]`).

## Initial Insight

The seccomp whitelist is exactly an open-read-write-the-flag ROP setup: `open/openat/read/write/mmap/lseek/fstat/…` are allowed, `execve` is not. An object type-confusion bug gives arbitrary read/write, and the `meta` opcode leaks exactly what is needed to defeat the pointer cookie.

## Approach

1. Decode all 12 opcodes (inline/heap object creation, word read/write, `meta` to leak descriptor fields, `free`, `loadi`, interactive `out`/`in`).
2. Trigger the inline-object overflow to forge a heap-type object with an arbitrary pointer.
3. Recover the pointer cookie via the `meta` leak, giving arbitrary read/write.
4. Leak libc and the stack, then overwrite a saved return with an open/read/write ROP chain.

## Exploit

**Bug — cookie type confusion.** Creating an *inline* object sets its `size` field from a register **with no clamp**, while inline data only spans 64 bytes inside a 96-byte `.bss` descriptor. A huge-size inline object overflows forward across the object-descriptor array, forging a *heap-type* object with an arbitrary `ptr`. The pointer is protected by an 8-byte cookie read from `/dev/urandom`, but `meta` leaks both `ptr` and `ptr ^ cookie`, so the cookie is recovered → full **arbitrary read/write**.

**Chain.**

1. `meta`-leak a heap ptr + cookie; `free` a 0x500 chunk → unsorted-bin fd `main_arena+0x60` → **libc base**.
2. Read `environ` → **stack**; scan for `__libc_start_call_main+0x80` to locate `main`'s frame, then `vm_func`'s saved return (`main_ret − 0x30`).
3. Overwrite that return with an `open("/flag.txt")` → `read` → `write(1, …)` ROP chain. The service holds extra fds, so `xchg eax, edi` feeds `open`'s real return fd into `read` instead of assuming fd 3. On `halt`, the chain fires and prints the flag.

## Decryption Script

No code was saved for this challenge; the steps above are the record of the solve.

## Result

The forged heap object plus recovered cookie give arbitrary read/write; the ROP chain reads `/flag.txt` and prints it.

## Flag

`BYPASS_CTF{0b3l1sk_c00k13_typ3_c0nfus10n_4bf63c49}`
