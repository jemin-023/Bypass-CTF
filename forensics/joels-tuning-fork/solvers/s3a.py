import json,numpy as np
d=json.load(open('pages/page03.txt'));card=d['evidence'][1]['json']
tr=np.load('p3_training.npy').astype(float);rec=np.load('p3_recording.npy').astype(float)
N=624;fs=8000
cands=np.array(card['nominal_frequency_candidates'])
def peaks(seg,nfft=1<<16):
    w=np.hanning(len(seg));F=np.abs(np.fft.rfft(seg*w,nfft));fr=np.fft.rfftfreq(nfft,1/fs)
    # top two separated peaks
    i1=F.argmax();F2=F.copy();F2[max(0,i1-int(40/fs*nfft)):i1+int(40/fs*nfft)]=0;i2=F2.argmax()
    return sorted([fr[i1],fr[i2]])
pairs=[]
for k in range(32):
    p=peaks(tr[k*N:(k+1)*N]);pairs.append(p)
pairs=np.array(pairs);print(pairs)
allf=np.sort(pairs.ravel());print(np.round(allf,1))
# ratio to candidates
for f in np.unique(np.round(allf,0)): print(f, f/cands[np.argmin(abs(cands*1.0256-f))])
# envelope of rec
env=np.convolve(np.abs(rec),np.ones(50)/50,'same')
nz=np.nonzero(env>100)[0];print('rec active',nz[0],nz[-1],len(rec))
