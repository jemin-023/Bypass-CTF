import json,sys
a=json.load(open(sys.argv[1]));a[sys.argv[2]]=open(sys.argv[3]).read();json.dump(a,open(sys.argv[1],'w'),indent=1)
