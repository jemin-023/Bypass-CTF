# Dead Air (dead drop radio capture)

**Category:** Hardware · **Points:** 150

## Challenge Overview

> A dead drop radio was left recording on a rooftop antenna for one night. What came through was not voice. Someone, or something, was clocking out bits on a wire, in bursts, with long silences between them.
>
> The capture has two channels. One of them is the wire that matters. The other is just the city at night. Nobody told you the speed of the line, the size of a packet, or how the bytes are scrambled.

We are given a VCD logic capture with `DATA` and `NOISE` channels.

## Initial Insight

This is plain asynchronous serial. The shortest pulse on a line gives the bit time.

## Approach (signal analysis, then known plaintext)

1. The shortest pulse on `DATA` is 42.633015 µs, about 23,456 baud.
2. Only 8N1, least significant bit first, decodes with no errors, giving 143 bytes. `NOISE` is the decoy.
3. Each burst is 3 bytes: `seq`, `data`, `check`, with `check = seq XOR data`. 34 packets pass and cover positions 0 to 33. 13 decoys fail.
4. The known start `BYPASS_CTF{` reveals the scramble.

## Key Derivation & Decryption

```
data[seq] = rol4(flag[seq]) XOR (0x37 + seq)
flag[seq] = rol4(data[seq] XOR (0x37 + seq))      # rol4 swaps the two halves of a byte
```

## Decryption Script

The code below is the saved solving code, copied byte for byte. Paths such as `/tmp/...` are the ones used while solving.

**[`ho.py`](ho.py)**: turns the VCD capture into a bit string at the shortest pulse width

```python
import collections
T=[];t=0;v=None
for l in open('/tmp/ho/handout/capture.vcd'):
  l=l.strip()
  if l.startswith('#'):t=int(l[1:])
  elif l.endswith('d') and l[0] in '01':T.append((t,int(l[0])))
print(len(T),T[:5])
D=[(T[i+1][0]-T[i][0],T[i][1]) for i in range(len(T)-1)]
m=min(d for d,_ in D);print('min',m)
print(sorted(collections.Counter(round(d/m,1) for d,_ in D).items())[:40])
bits=''
for i in range(len(T)-1):
  n=round((T[i+1][0]-T[i][0])/m);bits+=str(T[i][1])*n
print(len(bits),T[-1][0]/m)
print(bits[:600])
open('/tmp/ho/bits.txt','w').write(bits)
```


```
DATA wire: bit period 42.633015 us (~23456 baud), UART 8N1 LSB-first, 143 bytes.
3-byte bursts: seq, data, check=seq^data. 34 pass (seq 0..33); 13 decoys fail.
Unscramble: plain = rol4(data ^ (0x37+seq)).
Flag: BYPASS_CTF{B4UD_R4T3_1S_NOT_G1V3N}
```

> **Not saved:** the code for the UART framing, packet check and unscrambling. Only `ho.py` and the notes were kept, so follow the formulas above for those steps.

## Result

The 34 good packets, unscrambled and put in sequence order, spell the flag.

## Flag

`BYPASS_CTF{B4UD_R4T3_1S_NOT_G1V3N}`
