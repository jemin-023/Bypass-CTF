# extract evidence of a page json into dir
import sys,json,base64,os
d=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
for e in d.get('evidence',[]):
    if isinstance(e,dict):
        n=e['name']
        fp=os.path.normpath(os.path.join(out,n)); assert fp.startswith(os.path.abspath(out) if os.path.isabs(fp) else os.path.normpath(out)+os.sep), n
        os.makedirs(os.path.dirname(fp),exist_ok=True)
        if 'base64' in e: open(os.path.join(out,n),'wb').write(base64.b64decode(e['base64']))
        elif 'hex' in e: open(os.path.join(out,n),'wb').write(bytes.fromhex(e['hex']))
        elif 'json' in e: json.dump(e['json'],open(os.path.join(out,n),'w'))
        elif 'text' in e: open(os.path.join(out,n),'w').write(e['text'])
        else: print('other',list(e.keys()))
print(os.listdir(out))
