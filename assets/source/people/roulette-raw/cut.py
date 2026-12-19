"""The roulette's two cut out of their picture (tries/pair-s3.png; deck 7, plan 7n's place 5) for the casino's own table and stools: `lady(a)`, `croupier(a)`, RGBA, 128 x 96 as the rough (the table's middle column 64,
the floor's line row 88). What the table, its wheel and the chips hide of the croupier is left out, so she is drawn over them with her hands on them; `wheel(a)` the wheel as it was painted there."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; STILL = H / "tries/pair-s3.png"; Y, X = np.mgrid[:96, :128]
LOW = 2                                                         # (the croupier's upper body this much lower: her hand closes on the wheel's knob, the other lies on the felt)
def rgb(p=STILL): return np.array((p if isinstance(p, Image.Image) else Image.open(p)).convert("RGB")).astype(int)
def parts(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; return r, g, b, g - np.maximum(r, b) > 22, (r > 140) & (g > 80) & (r > b + 25) & (r - g < 110)
def out(a, m):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; a = a.copy(); t = m & (g > np.maximum(r, b)); a[t] = a[t].min(-1, keepdims=True)               # (the ground's green on an edge)
    return Image.fromarray(np.dstack((a, m * 255)).astype(np.uint8), "RGBA")
def croupier(a):
    r, g, b, green, skin = parts(a); m = ~green & (X > 44) & (X < 75) & (Y < 57)
    m &= ~((X < 60) & (Y > 51)) & ~((X < 57) & (Y > 50)) & ~((X > 47) & (X < 51) & (Y == 50)) & ~((X > 69) & (Y > 49)) & ~((X > 47) & (X < 69) & (Y > 54) & ~skin & (X > 62))
    m |= skin & (X > 62) & (X < 69) & (Y > 54) & (Y < 58)
    legs = ~green & (X > 50) & (X < 76) & (Y > 73) & (Y < 88); top = np.array(out(a, m)); w = np.zeros_like(top); w[LOW:] = top[:-LOW]   # (64 px tall as painted: 62, as the others who stand)
    w[legs] = np.array(out(a, legs))[legs]; return Image.fromarray(w, "RGBA")
def lady(a):
    r, g, b, green, skin = parts(a); m = ~green & (X < 46) & (Y < 76)
    m &= ~((Y > 49) & (Y < 57) & (X > 38)) & ~((Y > 54) & (Y < 56) & (X > 36)) & ~((Y > 56) & (X > 41) & (b < r)) & ~((Y > 61) & ~(b > r + 6) & ~(skin & (Y > 69) & (X > 34)))
    m &= ~((Y > 69) & (X < 33)) & ~((Y > 64) & (X < 33)); return out(a, m)
def wheel(a):
    r, g, b, green, skin = parts(a); m = ~green & (X > 38) & (X < 61) & (Y > 49) & (Y < 59) & (a.max(-1) < 256); m &= ~((Y == 50) & ((X < 48) | (X > 50))) & ~((Y > 50) & (X < 42) & (Y < 52))
    m &= ~((X > 56) & (Y < 52)) & ~((Y > 56) & (b > r)); m &= ~((X < 42) & ((b > r) | (r > 180))); return out(a, m)
