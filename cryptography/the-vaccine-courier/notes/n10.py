import itertools, zlib
OPS={'ADD':lambda a,b:(a+b)&255,'SUB':lambda a,b:(a-b)&255,'MUL':lambda a,b:(a*b)&255,'XOR':lambda a,b:a^b,
     'ROL':lambda a,b:((a<<(b%8))|(a>>(8-b%8)))&255,'MIX':lambda a,b:(3*a+5*b)&255}
def ev(e,mp):
    st=[]
    for t in e:
        if isinstance(t,int): st.append(t)
        else: b=st.pop(); a=st.pop(); st.append(OPS[mp[t]](a,b))
    assert len(st)==1; return st[0]
def solve(j):
    d=j['evidence'][0]['json']; tags=d['operators']
    good=[]
    for p in itertools.permutations(OPS):
        mp=dict(zip(tags,p))
        bad=sum(ev(c['expression'],mp)!=c['result'] for c in d['calibration'])
        if bad<=d['faults']: good.append(mp)
    assert len(good)==1, good
    mp=good[0]
    msg=bytes(ev(e,mp) for e in d['program'])
    assert zlib.crc32(msg)==d['crc32']
    return msg.decode()+'|'+','.join(f'{t}:{mp[t]}' for t in sorted(tags))
