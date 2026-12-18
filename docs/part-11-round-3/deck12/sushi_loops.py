"""The Sushi Bar's three on their loops, in place over the game's view: sushi-loops.gif (10 pictures a second), sushi-loops.png (moments of it)."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "tools"), str(R / "assets/source/people/sushi-raw")]
import numpy as np
import build_sushi as bs, sushi_preview as sp, sushi_rough as sr, clips
from build_atrium import washed
from PIL import Image, ImageDraw, ImageFont
OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 16); clips.build(); P = clips.OUT; w = lambda q: washed(q, 0.08)
room = bs.room(); g = bs.glass(room); r = np.array(w(Image.fromarray(room).convert("RGBA"))); r[g] = 0; base = sr.now.copy(); ed = base.copy(); bg = Image.new("RGBA", (384, 128)); bg.paste(sp.SEA, (0, 0)); bg.alpha_composite(Image.fromarray(r)); base.paste(bg, (10, 8)); d = ImageDraw.Draw(base); d.rectangle((10, 136, 393, 139), fill=(44, 34, 40)); base.paste(sr.PIC, (288, 54))
for p, q in ((0, 17), (387, 404)): base.paste(ed.crop((p, 0, q, 148)), (p, 0))
her = Image.open(R / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84)); m, t, e = P["sushi_master"], P["sushi_tourist"], P["sushi_expert"]
M, T, E = m["press"] + m["set"], t["slip"] + t["slip"] + t["eat"], e["eat"]
def frame(k):
    im = base.copy(); q = M[k % len(M)].transpose(Image.FLIP_LEFT_RIGHT); im.alpha_composite(q, (10 + 152, 8 + 38))
    for x, y, ww, h in ((159, 88, 67, 10), (128, 98, 128, 30)): im.paste(base.crop((10 + x, 8 + y, 10 + x + ww, 8 + y + h)), (10 + x, 8 + y))
    im.alpha_composite(w(T[k % len(T)]), (10 + 92, 8 + 48)); im.alpha_composite(w(E[k % len(E)]), (10 + 212, 8 + 48)); im.alpha_composite(her, (10 + 322 - 42, 137 - 84)); return im.convert("RGB")
if __name__ == "__main__":
    L = [frame(k) for k in range(len(T))]; big = [f.crop((60, 24, 360, 148)).resize((1200, 496), 0) for f in L]; big[0].save(OUT / "sushi-loops.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
    K = (0, 9, 13, 16, 19, 24, 46, 84, 87, 92); o = Image.new("RGB", (1216, 5 * 270), "white"); d = ImageDraw.Draw(o)
    for i, k in enumerate(K): x, y = i % 2 * 610, i // 2 * 270; d.text((x + 2, y), f"{k / 10:.1f} s", "black", F); o.paste(L[k].crop((80, 48, 280, 132)).resize((600, 252), 0), (x, y + 18))
    o.save(OUT / "sushi-loops.png"); print(len(L), len(M), len(E))
