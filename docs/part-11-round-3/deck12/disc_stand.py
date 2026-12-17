"""She stands in the disc's way: facing it, and her back to it."""
import sys, os
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
import playtest as pt, walk
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; H = f"{S}.world.story.shuffle"; F = ImageFont.truetype("arialbd.ttf", 20); b = pt.Browser(stepped=True); rows = []
try:
    for flip, cake in (("true", 0), ("false", 0), ("true", 1)):
        b.open("?play&at=shuffle12&did=bb1,bb5,engineer,horn,lady&regions=1,2,3,4,5,6,7,8", start=None); pt.wait(.5); mid = b.eval(f"({H}.sides[0].rest+{H}.sides[1].rest)/2"); pt.wait_js(b, f"{H}.turn === 0 && {H}.t > 1000 && {H}.t < 1100", 9); b.teleport(mid, pt.D12)
        if cake: b.eval(f"{S}.world.carryBox.take('cake'); 1")
        b.eval(f"{S}.player.setFlipX({flip}); 1"); pt.wait_js(b, f"Math.abs({H}.x - {S}.player.x) < 34", 4); fr = []
        for k in range(5): fr.append(walk.snap(b).convert("RGB")); pt.wait(.2)
        rows.append((("Facing it", "Her back to it")[flip == "false"] + (", with the cake" if cake else ""), fr)); print(b.eval(f"{S}.lastMishap?.id"), b.eval(f"{S}.world.carry?.kind ?? null"), b.errors[:2])
finally: b.close()
o = Image.new("RGB", (5 * 324, 3 * 246), "white"); d = ImageDraw.Draw(o)
for r, (t, fr) in enumerate(rows):
    d.text((4, r * 246), t, fill="black", font=F)
    for k, im in enumerate(fr): o.paste(im.crop((160, 78, 320, 188)).resize((320, 220), 0), (k * 324, r * 246 + 24))
o.save(HERE / "disc-stand.png")
