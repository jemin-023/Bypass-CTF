# The Vaccine Courier

**Category:** Cryptography · **Points:** 100

## Challenge Overview

`The_Vaccine_Courier.dat` (139,188 bytes) is laid out as follows:
- `VAC4`, then a uint32 LE length (139,180), then a JSON document. The JSON fills the rest of the file; nothing follows it.
- JSON keys:
  - `records`: 5 coding-theory puzzles.
  - `rule`: how to build the token from the records.
  - `notebook`: 22 sealed pages plus a salt.
- The notebook works the same way as in the Wave 3 "Jackson Gatekeeper" challenge:
  - key_n = SHA256(prev_answer || salt);
  - keystream = HMAC-SHA256(key_n, uint16be(n)||uint32be(ctr));
  - XOR with the base64 body, zlib-inflate, then check the page's SHA-256.
- The first prev_answer is the native token. Each note is a puzzle whose exact canonical answer opens the next note. The last page holds the flag.

## Initial Insight

The notebook is a chain: each note is a puzzle whose exact canonical answer opens the next one. The five records only serve to build the first key.

## Approach

1. Decode the 5 coding-theory records into the native token.
2. Solve notes 1 to 21 in order. Note 22 holds the flag.

## Key Derivation & Decryption

### Stage 0: native token (`common.token`)

1. Extended Hamming(8,4) as specified: nearest of the 16 codewords, 18 words. This gives 72 bits.
2. Affine Boolean (first-order Reed-Muller, 32-bit words): nearest of the 64 codewords. This gives 72 bits.
3. Binary basis code (8x24): nearest of the 256 codewords. This gives 72 bits.
   - Bits are written MSB first; padding is 0.
4. Convolutional code (K=3, outputs parity(z&7) and parity(z&5)): Viterbi decoding with a lexicographic tie-break, ending in state 0. The best path has distance 5. Dropping the 2 tail bits leaves 96 bits.
5. F257 polynomial of degree at most 9, with 4 bad rows out of 22: robust interpolation finds a unique solution. Its 10 coefficients are the bytes.
6. Token = hex of all bytes concatenated: `d8bfe0cff663...9e` (48 bytes). It opens note 1.

### Notes 1 to 21 (`notes/nNN.py`)

Every answer is verified, because only the exact string decrypts the next page. Many notes also carry an `answer_sha256` or CRC32.
1. Two degree-7 polynomials over F65537 given as unordered pairs, with 4 erasures and 9 bad pairs. Robust fit of the sum polynomial finds the bad x's. Then try 2^7 assignments of the pairs to find f; g = sum - f.
2. Archive blocks in two header formats (A little-endian, B big-endian). Remove the whitening, expand the RLE, undo the XOR-delta, and check the CRC. A DFS over the parent-tag/ordinal chain, using the terminal CRC, block count and archive SHA-256 on the card, gives a unique chain.
3. DSSS capture:
   - The pilot gives the timing: base 3 samples per chip, with an extra sample every 19th chip.
   - Correlating each start offset and code candidate against the sync bits finds the two frames.
   - Despread, deinterleave column-major, and correct with Hamming(7,4).
   - Only one frame's CRC32 matches.
4. Canonical Huffman with 4 lengths missing:
   - Try the length permutations that satisfy the Kraft equality.
   - Try burst flips within each window.
   - Undo the 4-lane interleave and decode.
   - The plaintext length and CRC32 give one unique answer.
5. Affine map over GF(31) with an export permutation (majority vote over labels). Robust 7-sample fit, with exactly 9 bad samples. Decrypt the chained (CBC-like) blocks; CRC32 checks.
6. 20-bit affine GF(2) map: robust per-bit fit, then invert the capture.
7. Find the prime from the register tests (at most 5 false). Fit the affine tag relabelling by consensus (exactly 3 false). Then solve as in note 1 with degree 8 and 8 bad pairs.
8. Phase mesh modulo 257 on a complete graph: majority vote over 2-hop paths from the anchor. This marks exactly 260 records as false.
9. Prefix-free lexicon learned by domain intersection and propagation over the 3-symbol examples. Symbol count and CRC32 check.
10. Postfix calculator: 6! operator maps, exactly one with at most 5 mismatches. CRC32 checks.
11. Affine map over F257: robust per-row fit, then invert. answer_sha256 checks.
12. Per-channel discrete log base 3 modulo 65537. Raise to the inverse exponent modulo 65536.
13. For each prime, the root satisfying all tag equations, then CRT. answer_sha256 checks.
14. Möbius map over F257 with infinity: fit from 3 points by nullspace, exactly 9 false. Then invert.
15. Find the roots of a degree-9 polynomial modulo 1,000,003 by exhaustive evaluation.
16. RAID-like XOR parity: rebuild the missing shard and check the archive SHA-256. The answer is the 48 bytes at offset 256.
17. 32-bit affine GF(2) map: robust per-bit fit (17 false bits in total), then invert.
18. 8-bit permutation plus mask: per-bit best match, then invert and correct with Hamming(7,4).
19. Exact rational homography (denominator constant 101): robust 4-point fit, then search [1,11]^2 for the photograph point. Answer: `6,2`.
20. Run the exact square-add operations backwards.
21. Degree-5 polynomial blocks over F257: map lanes to x via calibration, interpolate, and read the coefficients constant-first as ASCII.

Note 22's plaintext (SHA-256 verified) is the flag.

## Decryption Script

The scripts are the team's saved solving files, copied unchanged. Paths such as `/home/...` are the ones used while solving.

- [`chain.py`](chain.py)
- [`common.py`](common.py)
- [`inspect_note.py`](inspect_note.py)
- [`notes/gf2.py`](notes/gf2.py)
- [`notes/modlin.py`](notes/modlin.py)
- [`notes/n01.py`](notes/n01.py)
- [`notes/n02.py`](notes/n02.py)
- [`notes/n03.py`](notes/n03.py)
- [`notes/n04.py`](notes/n04.py)
- [`notes/n05.py`](notes/n05.py)
- [`notes/n06.py`](notes/n06.py)
- [`notes/n07.py`](notes/n07.py)
- [`notes/n08.py`](notes/n08.py)
- [`notes/n09.py`](notes/n09.py)
- [`notes/n10.py`](notes/n10.py)
- [`notes/n11.py`](notes/n11.py)
- [`notes/n12.py`](notes/n12.py)
- [`notes/n13.py`](notes/n13.py)
- [`notes/n14.py`](notes/n14.py)
- [`notes/n15.py`](notes/n15.py)
- [`notes/n16.py`](notes/n16.py)
- [`notes/n17.py`](notes/n17.py)
- [`notes/n18.py`](notes/n18.py)
- [`notes/n19.py`](notes/n19.py)
- [`notes/n20.py`](notes/n20.py)
- [`notes/n21.py`](notes/n21.py)
- [`notes/poly.py`](notes/poly.py)
- [`solve.py`](solve.py)

**Opening a sealed note** (from `common.py`)

```python
def open_note(nb,n,prev):
    page=nb['pages'][n-1]; assert page['number']==n
    key=hashlib.sha256(prev.encode()+bytes.fromhex(nb['salt'])).digest()
    body=base64.b64decode(page['body']); ks=b''; c=0
    while len(ks)<len(body):
        ks+=hmac.new(key,struct.pack('>HI',n,c),hashlib.sha256).digest(); c+=1
    try: pt=zlib.decompress(bytes(a^b for a,b in zip(body,ks)))
    except Exception: return None
    return pt if hashlib.sha256(pt).hexdigest()==page['sha256'] else None
```

**The chain driver** (from `chain.py`)

```python
def main(path, upto=99, save=None):
    o=vm.load(path); prev=vm.token(o)[0]
    nb=o['notebook']
    for n in range(1,len(o["notebook"]["pages"])+1):
        pt=vm.open_note(nb,n,prev)
        if pt is None: print(f'note {n}: failed to open with answer {prev!r}'); return None
        if save:
            os.makedirs(save,exist_ok=True); open(os.path.join(save,f'note{n:02d}.txt'),'wb').write(pt)
        if n==len(nb["pages"]) or n>upto: return pt
        j=json.loads(pt)
        mod=importlib.import_module(f'notes.n{n:02d}')
        ans=mod.solve(j)
        if isinstance(ans,list):  # several readings of the spec: keep the one that opens the next sealed note
            ok=[a for a in ans if vm.open_note(nb,n+1,a) is not None]
            print(f'note {n}: {len(ans)} candidate answers, {len(ok)} open note {n+1}: {ok}', file=sys.stderr)
            assert len(ok)==1
            ans=ok[0]
        prev=ans
        print(f'note {n}: answer {prev[:120]}', file=sys.stderr)
```

## Result

It prints the flag in about 5 s:

```
cd vaccine
python3 -I solve.py The_Vaccine_Courier.dat
```

### Dead ends and notes

- Note 19: my first Gaussian elimination mixed ints and Fractions, which produced floats and no exact fit. It was fixed by using Fractions throughout.
- Note 21: I coded both coefficient orders. Constant-first is the one that matches `answer_sha256`.
- No z3 or scipy is available. Everything uses numpy or pure Python, single process, far below the 1 GB cap.
- The flag cannot be a decoy: it is the final sealed page, and it only decrypts after all 22 links are correct.

## Flag

`BYPASS_CTF{50m3wh3r3_83y0nd_7h3_w4ll}`
