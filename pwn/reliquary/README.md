# Reliquary

**Category:** Pwn · **Points:** 150

## Challenge Overview

`reliquary` (ELF 64-bit, PIE, stripped, Full RELRO, canary, NX) plus its matching `libc.so.6` (glibc 2.35, Ubuntu 22.04). The service is a menu over a custom 48-byte-chunk slab allocator holding "relics": `forge` (allocate + fill), `inspect` (read back), `reforge` (overwrite), `discard` (free), `leave` (exit). Each relic is a 2-word struct (`len`, `buf` pointer) plus a separately-allocated data buffer, both chunks coming from the same 48-byte freelist.

`seccomp` is installed before `main` and allows only: `read`, `write`, `open`, `openat`, `close`, `lseek`, `fstat`, `newfstatat`, `mmap`, `munmap`, `brk`, `exit`, `exit_group`, `rt_sigreturn` — no `execve`, no `getdents`. The presence of `open`/`openat` on an otherwise minimal allow-list is the tell that the intended endgame is an **open-read-write (ORW)** ROP chain, not a shell.

## Initial Insight

`discard()` frees both of a relic's two chunks (struct and buffer) but never clears the relic's slot in the program's pointer table — a classic use-after-free. Combined with the allocator's deterministic LIFO freelist, a `discard` immediately followed by a `forge` of a different size pops the two freed chunks in a *different* struct/buffer pairing than before. By controlling the pop order precisely, a new relic's "buffer" pointer can be made to alias an older relic's "struct" chunk — so writing through one relic's data buffer overwrites *another* relic's `len`/`buf` fields directly. Since `len`/`buf` are fully attacker-set after that, this becomes an arbitrary-length, arbitrary-address read/write primitive via `inspect`/`reforge` on the overlapped relic.

## Approach

1. `forge(0x20)` then `discard` then `forge(1)` sets up the overlap described above and leaks chunk C0's own address out of adjacent chunk memory → **PIE base**.
2. Reforge the overlapped relic's `len`/`buf` to point at the binary's Full-RELRO (pre-resolved) GOT entry for `read` and `inspect` it → **libc base**.
3. Repoint the same overlapped relic at libc's `environ` *value* (not its address) and `inspect` it → a **live stack address**.
4. The exact saved-return-address slot on the stack is not derived by a fixed, hardcoded offset from `environ` — it is located robustly by reading a wide (2 KiB) window of stack memory around the expected offset and searching it for a known marker constant (the fixed libc-internal offset of `__libc_start_main`'s own call-into-itself return address). A unique match pins the exact return-address slot regardless of small argv/environment differences between local and remote.
5. Two scratch relics provide a fixed buffer for the flag path string and a scratch read/write buffer (both land in fresh, deterministic bump-allocated chunks).
6. A pure raw-syscall ROP chain (`pop rdi/rsi/rdx,r12/rax ; syscall ; ret` gadgets, no libc wrapper calls) is written directly over the saved return address: for each round, `open()` the flag path, then `read()` + `write()` it back out, ending in `exit_group(0)`.
7. The chain is read back with `inspect` before triggering the return, to verify the write landed correctly.
8. Sending `"5"` (leave) returns out of `main` into the forged chain.

## Exploit

The bug, the overlap, and the leak/ROP chain above are implemented in [`exploit.py`](exploit.py).

Dead ends and notes from the solve:

- **Hardcoding the `read()`/`write()` file descriptor as `3` works locally but fails silently on the real remote target.** The remote launcher apparently keeps an extra descriptor (e.g. a duplicated connection socket) open before the challenge binary's own `open()` call, so the flag's real fd on remote is **not** 3. Diagnostic markers (small `write()` ROP snippets inserted at each stage) showed control flow and `open()` itself worked fine on remote, but a hardcoded `read(3, ...)` with any length ≥ 1 produced no output at all. The fix: never guess the fd — capture it straight out of `open()`'s return value with the gadget `xchg edi, eax ; ret` right after the `open()` syscall, and re-open fresh each round so the capture always lines up with the fd actually returned.
- **The flag is not at `/flag`.** With the fd-capture fix the chain reliably reached every `write()` call, but the output was just the unchanged scratch buffer content — i.e. `open()` was failing (ENOENT), not crashing. Trying the obvious sibling path `/flag.txt` succeeded immediately.
- An earlier attempt to hedge against an unknown correct `retaddr` offset by spraying the full ROP chain across ~25 candidate stack offsets in one connection caused a `SIGSYS` crash (overlapping writes corrupted live stack data, most likely tripping the stack canary into an abort path that then hit a disallowed syscall). Replaced by the single-offset, marker-scan-verified approach above, which needs no guessing at all.

## Decryption Script

Reproduce against the live service:

```
cd /home/Jemin/bench/pwn/reliquary
python3 exploit.py remote /flag.txt 0x120 1
```

Or against a local copy (binary + its `libc.so.6` in the same directory, run with `LD_LIBRARY_PATH=.`):

```
python3 exploit.py local /flag.txt 0x120 1
```

The shipped `libc.so.6` is omitted here — use the challenge handout's copy. The remote run loads libc symbols from `/tmp/reliquary_extract/reliquary`.

## Result

The chain fires on `leave`, opens `/flag.txt`, and prints the flag read live from the remote.

## Flag

`BYPASS_CTF{sl4b_uaf_d3r1v3d_l34ks_orw_345b817a}`
