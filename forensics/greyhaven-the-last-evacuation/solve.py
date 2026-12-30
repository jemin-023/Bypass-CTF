#!/usr/bin/env python3
"""Greyhaven chain solver. Usage: python3 -I solve.py <unpacked_evidence_dir>. Read-only."""
import sys,os,csv,json,glob,struct,sqlite3,hashlib,zipfile,itertools,email,collections
from datetime import datetime,timedelta
E=sys.argv[1]
def p(pat): return sorted(glob.glob(os.path.join(E,pat)))
def rows(pat): return list(csv.DictReader(open(p(pat)[0])))
def T(s): return datetime.strptime(s.rstrip('Z'),'%Y-%m-%dT%H:%M:%S')
def db(pat,q):
    c=sqlite3.connect('file:'+p(pat)[0]+'?mode=ro&immutable=1',uri=True); c.row_factory=sqlite3.Row
    return [dict(r) for r in c.execute(q)]

dispatch=[d for d in rows('Evidence_01*/dispatch_register.csv')
 if d['state']=='ISSUED' and d['gate']=='WEST' and d['packet_class']=='EVACUATION' and d['seal'].endswith('7C2F')
 and T('2034-09-17T19:28:55')<=T(d['issued_utc'])<=T('2034-09-17T19:29:20')]
badges={b['badge']:b for b in rows('Evidence_02*/badge_directory.csv')}
reader=rows('Evidence_02*/reader_events.csv')
off={r['workstation']:int(r['offset_seconds']) for r in rows('Evidence_03*/clock_calibration.csv')}
ws=[json.loads(l) for l in open(p('Evidence_03*/*.jsonl')[0])]
mails=[email.message_from_bytes(open(f,'rb').read()) for f in p('Evidence_04*/mail/*.eml')]
dl=db('Evidence_05*/*.sqlite','select * from downloads join visits using(visit_id)')
pngs=[]
for f in p('Evidence_06*/scans/*.png'):
    b=open(f,'rb').read(); o=8; m={'file':os.path.basename(f)}
    while o<len(b):
        L=struct.unpack('>I',b[o:o+4])[0]
        if b[o+4:o+8]==b'tEXt': k,v=b[o+8:o+8+L].split(b'\0',1); m[k.decode()]=v.decode()
        o+=12+L
    pngs.append(m)
d=open(p('Evidence_07*/*.pcap')[0],'rb').read(); o=24; pk=[]
while o<len(d):
    cl=struct.unpack('<I',d[o+8:o+12])[0]; x=d[o+16:o+16+cl]; o+=16+cl
    j=json.loads(x[42:]); j['src']='.'.join(map(str,x[26:30])); pk.append(j)
img=open(p('Evidence_08*/*.img')[0],'rb').read()
bps,spc,res,nf,root,_,_,spf=struct.unpack('<HBHBHHBH',img[11:24])
r0=(res+nf*spf)*bps; data=r0+root*32; recs=[]
for i in range(root):
    e=img[r0+i*32:r0+i*32+32]
    if e[0] in (0,0xE5) or e[11]&0x18: continue
    cl=struct.unpack('<H',e[26:28])[0]; n=struct.unpack('<I',e[28:])[0]
    assert n<=spc*bps
    j=json.loads(img[data+(cl-2)*spc*bps:][:n]); j['file']=e[:8].decode().strip()+'.'+e[8:11].decode(); recs.append(j)
tx=db('Evidence_09*/*.sqlite','select * from transactions')
cat=rows('Evidence_10*/recovery_catalog.csv')
snaps=db('Evidence_11*/*.sqlite','select * from snapshots')
z=zipfile.ZipFile(p('Evidence_12*/*.zip')[0])
clos=rows('Evidence_13*/closure_review.csv')
fd=p('Evidence_10*/fragments')[0]
def recon(bundle,rev,sha):
    idx=collections.defaultdict(list)
    for c in cat:
        if c['bundle_id']==bundle and int(c['revision'])==rev:
            b=open(os.path.join(fd,os.path.basename(c['filename'])),'rb').read(); assert len(b)==int(c['length'])
            idx[int(c['fragment_index'])].append((c['filename'],b))
    hits=[]
    for combo in itertools.product(*[idx[k] for k in sorted(idx)]):
        doc=b''.join(b for _,b in combo)
        if hashlib.sha256(doc).hexdigest()==sha: hits.append(([f for f,_ in combo],doc))
    return {k:len(v) for k,v in idx.items()},hits

found=[]
def log(*a): print(*a)
for D in dispatch:
    log('\n== dispatch',D)
    for r in reader:
        if r['dispatch_id']!=D['dispatch_id']: continue
        b=badges.get(r['badge'])
        ok=r['seal']==D['seal'] and r['decision']=='GRANTED' and r['presence']=='VERIFIED' and b and b['state']=='ACTIVE' and T(b['valid_from_utc'])<=T(r['event_utc'])<=T(b['valid_until_utc'])
        log(' reader',r['session_id'],r['badge'],r['decision'],r['presence'],b and (b['state'],b['role']),'OK' if ok else 'reject')
        for w in ws:
            if w['session_id']!=r['session_id'] or w['dispatch_id']!=D['dispatch_id']: continue
            u=T(w['local_timestamp'])-timedelta(seconds=off[w['workstation']]); dt=(u-T(r['event_utc'])).total_seconds()
            good=ok and w['event_type']=='EXPORT_COMMIT' and w['workstation']==r['workstation'] and 0<=dt<=120
            log('  ws',w['event_type'],w['run_id'],'utc',u.time(),'dt',dt,'OK' if good else 'reject')
            if not good: continue
            for m in mails:
                if m['X-Relay-Run']!=w['run_id']: continue
                mid=m['Message-ID'].strip('<>'); log('   mail',mid,m['X-Relay-Status'])
                if m['X-Relay-Status']!='ACCEPTED': continue
                for x in dl:
                    if x['source_message']!=mid: continue
                    good=x['state']=='COMPLETE' and x['http_status']==200
                    log('    download',x['download_guid'],x['state'],x['http_status'],x['station'])
                    if not good: continue
                    for s in pngs:
                        if s.get('DownloadGUID')!=x['download_guid']: continue
                        log('     scan',s)
                        if s['CaptureState']!='FINAL' or s['Station']!=x['station']: continue
                        for k in pk:
                            if k['capture_id']!=s['CaptureID'] or k['station']!=s['Station']: continue
                            log('      pcap',k['event'],k['ack_id'],k['src'],k['volume'],k['record_tag'])
                            if k['event']!='ACK' or k['src']!='192.0.2.30': continue
                            for R in recs:
                                if (R['volume'],R['record_tag'],R['capture_id'])!=(k['volume'],k['record_tag'],k['capture_id']): continue
                                log('       recorder',R)
                                for t in tx:
                                    if t['journal_ref']!=R['journal_ref'] or t['record_id']!=R['record_id']: continue
                                    log('        journal',t)
                                    if t['state']!='COMMITTED': continue
                                    counts,hits=recon(t['bundle_id'],t['revision'],t['document_sha256'])
                                    log('         candidates per index',counts,'matching combos',len(hits))
                                    for files,doc in hits:
                                        log('         files',files); log('         doc',doc)
                                        key=json.loads(doc)['archive_key']; rev=t['revision']
                                        V=[s2 for s2 in snaps if s2['archive_key']==key and s2['revision']==rev]
                                        for s2 in V: log('          snapshot',s2)
                                        V=[s2 for s2 in V if s2['state']=='VERIFIED' and T(s2['created_utc'])<=T('2034-09-17T20:00:00')]
                                        if not V: continue
                                        S=max(V,key=lambda s2:T(s2['created_utc']))
                                        mb=z.read(S['member_name']); h=hashlib.sha256(mb).hexdigest()
                                        log('          member',S['member_name'],'sha ok',h==S['member_sha256'],mb)
                                        if h!=S['member_sha256']: continue
                                        M=json.loads(mb)
                                        cr=[c for c in clos if c['manifest_id']==M['manifest_id']]
                                        for c in cr: log('           review',c)
                                        for cid in {c['closure_id'] for c in cr}:
                                            g=[c for c in cr if c['closure_id']==cid and c['member_sha256']==h]
                                            roles={c['reviewer_role'] for c in g if c['decision']=='ACCEPTED'}
                                            if roles>={'MEDICAL_REVIEW','GATE_REVIEW'} and not any(c['decision']!='ACCEPTED' for c in g):
                                                found.append((D['dispatch_id'],D['seal'],w['run_id'],k['ack_id'],key,cid,M['seal']))
log('\nCHAINS',found)
for f in found: log('BYPASS_CTF{%s_%s_%s_%s}'%f[2:6])
