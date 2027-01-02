rm -f exr/wake_*
for s in face wake turn gate open hear resist forget scare letter name dread date radio ask radio2 post scope walker wide bowed sword missile launcher drones; do "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b -P reel.py -- --shot $s --spp 32 --out exr --exr > r_$s.log 2>&1; echo "$s $(grep -ac FRAME r_$s.log) $(date +%T)"; done
