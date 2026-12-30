import sys;sys.path.insert(0,'/tmp/s')
from k import *
o=op(1,open('/tmp/d/dispatch').read());print(len(o) if isinstance(o,list) else o)
json.dump(o,open('/tmp/d/1.json','w'))
for x in o:print(json.dumps(x)[:3500]);print()
