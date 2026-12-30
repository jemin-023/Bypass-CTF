import sys,wave,itertools,numpy as np
from PIL import Image
D,S=sys.argv[1:3]
x=np.concatenate([np.frombuffer(wave.open(f"{D}/Transmission_0{i}.wav").readframes(10**7),"<i2") for i in(1,2,3)]).astype("float32")
N=1024;h=240
m=np.array([np.abs(np.fft.rfft(x[i:i+N]*np.hanning(N))) for i in range(0,len(x)-N,h)]).T
f=np.arange(m.shape[0])*24000/N
pk=int(m.mean(1).argmax());print("tone Hz",f[pk],"shape",m.shape)
e=np.array([np.abs(np.dot(x[i:i+240],np.exp(-2j*np.pi*f[pk]*np.arange(240)/24000))) for i in range(0,len(x)-240,120)])
on=e>e.max()*.5
runs=[(k,len(list(g))) for k,g in itertools.groupby(on)]
from collections import Counter
print(sorted(Counter(runs).items()))
u=min(n for k,n in runs[1:-1] if n>4)
M=dict(zip("A B C D E F G H I J K L M N O P Q R S T U V W X Y Z 0 1 2 3 4 5 6 7 8 9".split(),".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --.. ----- .---- ..--- ...-- ....- ..... -.... --... ---.. ----.".split()))
M.update({"_":"..--.-","{":"-.--.","}":"-.--.-"});R={v:k for k,v in M.items()}
s=""
for k,n in runs: s+=("-" if n>2*u else ".") if k else ("" if n<2*u else " " if n<5*u else " / ")
print(s);print("".join(R.get(c,"<"+c+">") if c!="/" else " " for c in s.split()))
mm=20*np.log10(m+1);b=mm[(f>2500)&(f<9500)][::-1]
l,q=np.percentile(b,[40,99.5]);im=(np.clip((b-l)/(q-l),0,1)*255).astype("uint8")
Image.fromarray(im).resize((1900,700),3).save(S+"/text.png")
