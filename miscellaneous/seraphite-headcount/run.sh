#!/bin/bash
cd "$(dirname "$0")"; PYTHONIOENCODING=utf-8 exec timeout ${T:-100} /c/Users/TARUN/AppData/Local/Python/pythoncore-3.14-64/python.exe "$@"
