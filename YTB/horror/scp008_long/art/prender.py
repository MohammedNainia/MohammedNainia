"""Render the SCP-008 long-form picture in parallel chunks, then join them with the narration.
    py prender.py chunk I N     ->  out/chunks/c<I>.mp4 (frames I/N of the whole, picture only)
    py prender.py join N        ->  ../scp008_full_narration.mp4 (all chunks + voice/preview_en.mp3)"""
import os, sys, subprocess
import imageio_ffmpeg
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FF = imageio_ffmpeg.get_ffmpeg_exe(); FPS = 24; CH = os.path.join(HERE, 'out', 'chunks'); os.makedirs(CH, exist_ok=True)
if sys.argv[1] == 'chunk':
    import anim
    i, n = int(sys.argv[2]), int(sys.argv[3]); total = int(anim.TEST_END * FPS); a, b = total * i // n, total * (i + 1) // n
    out = os.path.join(CH, f'c{i:02d}.mp4')
    p = subprocess.Popen([FF, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(a, b):
        p.stdin.write(anim.frame(f / FPS).tobytes())
        if (f - a) % 240 == 0: print(i, f - a, '/', b - a, flush=True)
    p.stdin.close(); p.wait(); print('done', i, flush=True)
else:
    n = int(sys.argv[2]); lst = os.path.join(CH, 'list.txt')
    open(lst, 'w').write(''.join(f"file 'c{i:02d}.mp4'\n" for i in range(n)))
    vo = os.path.join(HERE, '..', 'voice', 'preview_en.mp3'); out = os.path.join(HERE, '..', 'scp008_full_narration.mp4')
    subprocess.run([FF, '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-i', vo, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '160k', '-af', 'apad', '-shortest', out], check=True); print('joined', out)
