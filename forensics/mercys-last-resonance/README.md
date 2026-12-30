# Mercy's Last Resonance

**Category:** Forensics · **Points:** 150

## Challenge Overview

`Mercys_Last_Resonance.wav` is 21,206,522 bytes: a RIFF/WAVE file, PCM16, stereo, 24 kHz. The left and right channels carry the I and Q parts of a complex signal. It has three chunks:

| chunk | offset | size | content |
|---|---|---|---|
| `fmt ` | 12 | 16 | PCM, 2 channels, 24000 Hz, 16 bit |
| `MRCY` | 36 | 1029 | JSON "register" describing the stage-1 modulation |
| `data` | 1074 | 21,205,440 | 5,301,360 IQ frames |

The data is in two parts:
- **Frames 0 to 3,292,799** have constant amplitude (|z| = 1550). These are 980 pages × 35 symbols × 96 frames. This part is stage 1.
- **Frames 3,292,800 to the end** are 240 passes × 8369 frames (24 banks × 10 receivers). This part is stage 2. The register's `capture_offset_frames: 3292800` marks where it starts.

## Initial Insight

The left and right channels are the I and Q parts of a radio signal, not audio. The `MRCY` chunk describes how the first part is modulated, and each decoded stage explains the next.

## Approach

1. Chirp FSK, Reed-Solomon and zlib.
2. MIMO deconvolution, sweep fitting, an intersection graph and a route search.
3. Weighted constraint selection.
4. Subset sum, then the final envelope.

## Key Derivation & Decryption

### Stage 1: chirp FSK, Reed-Solomon, zlib

The `MRCY` JSON defines the symbols. Each symbol is 96 frames with frequency `f(n) = 700 + 320a + 250·b·n/96` (a chirp), and `symbol = 17a + b` (0..256). The initial phase is unknown, and a whole page may be conjugated (inverted quadrature wiring).

1. I built all 257 templates and correlated each symbol non-coherently (|⟨z, template⟩|). Each page was tested both as recorded and conjugated, and the orientation with the higher total score was kept. The two orientations differ by about 148,800 vs 3,300, so the choice is never in doubt. Symbol 0 of every page is the pilot, 256.
2. Page index = `s1 + 257·s2`. The remaining 32 symbols are evaluations at x = 1..32 of a polynomial of degree at most 23 over F_257, i.e. Reed-Solomon codewords. I decoded them with Berlekamp-Welch (linear algebra mod 257). All 980 pages decoded, with 1 to 4 errors per page and 2,472 symbols corrected in total.
3. I joined the coefficient bytes in page order, cut them to 23,514 bytes and inflated them with zlib. The result is a 39,314-byte JSON spec ("Firefly medical acoustics / interchange archive 24").

### Stage 2: MIMO deconvolution, sweep fitting, intersection graph, route

The spec explains how to read the second part:
- **Pass layout.** Each pass contains an 11-frame sync, 2 address frames (bank and receiver), calibration (8 sources × 3 replicas × 5 frames) and 8192 observation frames at sync+133. Each pass also has a lag of 0..31 frames and a wiring that is one of 8 variants (axis swap × two polarities). I found both for every pass by matching the known sync exactly. The address gave (bank, receiver), and all 240 combinations appear exactly once.
- **Channel matrix.** I took a per-sample majority vote over the 3 calibration replicas, since at most one replica is damaged. Dividing by the 2500 impulse gives integer tap matrices M_t[r, s] for t = 0, 1, 2.
- **Deconvolution.** `Y[n] = M0 S[n] + M1 S[n-1] + M2 S[n-2]`. For each frame I subtracted the known history, solved by least squares on the live receivers (erasures are 32767,32767, and at least 8 receivers are live), and rounded to integers. The residual was exactly 0 on every frame of every bank.
- **Sweep fitting.** I took the instantaneous frequency `angle(S[n+1]·conj(S[n]))·Fs/2π`, skipping zero-amplitude gaps, with weights based on amplitude. For each clock value (−3..3) and allowed rho, I fitted `f·(1 + rho·u/4) = Σ c_k u^k` by weighted least squares in u. The right (clock, rho) is the one whose coefficients land on the lattice `c_k ∈ 16^k·Z`: the best choice is within 0.011 of a lattice point and the next best is more than 0.2 away. Choosing by fit residual instead picked the wrong rho in R mode (see dead ends).
- **Edges.** For each of the 28 pairs in a bank, I checked whether the numerator difference, rewritten in x = 16u, is ±g·Π(x − r) with integer roots in the registered ranges and g in range. Every bank has exactly 4 such pairs, and together they cover all 8 sources (a perfect matching). Edge records follow the given format: source = first root − 1, destination = last root − 12, tag per mode, and area_ticks = 12·Σ|∫D|, which I computed exactly with Fractions.
- **Route.** I looked for one edge per bank, chained destination to source, starting at 2 and finishing at 1. 358 million paths meet those conditions, so I searched them meet-in-the-middle (forward over banks 0–13, backward search over banks 14–23) under both modular checks. Exactly **one** route survives.
- **Envelope.** key = SHA-256(compact JSON of the 24 records), keystream = HMAC-SHA256(key, counter in 4-byte big-endian), XOR with the ciphertext. The SHA-256 matches. The plaintext is the "Cross-bank phase audit" JSON.

### Stage 3: weighted constraint selection

Choose one of the 8 sorted numerator equations per bank so that the total weight of disagreeing rows is as small as possible. A row checks `op(proj_L(x_l), proj_R(x_r)) mod m`, where `proj(P, x) = Σ c_k x^k 16^(d−k)`. Rows only link banks b to b+1 and b to b+2, so I used a backward DP over states (x_{b−1}, x_b), 64 states per step, and then rebuilt the answer forward taking the smallest index that stays optimal. This breaks ties lexicographically, as the spec requires. The minimum is **48**, matching the given `minimum_weighted_disagreement`. The selection is `[6,7,1,5,4,5,2,4,7,6,3,6,7,0,7,3,4,0,1,0,1,1,0,7]`. Each chosen equation's partner comes from its bank's recognized pair. Opening the envelope gave the "Mercy polarity ledger", and its SHA-256 matches.

### Stage 4: subset sum and final envelope

There are 56 entries: the 3 lexicographically smallest edges from each of banks 0–7 and the 2 smallest from each of banks 8–23. Each weight is `w_e` = the first 24 bytes of SHA-256(compact JSON e), read as an integer. I needed bits with Σ b_e·w_e = the given checksum. I solved it with a 4-list meet-in-the-middle (14 items per list, matched on values mod 2^64 and on 11 low bits per bucket, then checked exactly on the full integers). It uses little memory and takes about 25 s. There is exactly one solution: `11010110001111100011010011001010111010000010001010001011`. I swapped the coefficient vectors where the bit is 1, serialized, and opened the final envelope. The SHA-256 matches, and the plaintext is the flag.

## Decryption Script

The scripts are the team's saved solving files, copied unchanged. Paths such as `/home/...` are the ones used while solving.

- [`audit.py`](audit.py)
- [`demod.py`](demod.py)
- [`explore.py`](explore.py)
- [`fit.py`](fit.py)
- [`graph.py`](graph.py)
- [`knap.py`](knap.py)
- [`passes.py`](passes.py)
- [`route.py`](route.py)
- [`solve.py`](solve.py)

**The four stages in order** (from `solve.py`)

```python
def main():
    path = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else None
    meta, x = read_wav(path)
    spec, n0 = stage1(meta, x)
    audit, E, C = stage2(spec, x, n0)
    ledger = stage3(audit, E, C)
    flag = stage4(ledger, E)
    if out:
        os.makedirs(out, exist_ok=True)
        for name, obj in (('stage1_spec.json', spec), ('stage2_audit.json', audit), ('stage3_ledger.json', ledger)):
            json.dump(obj, open(os.path.join(out, name), 'w'), indent=1)
    print(flag)


if __name__ == '__main__':
    main()
```

## Result

```
ulimit -v 1000000; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I solve.py Mercys_Last_Resonance.wav [outdir]
```

It prints the flag on stdout and progress on stderr. If you give `outdir`, it also dumps the decrypted stage JSONs there. It takes about 40 s and stays under the 1 GB address-space cap. Helper modules in the same folder: `demod.py` (templates, RS decoding), `passes.py` (sync/wiring, channel matrix, deconvolution), `fit.py`, `graph.py` (sweep fit, edges), `route.py` (MITM route, envelope), `audit.py` (banded DP), `knap.py` (subset sum). `explore.py` is the exploration script. Intermediate outputs are in `data/`: `stage1.bin`, `stage2.bin`, `stage3.bin`, `edges.json`, `coefs.json`, `out/`, and `solve_stdout.txt` / `solve_stderr.txt` from the final run.

The flag's SHA-256 matches the `plaintext_sha256` in the final envelope.

### Dead ends

- **Choosing (clock, rho) by smallest fit residual** picked rho = 1 for five R-mode banks. Their coefficients then sat about 0.48 off the lattice and gave 0 edges. Choosing by distance to the lattice fixes it.
- **Enumerating all routes naively** (358M paths, each stored as a list) ran out of memory. Meet-in-the-middle on (node, sum1, sum2) solves it with about 100k forward states.
- **Lattice tools** (fpylll, sage) are not installed, and pure-Python LLL at 57 dimensions with 200-bit entries would be slow. The 4-list MITM is the practical subset-sum route here.

## Flag

`BYPASS_CTF{7h3_r3pl4y_4w4k35_wh47_7h3_w0rld_f0r907}`
