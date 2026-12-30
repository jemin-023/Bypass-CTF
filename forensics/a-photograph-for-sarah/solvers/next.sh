#!/bin/bash
# usage: next.sh N  (adds aN.txt as answer N, decrypts, shows page N+1)
cd /root/w
python3 -I s/add.py ans.json $1 a$1.txt
python3 -I s/dec.py d3/cfg.json d3/token.txt ans.json pages | tail -1
n=$(printf '%02d' $(($1+1)))
python3 -I s/show.py pages/page$n.txt | cut -c1-${2:-3500}
python3 -I s/ext.py pages/page$n.txt p/$n
