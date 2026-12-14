"""The new old lady's pictures stood in the running game at her spot (her layers: the railing before her), one shot each; the game's files unchanged.
    python ck_place.py <out.png> <letter>=<picture path from oldlady2-raw> ..."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ck_walk import *  # noqa: E402,F403
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
RAW = ROOT / "assets/source/people/oldlady2-raw"
F = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 22)
b = begin()
out = []
try:
    w = region8(b)
    at(w, 12, 131.4, "left")
    b.eval(f"""(() => {{ const s = {S}, w = {W}; w.story.oldLady.update = () => {{}}; const L = w.people.byId.npc_oldlady; L.bubble.range = 0; L.sprite.setAlpha(0);
      const it = w.things.find(t => t.id === 'prop_sunbed').items; [0, 4].forEach(i => it[i].setAlpha(0)); it[1].x -= 12;
      const b = s.add.image(6648, 416, 'shipart', 'sunlounger-long-w20').setOrigin(0.5, 1).setDepth(it[0].depth); w.add([b]); }})()""")
    for spec in sys.argv[2:]:
        n, p = spec.split("=")
        b.eval("(window.__previews || []).forEach(i => i.destroy()); window.__previews = []")
        walk.add_picture(b, RAW / p, 12, 128.5, depth="props", key="lady:" + p)
        b.eval(f"window.__previews.forEach(i => i.setX(6648).setDepth({W}.people.byId.npc_oldlady.sprite.depth))")
        b.wait(0.2)
        im = walk.snap(b)
        k = 4
        c = im.crop((101 - 76, 164 - 78, 101 + 154, 164 + 12)).resize((230 * k, 90 * k), 0)
        ImageDraw.Draw(c).text((10, 6), n, font=F, fill=(20, 20, 40))
        out.append(c)
finally:
    b.close()
s = Image.new("RGB", (out[0].width, sum(p.height + 6 for p in out)), (20, 20, 28))
for i, p in enumerate(out):
    s.paste(p, (0, i * (p.height + 6)))
s.save(RAW / "tries" / sys.argv[1])
