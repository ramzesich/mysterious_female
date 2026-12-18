"""The Sushi Bar redrawn (12BE), in place over the game's view with its people and the live sea: sushi-preview.png (12BG its own colours, 12BH washed 8%, 12BI washed 12%)."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "tools"), str(R / "assets/source/sushi")]
import numpy as np
import playtest as pt, walk
from playtest import exact_x, wait
import build_sushi as bs, sushi_rough as sr
from build_atrium import washed
from PIL import Image, ImageDraw, ImageFont
OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 22); S = "window.__ship"
def sea():
    """What the window shows there: the game's own window view, its mask opened over the whole room for the shot."""
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=sushi&did=bb1,bb5&regions=1,2,3,4,5,6,7,8&cards=all", start=None); b.teleport(exact_x(178), pt.D12); wait(0.8)
        b.eval(f"(() => {{ const s = {S}; s.windowView.mask.fillRect({round(exact_x(174))}, {pt.D12 - 128}, 384, 128); const v = s.windowView; (v.view ?? v.container ?? v.layer)?.setDepth(9999); return 1; }})()"); wait(0.1)
        im = walk.snap(b).convert("RGBA"); v = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]"); x, y = round(exact_x(174) - v[0]), round(pt.D12 - 128 - v[1]); return im.crop((x, y, x + 104, y + 128))
    finally: b.close()
SEA = sea()
def scene(wash):
    w = (lambda q: washed(q, wash)) if wash else (lambda q: q); a = bs.room(); g = bs.glass(a); r = np.array(w(Image.fromarray(a).convert("RGBA"))); r[g] = 0
    room = Image.new("RGBA", (384, 128)); room.paste(SEA, (0, 0)); room.alpha_composite(Image.fromarray(r)); im = sr.now.copy(); ed = im.copy(); im.paste(room, (10, 8)); d = ImageDraw.Draw(im)
    d.rectangle((10, 136, 393, 139), fill=(44, 34, 40)); d.rectangle((10, 136, 393, 136), fill=(58, 46, 52))
    for x in range(10, 394, 16):
        for dx, dy, c in ((2, 2, (160, 84, 52)), (3, 1, (160, 84, 52)), (4, 1, (128, 66, 46)), (9, 2, (128, 66, 46)), (10, 1, (160, 84, 52)), (13, 3, (128, 66, 46))):
            if x + dx < 394: im.putpixel((x + dx, 136 + dy), c + (255,))
    fr = im.copy(); sr.stand(im, w(sr.person("sushi_chef", -1)), 192)
    for x, y, ww, h in ((159, 88, 67, 10), (128, 98, 128, 30)): im.paste(fr.crop((10 + x, 8 + y, 10 + x + ww, 8 + y + h)), (10 + x, 8 + y))
    sr.stand(im, w(sr.person("sushi_teal")), 121); sr.stand(im, w(sr.person("sushi_green", -1)), 265); im.paste(sr.PIC, (300 - 12, 136 - 66 - 16))
    for p, q in ((0, 17), (387, 404)): im.paste(ed.crop((p, 0, q, 148)), (p, 0))
    im.alpha_composite(Image.open(R / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84)), (10 + 324 - 42, 137 - 84)); return im
if __name__ == "__main__":
    L = (("12BG   its own colours", scene(0)), ("12BH   washed 8%, as Cagney's next door", scene(0.08)), ("12BI   washed 12%", scene(0.12))); s = Image.new("RGB", (1212, 3 * 474), "white"); d = ImageDraw.Draw(s)
    for i, (t, im) in enumerate(L): d.text((6, i * 474 + 2), t, "black", F); s.paste(im.convert("RGB").resize((1212, 444), 0), (0, i * 474 + 28))
    s.save(OUT / "sushi-preview.png")
