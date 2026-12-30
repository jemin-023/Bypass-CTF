python3 -I solve.py Quarantine_Ward_Six.sqlite | grep -E "NOTE" | tail -2
n=$(ls note*.txt | sort -V | tail -1); echo $n; python3 -I show.py $n ${1:-500} 2>/dev/null || cat $n
