"""Cut the characters' takes out of the samples the user picked -> en/<take>.mp3.   py cut_chars.py
Ingrid = Lea, Tomas = Adam, doctor = Christopher (Artlist). One read each, cut in the pauses between lines."""
import os, subprocess, imageio_ffmpeg
H = os.path.dirname(os.path.abspath(__file__)); FF = imageio_ffmpeg.get_ffmpeg_exe()
CUTS = dict(c6i1=('ingrid1_lea', 0, 5.45), c7i1=('ingrid1_lea', 5.6, 7.95), c7i2=('ingrid1_lea', 8.3, 10.1), c7i3=('ingrid1_lea', 10.3, 12.3),
            c7i4=('ingrid1_lea', 12.7, 14.84), c5t1=('tomas1_adam', 0, 3.47), c7d1=('doctor1_christopher', 0, 3.8), c7d2=('doctor1_christopher', 4.1, 5.72))
for n, (f, a, b) in CUTS.items():
    subprocess.run([FF, '-y', '-v', 'error', '-i', os.path.join(H, 'samples', f + '.mp3'), '-af', f'atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={b-a-0.03}:d=0.03',
                    '-b:a', '192k', os.path.join(H, 'en', n + '.mp3')], check=True)
