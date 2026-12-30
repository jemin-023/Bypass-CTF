import json,sys
d=json.load(open(sys.argv[1]))
def sh(o,dep=0):
    for k,v in o.items():
        if k=='evidence':
            for e in v:
                print('EVID',{k2:(v2 if k2 not in('base64','hex') else ('<%d>'%len(v2))) for k2,v2 in e.items()} if isinstance(e,dict) else e)
        else: print(k,':',json.dumps(v)[:3000])
sh(d)
