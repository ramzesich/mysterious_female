"""The gym ball's gag (deck 11; the user, 2026-12-19: "Make her balance on the ball funnily, then lose her balance and fall on her back, legs up, while the ball is rolling forward from underneath her"): the pictures sent. Her own frames from the
built sheet on green, 128 x 112, the floor's line y 106; the ball a flat magenta disc of its own size (24 px), so that only she is the generator's and where it is can be read: the game draws its own ball there."""
import json
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent; R = H.parents[3]; G, BALL = (0, 200, 60), (255, 0, 255); FLOOR, X, W, HH = 106, 52, 128, 112
def her(name, i=0, sheet="her"):
    m = json.load(open(R / f"assets/sprites/{sheet}.json")); n, c = m["anims"][name][i], m["cell"]; s = Image.open(R / f"assets/sprites/{sheet}.png").convert("RGBA"); k = m.get("cols", s.width // c); return s.crop((n % k * c, n // k * c, n % k * c + c, n // k * c + c))
def on(fig, x=X, up=24, ball=X):
    im = Image.new("RGB", (W, HH), G); d = ImageDraw.Draw(im)
    if ball is not None: d.ellipse((ball - 12, FLOOR - 24, ball + 11, FLOOR - 1), fill=BALL)
    im.paste(fig, (x - fig.width // 2, FLOOR - up - fig.height), fig); return im
if __name__ == "__main__":
    on(her("stand")).save(H / "send-stand.png"); on(her("stand"), x=46, up=0, ball=None).save(H / "send-floor.png")
    o = Image.new("RGB", (W * 8, HH * 4))
    for i, n in enumerate(("stand", "apex", "fall", "rise")): o.paste(on(her(n)).resize((W * 2, HH * 2), 0), (i * W * 2, 0))
    o.paste(on(her("dazed-lie"), up=0, ball=None).resize((W * 2, HH * 2), 0), (0, HH * 2)); o.paste(on(her("slipfall", 7), up=0, ball=None).resize((W * 2, HH * 2), 0), (W * 2, HH * 2)); o.paste(on(her("slipfall", 4), up=0, ball=None).resize((W * 2, HH * 2), 0), (W * 4, HH * 2)); o.paste(on(her("slipback", 4), up=0, ball=None).resize((W * 2, HH * 2), 0), (W * 6, HH * 2)); o.save(H / "tries/look.png")
