"""The Sushi Bar's wash: what the game draws now (printed), and four strengths in place: sushi-wash.png (now; 12BL all 12%; 12BM all 20%; 12BN the room 8%, its people 20%)."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "tools"), str(R / "docs/part-11-round-3/deck12")]
import numpy as np
import playtest as pt
from playtest import exact_x, wait
import sushi_loops as L, build_sushi as bs, sushi_preview as sp, sushi_rough as sr
from build_atrium import washed
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; F = ImageFont.truetype("arialbd.ttf", 22); b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=sushi&tangerines=infinite", start=None); b.teleport(exact_x(181.2), pt.D12); wait(1.5)
    q = lambda: b.eval(f"""['amb_sushi_chef','amb_sushi_a','amb_sushi_b','amb_cagneys_her'].map(n => {{ const p = {S}.world.people.byId[n]; return [n, p.washed ? +p.washK.toFixed(3) : 0]; }})""")
    print("far from him", q()); b.teleport(exact_x(177), pt.D12); wait(1.5); print("by him", q()); b.eval(f"{S}.save.flags.push('sushi'); {S}.world.refresh()"); wait(1.5); print("after the trade", q())
finally: b.close()
def scene(room_k, people_k, chef_k):
    k = lambda q, v: washed(q, v) if v else q; a = bs.room(); g = bs.glass(a); r = np.array(k(Image.fromarray(a).convert("RGBA"), room_k)); r[g] = 0; im = sr.now.copy(); ed = im.copy(); bg = Image.new("RGBA", (384, 128)); bg.paste(sp.SEA, (0, 0)); bg.alpha_composite(Image.fromarray(r)); im.paste(bg, (10, 8))
    ImageDraw.Draw(im).rectangle((10, 136, 393, 139), fill=(44, 34, 40)); im.paste(sr.PIC, (288, 54))
    for p, c in ((0, 17), (387, 404)): im.paste(ed.crop((p, 0, c, 148)), (p, 0))
    fr = im.copy(); im.alpha_composite(k(L.M[0].transpose(Image.FLIP_LEFT_RIGHT), chef_k), (162, 46))
    for x, y, ww, h in ((159, 88, 67, 10), (128, 98, 128, 30)): im.paste(fr.crop((10 + x, 8 + y, 10 + x + ww, 8 + y + h)), (10 + x, 8 + y))
    im.alpha_composite(k(L.T[0], people_k), (102, 56)); im.alpha_composite(k(L.E[0], people_k), (222, 56)); im.alpha_composite(L.her, (10 + 322 - 42, 53)); return im.convert("RGB")
V = (("now:   room 8%, diners 8%, the chef in full colour", (.08, .08, 0)), ("12BL   everything 12%, the chef too", (.12, .12, .12)), ("12BM   everything 20%, the chef too", (.2, .2, .2)), ("12BN   the room 8%, its three people 20%", (.08, .2, .2)))
o = Image.new("RGB", (1212, 4 * 424), "white"); d = ImageDraw.Draw(o)
for i, (t, v) in enumerate(V): d.text((6, i * 424 + 2), t, "black", F); o.paste(scene(*v).crop((0, 8, 404, 140)).resize((1212, 396), 0), (0, i * 424 + 26))
o.save(Path(__file__).with_name("sushi-wash.png"))
