# bash t.sh OUT.jpg COLS shot:frames ...   test stills + contact sheet
o=$1; n=$2; shift 2
for x in "$@"; do s=${x%%:*}; fr=${x#*:}; "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b -P reel.py -- --shot $s --frames $fr --res 540 960 --spp 20 --out test > t_$s.log 2>&1; echo "$s $(grep -a 'Error' t_$s.log | grep -v HIP | head -3) $(grep -ac FRAME t_$s.log) $(grep -a 'File.*line' t_$s.log | tail -1)"; done
py -X utf8 sheet.py $o $n "$@"
