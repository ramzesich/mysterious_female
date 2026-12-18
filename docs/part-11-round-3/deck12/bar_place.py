"""The bar's two guests at full size, stools in profile, on their spots in the game's own picture: before and now. bar-place.png
Run from tools/: python ../docs/part-11-round-3/deck12/bar_place.py"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).parent; B = R / "assets/source/people/champs_bar-raw"; S = "window.__ship"; CX = round(pt.exact_x(91.3)); VX, VY = CX - 240, 251
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=fan12&did=bb1,bb5&regions=1,2,3,4,5,6,7,8", start=None); b.wait(1); b.teleport(pt.exact_x(91.3), pt.D12); b.wait(1.2); b.hold("left", 0.05); b.wait(1)
    b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({CX}, 386); }})()"); b.wait(0.1); now = walk.snap(b).convert("RGBA")
    at = walk.js(b, f"['amb_champs_d', 'amb_champs_c'].map(i => {{ const p = {S}.world.people.byId[i].sprite; return [p.x, p.y]; }})"); print(at, walk.js(b, f"(() => {{ const v = {S}.cameras.main.worldView; return [v.x, v.y]; }})()"))
    b.eval(f"['amb_champs_d', 'amb_champs_c'].forEach(i => {S}.world.people.byId[i].sprite.setAlpha(0)); 1"); b.wait(0.3); bare = walk.snap(b).convert("RGBA")
finally: b.close()
bare.save(HERE / "bar-bg.png")
def wash(im, k=0.2):
    o = Image.blend(im.convert("RGB"), Image.new("RGB", im.size, (0xE9, 0xDF, 0xCC)), k).convert("RGBA"); o.putalpha(im.getchannel("A")); return o
def put(dx=(0, 0), line=418):
    o = bare.copy()
    for n, flip, pole, (x, _), d in (("woman", False, 40, at[0], dx[0]), ("man", True, 39, at[1], dx[1])):
        m = Image.open(B / f"{n}.png").convert("RGBA"); m = m.transpose(Image.FLIP_LEFT_RIGHT) if flip else m; c = 88 - pole if flip else pole
        o.alpha_composite(wash(m), (round(x) - VX - c + d, line - VY - 84))
    return o
if __name__ == "__main__":
    f = ImageFont.load_default(26); o = Image.new("RGB", (1440, 2 * 470)); d = ImageDraw.Draw(o)
    for i, (t, im) in enumerate((("now in the game", now), ("new, stools in profile", put()))):
        o.paste(im.convert("RGB").crop((0, 45, 480, 190)).resize((1440, 435), 0), (0, i * 470 + 35)); d.text((8, i * 470 + 2), t, fill=(255, 230, 120), font=f)
    o.save(HERE / "bar-place.png")
