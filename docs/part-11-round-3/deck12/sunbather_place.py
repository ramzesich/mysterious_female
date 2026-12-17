"""The new sunbather (12Z) in the running game at his new place, beside the old one at his: before the horn (the officer beside him) and after.
Run from tools/: python ../docs/part-11-round-3/deck12/sunbather_place.py"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, floor_y
from PIL import Image, ImageDraw, ImageFont
PIC, AT, RIVAL = R / "assets/source/things/tries/sunbather-12/12Z.png", 136.15, 133.95     # (the rival from 134.75: the user, "Move the rival to the left as well")
font = ImageFont.load_default(26)
shots = []
b = pt.Browser(stepped=True)
try:
    for state, did in (("before the horn", "bb1,bb5,engineer"), ("after the horn", "bb1,bb5,engineer,horn,lady")):
        b.open(f"?reset&play&at=shuffle12&did={did}&regions=1,2,3,4,5,6,7,8", start=None); b.wait(1)
        b.teleport(exact_x(138.4), floor_y(12)); b.wait(2.5)
        b.eval("window.__ship.cameras.main.stopFollow()"); b.eval(f"window.__ship.cameras.main.centerOn({exact_x(134.4)}, {floor_y(12)-65})"); b.wait(0.3)
        if not shots: shots.append(("now", walk.snap(b)))
        n = walk.js(b, "(() => { const t = window.__ship.world.things.find(q => q.id === 'amb_sun_12a'); const l = t.items ?? [t.sprite ?? t.img]; l.forEach(i => i.setVisible(false)); return [l.length, l[0].depth, window.__ship.DEPTH.props, window.__ship.DEPTH.decor]; })()")
        print(n)
        walk.add_picture(b, PIC, 12, AT, -2, str(n[1])); b.wait(0.1)
        print(b.eval(f"(() => {{ const p = window.__ship.world.story.who('riv_sundeck'); if (!p) return 'no rival'; p.x = {exact_x(RIVAL)}; window.__ship.world.people.place(p); return [p.x, p.sprite.x, p.sprite.visible]; }})()")); b.wait(0.1)
        b.eval("window.__ship.world.things.find(q => q.id === 'amb_sun_12a').items?.forEach(i => i.setVisible(false))")
        shots.append((f"12Z, {state}", walk.snap(b)))
finally:
    b.close()
o = Image.new("RGB", (1440, 3 * 400)); d = ImageDraw.Draw(o)
for i, (t, s) in enumerate(shots):
    o.paste(s.crop((0, 95, 480, 225)).resize((1440, 390), Image.NEAREST), (0, i * 400)); d.text((12, i * 400 + 8), t, fill=(200, 0, 0), font=font)
o.save(Path(__file__).with_name("sunbather-place.png"))
