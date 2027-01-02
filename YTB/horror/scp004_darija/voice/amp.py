"""voice loudness per frame (12 fps) -> ../reel/amp.npy"""
import numpy as np, subprocess, imageio_ffmpeg
x = np.frombuffer(subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-i', 'narration.mp3', '-ac', '1', '-ar', '24000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); n = int(84.2 * 12) + 2; x = np.pad(x, (0, max(0, n * 2000 - len(x)))); a = np.sqrt((x[:n * 2000].reshape(n, 2000) ** 2).mean(1)); np.save('../reel/amp.npy', np.clip(a / np.percentile(a, 95), 0, 1))
