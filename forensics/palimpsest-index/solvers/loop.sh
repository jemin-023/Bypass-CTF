while :; do
 q=$(python3 -I -c "import json;print(len(json.load(open('/mnt/project-files/ctf/palimpsest-index/answers.json')))+1)")
 echo "== $q $(cat /mnt/project-files/ctf/palimpsest-index/pages/$q/rec*.json | grep -o '"record": "[^"]*"' | tr '\n' ' ')"
 timeout 500 python3 -I ~/auto.py $q > /tmp/o 2>&1
 grep NOTE /tmp/o
 if grep -q '^UNLOCKED' /tmp/o; then python3 -I ~/dec.py > /tmp/d; [ $q -ge 60 ] && break; else tail -8 /tmp/o | cut -c1-700; break; fi
done
