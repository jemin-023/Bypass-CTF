# Vantage — Writeup

**Category:** Crypto
**Flag:** `BYPASS_CTF{4ff1n3_c1ph3r_f4k3_sb0x_l1n34r_br34k_129_qu3r13s}`

Challenge files: `cipher.py` (public spec of the "VANTAGE" cipher) and `output.txt` (nonce + ciphertext, with the known header `vantage-markets:`).

---

## 1. Initial Insight

The spec presents VANTAGE as "a modern SPN": an 8-bit S-box for confusion, an AES MixColumns MDS matrix for diffusion, and a per-round key mix. Reading the S-box definition shows the problem:

```python
SBOX = [ _rotl8(gmul(x, 0x03), 1) for x in range(256) ]
```

A real S-box is non-linear (AES uses inversion in GF(2^8) before its affine step). This one is just "multiply by the constant 3 in GF(2^8), then rotate the bits left by 1". Both steps are linear over GF(2), so the "S-box" is a fake: it is a 8x8 invertible binary matrix. The assert in the file (`sorted(SBOX) == list(range(256))`) only checks that it is a bijection. Every other layer is also linear or affine:

- MixColumns (`diffuse`): GF(2^8)-linear, so GF(2)-linear.
- Round-key mixing: XOR with a constant, so affine.
- Whitening: XOR with a constant.

So the entire 10-round block cipher is an affine map on 128-bit blocks. That is what the flag text means ("affine cipher, fake sbox, linear break").

The mode is CTR (`keystream_block` encrypts `nonce[:12] || ctr`). Keystream = E_k(counter block). If E_k is affine in its input, the unknown key can be made to cancel between different counter blocks.

## 2. Mathematical / Technical Approach

**Affine form.** Let L be the product of all the linear layers (S-boxes and MixColumns, composed over the 10 rounds). Each round-key XOR adds a constant that the later linear layers transform. By linearity, the total is

    E_k(x) = L(x) XOR c_k

where **L does not depend on the key** and c_k is a single 128-bit constant that depends only on the key (it collects every whitening/round-key term, pushed through the later linear layers). Because S(0) = 0, there is no constant hidden in the S-box either.

**Key cancellation.** For any two inputs a, b and any key k:

    E_k(a) XOR E_k(b) = L(a XOR b)  =  E_0(a) XOR E_0(b)

The right-hand side can be computed by anyone who has `cipher.py`, using an all-zero key (E_0). The real key never has to be recovered.

**Attack on CTR.** Write B_i = nonce(12 bytes) || i (4 bytes, big-endian) for the counter block, KS_i = E_k(B_i) for the keystream and C_i = P_i XOR KS_i for the ciphertext.

1. Known plaintext: the first 16 bytes are `vantage-markets:`, which is exactly one block. So `KS_0 = C_0 XOR header`.
2. For every other block: `KS_i = KS_0 XOR E_0(B_i) XOR E_0(B_0)` (use the zero key for E_0).
3. `P_i = C_i XOR KS_i`.

**About "129 queries".** An affine map on GF(2)^128 is fully determined by its value at 0 plus its value at the 128 basis vectors, i.e. 1 + 128 = 129 evaluations. That would be the number of oracle queries needed to rebuild E_k with no knowledge of cipher.py. This is my reading of the flag text. In the actual solve no oracle existed and no queries were made: the public `cipher.py` evaluated with the zero key already supplied the linear part L. The "129" is flavor text / the theoretical bound. The extra script `verify_affine.py` demonstrates both facts (key-independence of the difference, and exact reconstruction of E_k from 129 queries).

## 3. Implementation

### `solve.py` (the script used to solve it)

```python
import sys
sys.path.insert(0, 'crypto')
from cipher import encrypt_block

nonce = bytes.fromhex("7c7d270478f4b00bbab4afb4")
cipher = bytes.fromhex("f5c366776ce3985e0899f49503e30799c1fb58425ed7a23031befdca47a0635ab0fd6b327decce013a9eb295ea1543eab3da576f3ceace4717a7e48cad2f7d40b290315c7cf1ce0154cbf583")
header = b"vantage-markets:"

# keystream block 0 from known plaintext
ks0 = bytes(cipher[j] ^ header[j] for j in range(16))

# affine property: E_k(a) ^ E_k(b) = M(a^b), key-independent.
# Use zero key to compute the linear differences.
zk = bytes(16)
def blk_in(ctr):
    return bytes(nonce[:12]) + ctr.to_bytes(4,"big")

E0_0 = encrypt_block(zk, blk_in(0))

nblocks = (len(cipher)+15)//16
pt = bytearray()
for i in range(nblocks):
    ksi = bytes(ks0[j] ^ (encrypt_block(zk, blk_in(i))[j] ^ E0_0[j]) for j in range(16))
    chunk = cipher[i*16:i*16+16]
    pt += bytes(chunk[j]^ksi[j] for j in range(len(chunk)))

print(repr(bytes(pt)))
print(bytes(pt).decode('latin1'))
```

Run with `python3 solve.py` (the sys.path line points at the challenge folder so that `from cipher import encrypt_block` works).

## 4. Flag Discovery & Verification

Output of the script:

```
b'vantage-markets:BYPASS_CTF{4ff1n3_c1ph3r_f4k3_sb0x_l1n34r_br34k_129_qu3r13s}'
```

Verification:

- The decrypted text starts with the exact known header `vantage-markets:`. Block 0 of the output matches the header by construction (it was used to derive KS_0), but the other 4 blocks decrypt to clean printable ASCII ending in `}`. That could not happen by chance, so the key-cancellation worked.
- The flag has the expected `BYPASS_CTF{...}` format and the leetspeak text describes the attack ("affine cipher, fake sbox, linear break, 129 queries").
- Re-running `solve.py` gave the same result.

**Flag:** `BYPASS_CTF{4ff1n3_c1ph3r_f4k3_sb0x_l1n34r_br34k_129_qu3r13s}`

## 5. Disconnects / Dead Ends

- No wrong approach was tried. The linearity was clear from the spec on first read, and the script worked on the first run.
- Possible confusion: the flag mentions "129 queries", but there was no query oracle in this challenge (the only data was one fixed capture plus the public `cipher.py`). The count is the theoretical cost of recovering an affine map over 128 bits, not something the solve consumed.
- A full key recovery was never needed (and the master key is not stored anywhere). Anyone who wanted the key could solve the affine system for c_k, but decrypting does not require it.
