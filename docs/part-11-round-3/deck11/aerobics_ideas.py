"""Three ideas for the studio's own obstacle, roughed over the studio as it is with figures the game has (stand-ins, nothing generated): aerobics-ideas.png."""
import json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
H = Path(__file__).resolve().parent; R = H.parents[2]; FL = 140
now = Image.open(H / "aerobics-empty.png").convert("RGB"); F = ImageFont.truetype("arialbd.ttf", 20)
P = json.load(open(R / "assets/sprites/people.json", encoding="utf8")); C, N = P["cell"], P["cols"] * P["rows"]
sheets = [Image.open(R / "assets/sprites" / Path(s).name).convert("RGBA") if isinstance(s, str) else None for s in P["sheets"]] if isinstance(P["sheets"], list) else [Image.open(R / f"assets/sprites/people-{i}.png").convert("RGBA") for i in range(P["sheets"])]
hm = json.load(open(R / "assets/sprites/her.json", encoding="utf8")); her = Image.open(R / "assets/sprites/her.png").convert("RGBA")
def person(who, k=None, i=0):
    p = P["people"][who]; f = p["stand"] if k is None else p["anims"][k][i]; s, f = divmod(f, N); c, r = f % P["cols"], f // P["cols"]; return sheets[s].crop((c * C, r * C, c * C + C, r * C + C))
def her_(clip, i=0):
    a = hm.get("anims", hm); v = a[clip]; f = v["start"] + i if isinstance(v, dict) and "start" in v else v[i] if isinstance(v, list) else v["frames"][i]; n = her.width // 84; return her.crop((f % n * 84, f // n * 84, f % n * 84 + 84, f // n * 84 + 84))
def bare():
    im = now.copy(); clean = now.crop((128, 0, 129, FL))
    for x in range(75, 350): im.paste(clean, (x, 0))
    im.paste(now.crop((82, 95, 120, FL)), (82, 95)); im.paste(now.crop((36, 12, 80, 52)), (36, 12)); return im
def put(im, fig, x, up=0, flip=False):
    fig = ImageOps.mirror(fig) if flip else fig; b = fig.getbbox(); im.paste(fig, (x - fig.width // 2, FL - fig.height - up + (fig.height - b[3])), fig)
def curve(d, a, b, sag, col, w=1):
    pts = [(a[0] + (b[0] - a[0]) * t / 40, a[1] + (b[1] - a[1]) * t / 40 + sag * (1 - (2 * t / 40 - 1) ** 4)) for t in range(41)]; d.line(pts, fill=col, width=w)
def one(im, t): 
    im = im.crop((15, 10, 435, 150)).resize((1260, 420), 0); d = ImageDraw.Draw(im); d.rectangle((0, 0, d.textlength(t, font=F) + 16, 30), fill="white"); d.text((8, 3), t, fill="black", font=F); return im
A = []
im = bare(); d = ImageDraw.Draw(im); put(im, person("stepper_a"), 160); put(im, person("stepper_b"), 318, flip=True); curve(d, (172, 106), (304, 106), -76, (190, 170, 150)); put(im, her_("apex") if "apex" in hm.get("anims", hm) else her_("rise"), 238, 34); curve(d, (172, 106), (304, 106), 32, (200, 60, 70), 2); A.append(one(im, "11EE: a long skipping rope, turned across her way"))
im = bare(); d = ImageDraw.Draw(im); put(im, person("stepper_b"), 318, flip=True); d.rectangle((166, 60, 169, FL - 1), fill=(120, 100, 90)); d.rectangle((163, FL - 4, 172, FL - 1), fill=(90, 76, 80)); d.line((169, 118, 305, 108), fill=(230, 110, 60), width=3); d.line((169, 92, 305, 100), fill=(236, 200, 180)); put(im, her_("run", 2), 226); A.append(one(im, "11EF: a stretched elastic band: run into it and it slings her back"))
im = bare(); d = ImageDraw.Draw(im); put(im, person("stepper_b"), 322, flip=True)
pts = [(150 + x, FL - 4 - (14 * max(0, math.sin((x - 18) / 13)) if 18 < x < 150 else 0) - (max(0, x - 140) * 1.3)) for x in range(0, 164)]; d.line(pts, fill=(60, 50, 60), width=4); d.rectangle((144, FL - 9, 150, FL - 1), fill=(120, 110, 120)); put(im, her_("run", 2), 214, 22); A.append(one(im, "11EG: a heavy training rope on the floor: waves run along it at her"))
o = Image.new("RGB", (1260, 420 * 3 + 12)); [o.paste(i, (0, k * 426)) for k, i in enumerate(A)]; o.save(H / "aerobics-ideas.png")
