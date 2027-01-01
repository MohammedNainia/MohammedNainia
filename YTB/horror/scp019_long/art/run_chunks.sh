cd "$(dirname "$0")"
mkdir -p out/chunks
for i in $(seq 0 15); do py prender.py chunk $i 16 > out/chunks/log$i.txt 2>&1 & done
wait
py prender.py join 16
