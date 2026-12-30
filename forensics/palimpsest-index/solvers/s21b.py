import sys;sys.path.insert(0,'/root')
from lib import *
h=load(21,1,'headers.json');print({k:v for k,v in h.items() if k!='headers'},len(h['headers']))
for m in('amber','obsidian'):
    x=load(21,1,m+'.json');print({k:v for k,v in x.items() if k!='fragments'},len(x['fragments']))
