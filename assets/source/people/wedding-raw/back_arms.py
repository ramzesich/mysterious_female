"""The planner from behind with the cake before her: her own back picture, her left arm (bent forward already, it held the clipboard: its elbow 31 px up, level with the tray) on both sides, the hanging
one gone (the user, 2026-12-17: "Don't you see that her arms/hands are too low", of a generated one with its elbows at her waist). tries/back-own.png, on the green as the others."""
from pathlib import Path
import numpy as np
from PIL import Image
import sets as S
a = np.array(S.fr(S.W["planner"]["back"])); L = 26                 # (columns counted from 26)
b = a.copy()
for y in range(40, 50):
    for i in range(4, 9): b[y, L + 26 - i] = a[y, L + i]
    b[y, L + 23:] = 0
for y in range(50, 60): b[y, L + 20:] = 0
b[59, L + 18:L + 20] = b[58, L + 18:L + 20]          # (the skirt's edge, where the hand's outline closed)
o = Image.new("RGBA", (96, 84), S.GREEN); o.alpha_composite(Image.fromarray(b), (8, 2)); o.save(Path(__file__).resolve().parent / "tries/back-own.png")
