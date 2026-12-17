cd "$(dirname "$0")"
for i in $(seq 0 11); do py prender.py chunk $i 12 > out/chunks/log$i.txt 2>&1 & done
wait
py prender.py join 12
