"""How much of each take is not one violin: `low`, the part of its sound under a violin's lowest note (G3, 196 Hz); `other`, the part that is
no harmonic of the one note that best explains each moment (a second player, a chord, or the room's echo). The synthetic line is
a check on the measure itself: one vibrato violin-like voice with an echo, then the same with a cello's line under it.
    python alone.py"""
import subprocess, sys
from pathlib import Path
import imageio_ffmpeg, numpy as np
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 22050; N = 4096; H = Path(__file__).resolve().parent
F = np.fft.rfftfreq(N, 1 / SR); cand = 190 * 2 ** (np.arange(0, 36 * 4) / 48)
MASK = np.array([np.any([np.abs(F - k * f) < max(8, k * f * 0.022) for k in range(1, 25) if k * f < 8000], 0) for f in cand])


def measure(x):
    low, other, sounding = [], [], 0
    for i in range(0, len(x) - N, N // 2):
        s = np.abs(np.fft.rfft(x[i:i + N] * np.hanning(N))) ** 2; s[F < 55] = 0; t = s.sum()
        if t < 1e-3 * N: continue
        sounding += 1; m = np.sqrt(s); low.append(s[F < 185].sum() / t)
        sal = MASK @ m / np.sqrt(MASK.sum(1)); j = int(np.argmax(sal)); other.append(1 - s[MASK[j]].sum() / t)
    return np.mean(low) * 100, np.median(other) * 100, np.mean(np.array(low) > 0.05) * 100


def voice(notes, amp=0.3, n=30):
    t = np.arange(SR * n) / SR; f = np.repeat(notes, len(t) // len(notes) + 1)[:len(t)] * (1 + 0.006 * np.sin(2 * np.pi * 5.6 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sin(k * ph) / k for k in range(1, 12)) * amp
    for d in (0.05, 0.11, 0.19): y = y + 0.3 * np.concatenate((np.zeros(int(d * SR)), y))[:len(y)]
    return y


if __name__ == "__main__":
    line = np.array([440, 494, 523, 659, 587, 523, 494, 440, 392, 440, 523, 587]); print("take   low %   other %   moments with low sound %")
    for n, x in (("(one voice)", voice(line)), ("(voice + cello)", voice(line) + voice(line[::-1] / 3.5, 0.15))): print(n, *(f"{v:7.1f}" for v in measure(x)))
    for p in sorted(H.glob("violin-*.mp3")):
        x = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32); print(p.stem, f"{len(x) / SR:5.1f} s", *(f"{v:7.1f}" for v in measure(x)))
