"""The party's new clips over the real lobby, at the game's places: wedding-clips.png, wedding-clips.gif (70 ms a frame)."""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw, ImageFont
import playtest as pt, walk
S = "window.__ship"; W = f"{S}.world"; F = ImageFont.truetype("arialbd.ttf", 20)
M = json.loads((ROOT / "assets/ship/wedding.json").read_text(encoding="utf8")); SH = Image.open(ROOT / "assets/ship/wedding.png").convert("RGBA")
tray = Image.open(ROOT / "assets/ship/tray-cake.png").convert("RGBA"); cake = Image.open(ROOT / "assets/source/things/wedding-cake.png").convert("RGBA")
hs = json.loads((ROOT / "assets/sprites/her.json").read_text(encoding="utf8")); HER = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA")
def her(n, flip=True): c = hs["cell"]; i = HER.crop((n % hs["cols"] * c, n // hs["cols"] * c, n % hs["cols"] * c + c, n // hs["cols"] * c + c)); return i.transpose(0) if flip else i
def frame(clip, k, flip=False):
    f = M["clips"][clip]["frames"][k]; i = SH.crop((f % 12 * 112, f // 12 * 84, f % 12 * 112 + 112, f // 12 * 84 + 84)); return i.transpose(0) if flip else i
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=champs&did=bb1,bb5,engineer,horn,lady,cake_asked&regions=1,2,3,4,5,6,7,8", start=None); pt.wait(1)
    pl = b.eval(f"{W}.people.byId.npc_planner.x"); gx, bx = b.eval(f"[{W}.people.byId.amb_wed_groom.x, {W}.people.byId.amb_wed_bride.x]")
    b.teleport(pl + 40, 416); pt.wait(0.5)
    b.eval(f"(() => {{ const w = {W}; for (const id of ['npc_planner', 'amb_wed_groom', 'amb_wed_bride']) {{ const p = w.people.byId[id]; p.gone = true; }} w.refresh(); {S}.player.setAlpha(0); {S}.fixAlpha = 1; return 1; }})()")
    pt.wait(0.4); b.eval(f"{S}.player.setAlpha(0); 1"); bg = walk.snap(b).convert("RGBA"); cx, cy = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
finally: b.close()
X = lambda x: round(x - cx); Y = round(416 - cy)
def put(im, pic, x, y): im.alpha_composite(pic, (max(0, x), y)) if x >= 0 else im.alpha_composite(pic.crop((-x, 0, pic.width, pic.height)), (0, y))
def hold(im, x, foot, flip=True): t = tray.transpose(0) if flip else tray; c = cake.transpose(0) if flip else cake; put(im, t, x - 15, foot - 7); put(im, c, x - 11, foot - 5 - 30)
def planner(im, clip, k, x, d, load=True):
    q = M["clips"][clip]; p = frame(clip, k, d < 0); put(im, p, X(x) - (q["mid"] if d > 0 else 112 - q["mid"]), Y - 82); t = (q.get("tray") or [None] * 9)[k]
    if load and t: hold(im, X(x) + d * t[0], Y - t[1], d < 0)
def couple(im, clip, k, x): put(im, frame(clip, k), X(x) - 57, Y - 82)
stand = lambda: hs["frames"]; carry = hs["anims"]["carry-stand"][0]; herx = pl + 37; idle = hs["frames"]["stand"] if isinstance(hs["frames"], dict) and "stand" in hs["frames"] else 0
def scene(T):
    """One clock: 0 she holds it out; 0.15 the planner reaches; 0.55 the tray goes across; 0.8 the couple cheer; 2.0 the planner walks off after them."""
    im = bg.copy(); mid = (gx + bx) / 2 + 0.5; n = len(M["clips"]["cheer"]["frames"]); tc = T - 0.75
    if tc < 0: couple(im, "cheer", 0, mid)
    elif tc < n * 0.075: couple(im, "cheer", min(n - 1, int(tc / 0.075)), mid)
    else: u = tc - n * 0.075; couple(im, "pair", int(u * 15) % 8, mid - u * 85)
    give = min(1, max(0, (T - 0.5) / 0.25)); put(im, her(carry if give < 0.6 else idle), X(herx) - hs["cell"] // 2, Y - hs["cell"] + 1)
    if T < 0.5: planner(im, "take", min(6, int(max(0, T - 0.05) / 0.07)), pl, 1, False); hold(im, X(herx) - 14, Y - 31)
    elif T < 2.2:
        planner(im, "carry", 0, pl, 1, give >= 1)
        if give < 1: e = give * give * (3 - 2 * give); hold(im, round((X(herx) - 14) * (1 - e) + (X(pl) + 17) * e), round((Y - 31) * (1 - e) + (Y - 33) * e))
    else: u = T - 2.2; planner(im, "carry", int(u * 19) % 8, pl - u * 85, -1)
    return im.convert("RGB").crop((20, 60, 340, 210))
G = [scene(i * 0.07).resize((960, 450), 0) for i in range(52)]; G[0].save(HERE / "wedding-clips.gif", save_all=True, append_images=G[1:], duration=70, loop=0)
L = [(0.0, "1  She holds it out"), (0.4, "2  The planner reaches for it"), (0.8, "3  In the planner's hands, hers down"), (1.15, "4  The bride's bouquet goes up"), (1.6, "5  The groom cheers"), (2.0, "6  He turns round, she takes his arm"), (2.6, "7  Off they go, arm in arm"), (3.5, "8  The planner after them")]
o = Image.new("RGB", (2 * 968 - 8, 4 * 486), "white"); d = ImageDraw.Draw(o)
for i, (t, s) in enumerate(L): x, y = i % 2 * 968, i // 2 * 486; d.text((x + 4, y + 6), s, fill="black", font=F); o.paste(scene(t).resize((960, 450), 0), (x, y + 32))
o.save(HERE / "wedding-clips.png"); print(o.size, X(pl), Y)
