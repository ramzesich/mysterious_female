"""The six beats laid on a sheet (ck-rough.png): pasted pictures and arms drawn as plain lines, to show the order and the places only."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).resolve().parent
P, R = H / "cocktail", H.parents[2]
F = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 15)
B = lambda k: Image.open(P / f"rough-base-{k}.png").convert("RGBA")
moj = Image.open(P / "mojito-icon.png").convert("RGBA").resize((7, 11), Image.NEAREST)
import sys; sys.path.insert(0, str(R / "tools"))
import build_popups  # noqa: E402
fruit = Image.fromarray(build_popups.tangerine())
X0, Y0 = 150, 90          # the crop's corner all places below are from
SK, DK = (230, 144, 78, 255), (122, 61, 46, 255)
def put(im, pic, x, foot): im.alpha_composite(pic, (X0 + x - pic.width // 2, Y0 + foot - pic.height))
def arm(im, *pts):
    d = ImageDraw.Draw(im); q = [(X0 + x, Y0 + y) for x, y in pts]
    d.line(q, fill=DK, width=5); d.line(q, fill=SK, width=3)
def wipe(im, box):        # the bed's bare picture put back in a box (the book gone)
    x0, y0, x1, y1 = box; b = (X0 + x0, Y0 + y0, X0 + x1, Y0 + y1)
    im.paste(B("bed").crop(b), b[:2])
def book(open_=False):
    n = Image.new("RGBA", (10, 12), (0, 0, 0, 0)); d = ImageDraw.Draw(n)
    d.rectangle((0, 0, 8, 11), fill=(46, 34, 47, 255)); d.rectangle((1, 1, 7, 10), fill=(92, 120, 170, 255)); d.line((8, 1, 8, 10), fill=(235, 230, 215, 255)); return n
c = []
a = B("offer"); wipe(a, (52, 30, 59, 39)); put(a, moj, 55, 40); c.append(("1. E: she looks up from her book at the mojito", a))
a = B("glare"); wipe(a, (33, 31, 47, 46)); put(a, book().rotate(90, expand=True), 34, 50); arm(a, (24, 41), (33, 43), (41, 36)); put(a, moj, 44, 40); c.append(("2. Book down in her lap, the glass in her hand", a))
a = B("glare"); wipe(a, (33, 31, 47, 46)); put(a, book().rotate(90, expand=True), 34, 50); arm(a, (24, 41), (35, 42), (36, 33)); put(a, moj, 39, 35); c.append(("3. A long sip, another; a sigh, a heart", a))
a = B("glare"); wipe(a, (33, 31, 47, 46)); arm(a, (24, 41), (33, 43), (44, 40)); put(a, book(), 48, 44); put(a, moj, 56, 54); c.append(("4. Glass on the towel; she holds her book out to her", a))
a = B("doze"); wipe(a, (40, 33, 46, 46)); arm(a, (30, 43), (36, 46), (40, 47)); put(a, moj, 56, 54); c.append(("5. Hat down, hands in her lap: she dozes (z, z)", a))
a = B("bed"); put(a, moj, 56, 54); put(a, fruit, 30, 60); put(a, fruit, 40, 60); c.append(("6. After the horn: two tangerines where she sat", a))
w, h, k = 120, 90, 4
s = Image.new("RGB", (2 * (w * k + 6) - 6, 3 * (h * k + 30)), (20, 20, 28)); d = ImageDraw.Draw(s)
for i, (t, im) in enumerate(c):
    x, y = i % 2 * (w * k + 6), i // 2 * (h * k + 30)
    d.text((x + 4, y + 3), t, font=F, fill=(255, 235, 140))
    s.paste(im.convert("RGB").crop((X0 - 15, Y0 - 8, X0 - 15 + w, Y0 - 8 + h)).resize((w * k, h * k), 0), (x, y + 26))
s.save(H / "ck-rough.png")
