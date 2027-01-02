until grep -q "^drones" "$1"; do sleep 5; done
for s in scare resist forget; do rm -f exr/${s}_*; done; rm -f exr/open_01[4-9].exr exr/open_02* exr/open_03*
for s in open scare resist forget; do "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b -P reel.py -- --shot $s --spp 32 --out exr --exr > r_$s.log 2>&1; echo "$s $(grep -ac FRAME r_$s.log) $(date +%T)"; done
