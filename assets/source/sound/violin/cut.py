"""Le Bistro's violinist's music (the user, 2026-12-18: the opening, "more slow and fitting the scene", and "make the loop sound good") out of
bach-allemande-cc0.ogg: from its first D (0.50 s) to the end of the long C sharp at 34.47 s, the note that leads back to D, where the
player changes bow: so the end goes on into the beginning. The room's ring of that last note, cut off with it, is made again (the
note through a dying noise, at the level the recording has there) and laid over the start. One gain for the whole, no levelling: the swell
of the long notes is the player's.

-> ../../../sound/violin.mp3: the loop with PAD s of its own end before it and of its own beginning after it, so that it repeats
   without a click whatever silence the coding puts at its head (played from PAD to PAD + the loop's length: `VIOLIN` in src/config.js)
-> loop-twice.mp3: the loop twice, to listen to the join (at its 34 s). python cut.py"""
import subprocess
from pathlib import Path
import imageio_ffmpeg
import numpy as np
H = Path(__file__).resolve().parent; FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 44100
A, B, OVER, PAD = 0.50, 34.47, 0.03, 0.25


def read(p, af="anull"):
    return np.frombuffer(subprocess.run([FF, "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-af", af, "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)


def write(x, p):
    subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "libmp3lame", "-b:a", "112k", str(p)], input=x.astype(np.float32).tobytes(), check=True)


def loop():
    x = read(H / "bach-allemande-cc0.ogg", "highpass=f=150"); n = lambda s: int(round(s * SR)); o = n(OVER)
    body = x[n(A):n(B)].copy(); after = x[n(B):n(B) + o]; before = x[n(A) - o:n(A)]; k = np.linspace(0, 1, o)
    # (The two bow changes faded into each other over 30 ms.)
    body[-o:] = body[-o:] * (1 - k) ** 0.5 + before * k ** 0.5; body[:o] += after * (1 - k) ** 0.5 * 0
    last = x[n(33.95):n(B)]; t = np.arange(n(1.6)) / SR; ir = np.random.default_rng(4).standard_normal(len(t)) * np.exp(-t * 6.9 / 1.1)
    m = len(last) + len(ir); ring = np.fft.irfft(np.fft.rfft(last, m) * np.fft.rfft(ir, m), m)[len(last):len(last) + n(1.2)]
    want = 10 ** (-33 / 20); ring *= want / np.sqrt((ring[:n(0.05)] ** 2).mean()); body[:len(ring)] += ring * np.linspace(1, 0, len(ring))
    return body * (0.8 / np.abs(body).max())


if __name__ == "__main__":
    b = loop(); p = int(PAD * SR); write(np.concatenate((b[-p:], b, b[:p])), H.parents[2] / "sound" / "violin.mp3"); write(np.concatenate((b, b)), H / "loop-twice.mp3")
    print("the loop", round(len(b) / SR, 4), "s")
    y = read(H / "loop-twice.mp3"); j = len(b); w = int(0.02 * SR)
    print("level round the join, dB, every 20 ms:", [int(round(20 * np.log10(np.sqrt((y[j + i * w:j + (i + 1) * w] ** 2).mean()) + 1e-6))) for i in range(-12, 20)])
    print("largest step between samples at the join", round(float(np.abs(np.diff(y[j - 900:j + 900])).max()), 4), "; in the whole", round(float(np.abs(np.diff(y)).max()), 4))
