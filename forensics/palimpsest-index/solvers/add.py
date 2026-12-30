import sys,json,os
f='/mnt/project-files/ctf/palimpsest-index/answers.json'
a=json.load(open(f)) if os.path.exists(f) else {}
a[sys.argv[1]]=sys.stdin.read().rstrip('\n');json.dump(a,open(f,'w'),indent=1)
