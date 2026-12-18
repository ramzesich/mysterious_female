"""The bar with its three alive, over the running game (the fan and the match are the game's): the guests on the goals' clock, the bartender on his own.
bar-clips.gif, bar-strip.png. Run from tools/: python ../docs/part-11-round-3/deck12/bar_clips.py"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).parent; C = R / "assets/source/people/champs_bar-raw/clean"; S = "window.__ship"; Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_fan_12')"; CX = round(pt.exact_x(91.3)); VX, VY = CX - 240, 251
clip = {d.name: [Image.open(f).convert("RGBA") for f in sorted(d.glob("*.png"))] for d in C.iterdir()}
GOAL, ROUND, TOP, UP, TX = 3.65, 6.4357, 378, 10, 4817     # (the counter's top row; he stands UP px higher behind it, his middle at TX)
def wash(im, k=0.2):
    o = Image.blend(im.convert("RGB"), Image.new("RGB", im.size, (0xE9, 0xDF, 0xCC)), k).convert("RGBA"); o.putalpha(im.getchannel("A")); return o
def man(t):
    u = t - GOAL - 0.15
    if 0 <= u < 1.6: return clip["man-cheer"][min(12, int(u * 8.2))]
    v = t - 0.5; return clip["man-eat"][min(16, int(v * 7))] if v >= 0 and t < GOAL else clip["man-eat"][0]
def woman(t):
    u = t - GOAL - 0.3
    if 0 <= u < 1.7:
        n = int(u * 10); return clip["woman-raise"][n if n < 6 else 5 + (n % 2) if n < 11 else min(12, n - 4)]
    v = t - 1.3; return clip["woman-sip"][int(v * 8)] if 0 <= v * 8 < 15 else clip["woman-sip"][0]
RUB, LOOK = 16 / 8, 14 / 7
def tender(t):
    t %= 2 * RUB + LOOK + 0.6
    if t < 2 * RUB: return clip["tender-rub"][int(t * 8) % 16]
    v = t - 2 * RUB; n = int(v * 7); return clip["tender-look"][n if n < 6 else 6 if v < 6 / 7 + 0.6 else min(13, int((v - 0.6) * 7))]
def frame(bg, t, clock):
    o = bg.copy(); m = tender(clock); x, y = TX - VX - 44, 416 - UP - VY - 84; layer = Image.new("RGBA", o.size); w = wash(m); layer.paste(w, (x, y), w); o.alpha_composite(layer.crop((0, 0, 480, TOP - VY)))
    w = wash(woman(t)); o.alpha_composite(w, (4752 - VX - 40, 417 - VY - 84)); w = wash(man(t)).transpose(Image.FLIP_LEFT_RIGHT); o.alpha_composite(w, (4972 - VX - 49, 417 - VY - 84)); return o
if __name__ == "__main__":
    b = pt.Browser(stepped=True); F = []
    try:
        b.open("?reset&play&at=fan12&did=bb1,bb5&regions=1,2,3,4,5,6,7,8", start=None); b.wait(1); b.teleport(pt.exact_x(98), pt.D12); b.wait(1)
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({CX}, 386); ['amb_champs_d', 'amb_champs_c'].forEach(i => s.world.people.byId[i].sprite.setAlpha(0)); {Q}.t = 0.05; }})()"); b.wait(0.05)
        for k in range(145):
            bg = walk.snap(b).convert("RGBA"); F.append(frame(bg, b.eval(f"{Q}.t"), k / 11.1)); b.wait(0.0733)
    finally: b.close()
    g = [f.convert("RGB").crop((90, 45, 480, 190)).resize((1170, 435), 0) for f in F]; g[0].save(HERE / "bar-clips.gif", save_all=True, append_images=g[1:], duration=90, loop=0)
    L = [(4, "watching the match; rubbing the mug"), (17, "he eats a wing"), (26, "she sips"), (45, "a goal"), (49, "the fist, the beer going up"), (57, "still cheering; he checks the mug")]
    o = Image.new("RGB", (2 * 1180, 3 * 475)); d = ImageDraw.Draw(o)
    for i, (k, t) in enumerate(L): o.paste(g[k], (i % 2 * 1180, i // 2 * 475 + 35)); d.text((i % 2 * 1180 + 8, i // 2 * 475 + 2), f"{i + 1}. {t}", fill=(255, 230, 120), font=ImageFont.load_default(26))
    o.save(HERE / "bar-strip.png"); print(len(F))
