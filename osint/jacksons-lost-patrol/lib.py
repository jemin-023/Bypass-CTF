import re,json,itertools,collections,hashlib
exec(open('chain.py').read())
def load(k):
    h=open(f'r{k:02d}.html').read()
    return [json.loads(x) for x in re.findall(r'<script type="application/json">(.*?)</script>',h,re.S)]
def finish(k,answers):
    ans='\n'.join(answers);open(f'a{k:02d}.txt','w').write(ans)
    s=dec(k+1,ans);open(f'r{k+1:02d}.html','w').write(s)
    print('STAGE',k,'ok; next size',len(s))
    print(re.sub(r'<script.*?</script>','',s,flags=re.S))
    J=load(k+1)
    for j in J:
        for f in j: print(f['name'],json.dumps(f['json'])[:900],'\n')
