# sys.path points at the challenge directory; adjust if needed.
import sys
sys.path.insert(0, '/home/Jemin/bench/wave4/crypto')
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
