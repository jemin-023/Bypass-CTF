import json, sys
j=json.load(open(sys.argv[1]))
print(j['description'])
def sh(v,d=0):
    s=json.dumps(v)
    return s if len(s)<250 else s[:250]+f'... (len {len(v) if hasattr(v,"__len__") else "?"})'
for e in j['evidence']:
    print('==',e['name'])
    for k,v in e.items():
        if k=='name': continue
        if isinstance(v,dict):
            for kk,vv in v.items(): print('  ',k,'.',kk,':',sh(vv))
        else: print('  ',k,':',sh(v))
for k in j:
    if k not in('note','description','evidence'): print(k, sh(j[k]))
