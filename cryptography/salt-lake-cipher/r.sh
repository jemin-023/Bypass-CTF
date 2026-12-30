#!/bin/bash
cd /home/Jemin/bench/crypto/saltlake
O=/tmp/r2.txt
(ulimit -v 3000000; export OPENBLAS_NUM_THREADS=1; timeout ${T:-120} python3 -I -u run2.py archive/unsealed.bin DISPATCH-7273EA76C863A0149C0EB719A07BD38D95FB37F7FB16FD30 archive/entries > $O 2>&1)
grep -E "^folio" $O | tail -1 | cut -c1-200
grep -vE "^folio" $O | cut -c1-${W:-3000}
