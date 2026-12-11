"""Render a stretch of the SCP-004 long-form with the narration only (a test cut, no music or effects yet).
    py render.py A B [name]   ->  ../<name>.mp4 (1920x1080, 24 fps)"""
import os, sys, subprocess
import imageio_ffmpeg
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import anim
FF = imageio_ffmpeg.get_ffmpeg_exe(); FPS = 24
a, b = float(sys.argv[1]), float(sys.argv[2]); name = sys.argv[3] if len(sys.argv) > 3 else f'test_{int(a)}_{int(b)}'
out = os.path.join(HERE, '..', name + '.mp4'); vo = os.path.join(HERE, '..', 'voice', 'preview_en.mp3')
cmd = [FF, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(FPS), '-i', '-',
       '-ss', str(a), '-t', str(b - a), '-i', vo, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium',
       '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-af', 'apad=whole_dur=%.3f' % (b - a), '-shortest', out]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
n = int((b - a) * FPS)
for i in range(n):
    p.stdin.write(anim.frame(a + i / FPS).tobytes())
    if i % 240 == 0: print(f'{i}/{n}', flush=True)
p.stdin.close(); p.wait(); print('done', out)
