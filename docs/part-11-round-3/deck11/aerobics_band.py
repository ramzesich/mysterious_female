"""11EF's rough, the band really across her way: from the wall bars behind her lane to a man a little nearer to us; stand-ins, nothing generated: aerobics-band.png."""
import json
import aerobics_ideas as I
from aerobics_ideas import *
hmj = json.load(open(R / "assets/sprites/her-mishaps.json", encoding="utf8")); hms = Image.open(R / "assets/sprites/her-mishaps.png").convert("RGBA")
def gag(k, i): f = hmj["anims"][k][i]; c = hmj["cell"]; n = hmj["cols"]; return hms.crop((f % n * c, f // n * c, f % n * c + c, f // n * c + c))
BAND = (232, 104, 48); BX, MX = 208, 262
def scene(h, pull=None):
    im = bare(); d = ImageDraw.Draw(im)
    for x in (BX - 12, BX + 11): d.rectangle((x, 50, x + 2, FL - 1), fill=(150, 110, 74))
    for y in range(54, FL - 6, 9): d.line((BX - 10, y, BX + 11, y), fill=(178, 134, 92), width=2)
    man = person("stepper_b"); return im, d, man
def strip(im, pts, w=2): ImageDraw.Draw(im).line(pts, fill=BAND, width=w, joint="curve")
A = []
def add(im, t): A.append(I.one(im, t))
im, d, man = scene(0); put(im, man, MX, flip=True); put(im, her_("apex"), 232, 34); strip(im, [(BX, FL - 22), (MX - 8, FL - 19)]); add(im, "band low: hop it")
im, d, man = scene(0); put(im, man, MX, flip=True); put(im, her_("crawl", 2), 232); strip(im, [(BX, FL - 44), (MX - 9, FL - 42)]); add(im, "band high: crawl under it")
im, d, man = scene(0); put(im, her_("run", 2), 318); put(im, man, MX, flip=True); w = (326, FL - 30); strip(im, [(BX, FL - 24), w]); strip(im, [(MX - 8, FL - 28), w]); add(im, "run into it: it stretches with her ...")
im, d, man = scene(0); g = gag("cart-bounce", 3); put(im, man, MX, flip=True); put(im, g, 152); strip(im, [(BX, FL - 26), (BX + 14, FL - 12), (BX + 34, FL - 14), (MX - 8, FL - 28)]); add(im, "... and slings her back")
w, h = A[0].size; o = Image.new("RGB", (w, h * 4 + 18)); [o.paste(i, (0, k * (h + 6))) for k, i in enumerate(A)]; o.save(H / "aerobics-band.png")
