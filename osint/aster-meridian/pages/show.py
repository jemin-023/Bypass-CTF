import re,sys,json,html
h=open(sys.argv[1]).read()
for a in re.findall(r'<article>(.*?)</article>',h,re.S):
  print('=====',html.unescape(re.sub(r'<script.*?</script>','',a,flags=re.S)).replace('<h2>','## ').replace('</h2>','').replace('<pre>','').replace('</pre>',''))
  for s in re.findall(r'<script type="application/json">(.*?)</script>',a,re.S):
    for f in json.loads(s):
      if 'json' in f: t=json.dumps(f['json']);print('  [json]',f['name'],t[:1500]+(' ...(%d)'%len(t) if len(t)>1500 else ''))
      else: print('  [file]',f['name'],{k:(len(v) if isinstance(v,str) else v) for k,v in f.items() if k!='name'})
rest=re.sub(r'<article>.*?</article>','',h,flags=re.S)
print('REST',rest[:500])
