import sys;sys.path.insert(0,'/root');sys.setrecursionlimit(20000)
import lib
from lib import *
# name -> (script, rec, start marker, end marker, expr, needs-import-lines)
T={
'Trajectory Forge':(1,0,"t=json.load","t2=json.load","A[0]"),
'State Bus':(2,0,"o=load(2,0)","o=load(2,1)","r"),
'Serpentine Film':(2,1,"o=load(2,1)","if chk(o,r2): save","r2"),
'Balanced Severance':(3,0,"o=load(3,0","o=load(3,1","r"),
'Sealed Cargo':(3,1,"o=load(3,1","save(3","r2"),
'Stripe Morgue':(4,0,"G=collections","open('/root/w/4a'","r"),
'Latent Channel':(5,0,"o=load(5,0","o=load(5,1","r"),
'Fractional Press':(5,1,"o=load(5,1","save(5","s"),
'Glass Orchard: False Plates':(6,0,"print(json.dumps(load(6,0","o=load(6,1","A"),
'Broken Telegraph: Lost Codebook':(6,1,"o=load(6,1","if A and len(res)","res"),
'Transposed Bitplanes':(7,0,"o=load(7,0","o=load(7,1","a"),
'Weighted Syntax':(7,1,"o=load(7,1","print(res);trysave","res"),
'Affine Transport':(8,0,"o=load(8,0","card=load(8,1","a"),
'Mosaic of Salt: Damaged Tesserae':(8,1,"card=load(8,1","print(sols);trysave","sols"),
'Violet Transit: Curfew Network':(9,0,None,None,None),
'Matching Vault':(9,1,None,None,None),
'Mutual Preference':(10,0,"o=load(10,0","o=load(10,1","r"),
'Fragmented Seating':(10,1,"o=load(10,1","trysave(10","A"),
'Binary Lattice':(11,0,"o=load(11,0","o=load(11,1","r"),
'Coupled Placement':(11,1,"o=load(11,1","trysave(11","[','.join(map(str,a))+f'|{best[0]}' for a in best[1]]"),
'Subset Transcript':(12,0,"o=load(12,0","o=load(12,1","A"),
'Reordered Alphabet':(12,1,"o=load(12,1","XX","a"),
'Numbered Shares':(13,0,"o=load(13,0","o=load(13,1","r"),
'Mixed Radix':(13,1,"o=load(13,1","trysave(13","str(v)"),
'Unglossed Register':(14,0,"o=load(14,0","c=load(14,1","r"),
'Erased Stripes':(14,1,"c=load(14,1","trysave(14","out[256:304].decode()"),
'Overlapping Export':(15,0,"o=load(15,0","o=load(15,1","A"),
'Residue Mirror':(15,1,"o=load(15,1","trysave(15","str(x)"),
'Hidden Dendrite':(16,0,"o=load(16,0","o=load(16,1","r"),
'Threefold Budget':(16,1,"o=load(16,1","trysave(16","r2"),
'Rotated Bit Bus':(17,0,"o=load(17,0","o=load(17,1","a"),
'Twofold Inventory':(17,1,"o=load(17,1","trysave(17","A"),
'Sheared Codebook':(18,1,"o=load(18,1","o=load(18,0","r2"),
'Ivory Mosaic: Missing Runs':(18,0,"o=load(18,0","trysave(18","sols"),
'Circular Bloom: Repeated Islands':(19,0,"s=load(19,0","o=load(19,1","sorted(set(sols))"),
'Unwritten Parities':(19,1,"o=load(19,1","trysave(19","r"),
'Factory Interlock':(20,0,"J=load(20,0","o=load(20,1","r"),
'State Echo':(20,1,"o=load(20,1","trysave(20","s+'|'+hashlib.sha256(tb.encode()).hexdigest()"),
'Ghost Instrument: Coupled Sensors':(21,0,"c=load(21,0","h=load(21,1","res"),
'Last Logbook: Anonymous Media':(21,1,"h=load(21,1","trysave(21","r2"),
'Interaction Ghost':(22,0,"o=load(22,0","o=load(22,1","res"),
'Signed Road Register':(22,1,"o=load(22,1","trysave(22","A"),
'Field of Mirrors':(23,0,"b=load(23,0","o=load(23,1","r"),
'Lane Permutation':(23,1,"o=load(23,1","trysave(23","out[256:304].decode()"),
'Calibration Film':(24,0,"o=load(24,0","c=load(24,1","out[256:304].decode()"),
'Causal Order':(24,1,"c=load(24,1","trysave(24","sols"),
'Perspective Survey':(25,0,"o=load(25,0","o=load(25,1","A"),
'Projection Calc':(25,1,"o=load(25,1","trysave(25","res"),
'Sequence Alignment':(26,0,"o=load(26,0","c=load(26,1","r"),
'Differential Stream':(26,1,"c=load(26,1","trysave(26","out[256:304].decode()"),
'Nonlinear Parity':(27,0,"o=load(27,0","o=load(27,1","r"),
'Congruence Matrix':(27,1,"o=load(27,1","trysave(27","r2"),
'Interference Spectrum':(28,0,"o=load(28,0","c=load(28,1","r"),
'Archive of Echoes: Broken Directory':(28,1,"c=load(28,1","trysave(28","sols"),
'Relative Datum':(29,0,None,None,None),'Network Projection':(29,1,None,None,None),
'Composite Register':(30,0,"o=load(30,0","o=load(30,1","msg"),
'Circular Multiplication':(30,1,"o=load(30,1","trysave(30","A[:1]"),
'Meridian Ash: Broken Datum':(31,0,"c=load(31,0","c=load(31,1","A"),
'Textile Codec':(31,1,"c=load(31,1","trysave(31","sols"),
'Single-Pass Itinerary':(32,0,"o=load(32,0","o=load(32,1","r"),
'Drifted Public Clocks':(32,1,"o=load(32,1","trysave(32","r2"),
'Residue Chronicle':(33,0,"c=load(33,0","o=load(33,1","a"),
'Drift Register':(33,1,"o=load(33,1","trysave(33","r2"),
'Scarred Inscription':(34,0,"o=load(34,0","s=load(34,1","r1"),
'Red Dispatch: Shared Rig':(34,1,"s=load(34,1","trysave(34","r2"),
'Prism Matrix':(35,0,"c=load(35,0","q=load(35,1","[z+'|'+','.join(sorted(b[2])) for z in cand]"),
'Adjacent Powers':(35,1,"q=load(35,1","trysave(35","r"),
'Phase Mesh':(36,0,"o=load(36,0","o=load(36,1","r"),
'Anonymous Scans':(36,1,"o=load(36,1","trysave(36","';'.join(out)"),
'Polyform Foundry':(37,0,"o=load(37,0","g=load(37,1","A"),
'Blackout Timetable':(37,1,"g=load(37,1","trysave(37","r"),
'Copper Ledger: Split Settlement':(38,0,"b=load(38,0","trysave(38","r"),
}
def spec(q,i): return json.load(open(B+'pages/%02d/rec%d.json'%(q,i)))
def violet(q,i):
    o=load(q,i,'network.json');print({k:v for k,v in o.items() if k not in('nodes','edges')})
    ed=[tuple(e[:8])+(tuple(e[8:]),) for e in o['edges']]
    b=route(o,lambda x,t:(t-x[1])%x[0]<x[2],ed);return f"{'>'.join(b[2])}|{b[3]}|{b[0]}|{b[1]}"
def vault(q,i):
    s=open('/root/s09.py').read();c=s[s.index("from collections"):s.index("adj=default")].replace("o['edges']","[]")
    g={'L':load(q,i,'left-register.json'),'R':load(q,i,'right-register.json')};exec(c,g);return g['r2']
def datum(q,i):
    s=open('/root/s29.py').read();a=s[s.index("rc=load(29,0"):s.index("nw=load")];b=s[s.index("import numpy"):s.index("N=25;P")]
    g={};exec("from lib import *\nimport random\nfrom collections import Counter,defaultdict\nfrom itertools import permutations,product,combinations\n"+(a+b).replace('load(29,0',f'load({q},{i}'),g);return g['r1']
def netw(q,i):
    s=open('/root/s29.py').read();b=s[s.index("N=25;P"):s.index("trysave(29")]
    g={};exec(f"from lib import *\nimport random\nrnd=random.Random(1)\nnw=load({q},{i},'network.json')\n"+b,g);return g['r2']
def traj(q,i):
    s=open('/root/s01.py').read();c=s[s.index("F=[("):s.index("print(A)")]
    g={'t':load(q,i,'tracks.json')};exec(c,g);assert len(g['A'])==1,g['A'];return g['A'][0]
def colc(q,i):
    s=open('/root/s01.py').read();c=s[s.index("import hashlib"):s.index("open('/root/ans'")]
    c=c[:c.rstrip().rfind("            if hashlib")]+"            if hashlib.sha256(o[:k].encode()).hexdigest()==t2['answer_sha256']: R=o[:k]\n"
    g={'t2':load(q,i)};exec(c,g);return g['R']
def sable(q,i):
    s=open('/root/s04.py').read();c=s[s.index("T={'um'"):s.index("save(4")]
    g={'c':load(q,i,'parallel-corpus.json')};exec("import collections\n"+c,g);return g['r2']
SP={'Sable Grammar: Fractured Dialects':sable,'Trajectory Forge':traj,'Column Cipher':colc,'Violet Transit: Curfew Network':violet,'Matching Vault':vault,'Relative Datum':datum,'Network Projection':netw}
def solve(q,i):
    n=spec(q,i)['record']
    if n in SP: return SP[n](q,i)
    if n not in T or T[n][2] is None: print('UNKNOWN',q,i,n);return None
    sq,sr,a,b,ex=T[n]
    s=open(f'/root/s{sq:02d}.py').read()
    old=spec(sq,sr)
    if old['specification']!=spec(q,i)['specification']: print('NOTE spec text differs from first time:',n)
    x=s.index(a);y=s.find(b,x);y=len(s) if y<0 else y
    imp='\n'.join(l for l in s.split('\n')[:14] if l.startswith(('import ','from ')) and 'sys.path' not in l)
    if n=='Trajectory Forge': imp+="\nP='/mnt/project-files/ctf/palimpsest-index/pages/01/'"
    pre=[l for l in s[:x].split('\n') if l.startswith(('rnd=','of=','M=[]','A=[]'))]
    code=s[x:y].replace(f'load({sq},{sr}',f'load({q},{i}').replace(f'pages/{sq:02d}/rec{sr}',f'pages/{q:02d}/rec{i}')
    if n=='Trajectory Forge': code=code.replace("t2=json",'').replace("P+'rec0",f"B+'pages/{q:02d}/rec{i}")
    # helpers defined before segment
    helpers=''
    import ast
    tr=ast.parse(s[:x] if True else s)
    for nd in tr.body:
        if isinstance(nd,ast.FunctionDef): helpers+=ast.get_source_segment(s[:x],nd)+'\n'
    g={'__name__':'x'}
    head="import sys,json,random\nfrom lib import *\n"+imp+"\nrnd=random.Random(7);p=257;std='ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';A=[]\nI=lambda d,p:__import__('struct').unpack('<I',d[p:p+4])[0]\n"+helpers
    if n=='Trajectory Forge': pass
    head+='def trysave(*a): pass\ndef save(*a): pass\n'
    exec(compile(head+code,f'{n}','exec'),g)
    return eval(ex,g)
if __name__=='__main__':
    q=int(sys.argv[1]);import os
    n=2 if os.path.exists(B+'pages/%02d/rec1.json'%q) else 1
    A=[solve(q,i) for i in range(n)]
    print('ANS',[str(a)[:200] for a in A])
    if None not in A: trysave(q,A)
