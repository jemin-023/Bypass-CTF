#!/bin/bash
# run a solver isolated, but with lib.py importable
cd "$(dirname "$0")"; exec timeout ${T:-100} py -I -c "import sys;sys.path.insert(0,'.');exec(compile(open('$1',encoding='utf8').read(),'$1','exec'),{'__name__':'__main__'})"
