"""The pictures of plan-the-rest 7f, "Deck 6 forward of the trunk" (the Design session, 2026-12-02; approved, nothing
built): each thing of the plan as a numbered flat shape at its place and size on the game's own strip of the stretch.

The strips first (the game as it is, her elsewhere), then this, from the repo:

    python tools/walk.py strip 6 18 128 --query "?reset&play&did=bb1,lunch" --name d6fwd-1202
    python tools/walk.py strip 7 68 124 --query "?reset&play&did=bb1,lunch,bb2,bb3" --name d7mid-1202
    python tools/walk.py strip 7 182 254 --query "?reset&play&did=bb1,lunch,bb2,bb3" --name d7aft-1202
    python tools/walk.py strip 9 22 76 --query "?reset&play&did=bb1,lunch,bb2,bb3" --name d9fwd-1202
    python docs/part-11-round-3/deck6-forward/mark_strips.py

Reads %TEMP%/bumbusik-playtest/walk/<name>-strip.png and two pictures of the repo; writes proposal-*.png beside this
file."""
import pathlib
import tempfile

from PIL import Image, ImageDraw, ImageFont

WALK = pathlib.Path(tempfile.gettempdir()) / "bumbusik-playtest" / "walk"
OUT = pathlib.Path(__file__).resolve().parent
REPO = pathlib.Path(__file__).resolve().parents[3]
Z = 2                   # the strip enlarged twice
FLOOR = 150             # the floor line's row in a strip (tools/walk.py: TOP)
HIT, WAY, LAMP, OLD = (255, 96, 56), (255, 214, 64), (96, 232, 128), (96, 208, 255)


def font(size, bold=True):
    for name in ("segoeuib.ttf" if bold else "segoeui.ttf", "arialbd.ttf"):
        try:
            return ImageFont.truetype("C:/Windows/Fonts/" + name, size)
        except OSError:
            pass
    return ImageFont.load_default()


F_N, F_T, F_S = font(22), font(17), font(15, False)


class Sheet:
    def __init__(self, strip, m0, rows, title):
        self.im = Image.open(WALK / strip).convert("RGB")
        self.m0, self.rows, self.title = m0, rows, title
        self.marks = []

    def x(self, m):
        return (m - self.m0) * 48

    def add(self, kind, a, b, label, col, h=60, text="", pic=None):
        self.marks.append((kind, a, b, label, col, h, text, pic))

    def render(self, name):
        big = self.im.resize((self.im.width * Z, self.im.height * Z), Image.NEAREST).convert("RGBA")
        over = Image.new("RGBA", big.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(over)
        fy = FLOOR * Z
        for kind, a, b, label, col, h, text, pic in self.marks:
            xa, xb = round(self.x(a) * Z), round(self.x(b) * Z)
            mid = (xa + xb) // 2
            top = fy - h * Z
            if kind == "lane":          # a mover's lane on the floor, its figure as a box in the middle
                d.rectangle([xa, fy - 6, xb, fy + 4], fill=col + (150,))
                w = 22 * Z
                d.rectangle([mid - w // 2, top, mid + w // 2, fy], outline=col + (255,), width=3, fill=col + (60,))
                for xe, s in ((xa, 1), (xb, -1)):
                    d.polygon([(xe, fy - 14), (xe, fy + 12), (xe - s * 12, fy - 1)], fill=col + (255,))
            elif kind == "zone":        # a floor it reaches on a pulse
                d.rectangle([xa, top, xb, fy], fill=col + (70,), outline=col + (255,), width=2)
                for k in range(xa - (fy - top), xb, 14):
                    p0, p1 = max(k, xa), min(k + (fy - top), xb)
                    if p1 > p0:
                        d.line([p0, fy - (p0 - k), p1, fy - (p1 - k)], fill=col + (200,), width=1)
            elif kind == "box":         # a thing standing there
                d.rectangle([xa, top, xb, fy], outline=col + (255,), width=3, fill=col + (70,))
            elif kind == "door":        # a door there (72 px tall)
                d.rectangle([xa, top, xb, fy], outline=col + (255,), width=3)
            elif kind == "pic":
                p = Image.open(pic).convert("RGBA")
                p = p.crop(p.getbbox())
                p = p.resize((p.width * Z, p.height * Z), Image.NEAREST)
                over.alpha_composite(p, (mid - p.width // 2, fy - p.height + Z))
                top = fy - p.height
                d.rectangle([mid - p.width // 2 - 3, top - 3, mid + p.width // 2 + 3, fy + 2], outline=col + (255,), width=2)
            # the number in a pill over it, a word beside
            tw = d.textlength(label, font=F_N)
            py = max(4, top - 34)
            d.rounded_rectangle([mid - tw / 2 - 8, py, mid + tw / 2 + 8, py + 28], radius=8, fill=(20, 22, 30, 235), outline=col + (255,), width=2)
            d.text((mid, py + 14), label, font=F_N, fill=(255, 255, 255, 255), anchor="mm")
            if text:
                tx = d.textlength(text, font=F_S)
                d.rectangle([mid - tx / 2 - 4, py - 22, mid + tx / 2 + 4, py - 2], fill=(20, 22, 30, 215))
                d.text((mid, py - 12), text, font=F_S, fill=(255, 255, 255, 255), anchor="mm")
        big = Image.alpha_composite(big, over).convert("RGB")
        # rows with a metre scale
        rh, pad, head = big.height, 26, 40
        widths = [round((b - a) * 48 * Z) for a, b in self.rows]
        sheet = Image.new("RGB", (max(widths), head + len(self.rows) * (rh + pad)), (16, 17, 24))
        ds = ImageDraw.Draw(sheet)
        ds.text((8, 8), self.title, font=F_T, fill=(255, 255, 255))
        for i, (a, b) in enumerate(self.rows):
            x0 = round(self.x(a) * Z)
            row = big.crop((x0, 0, min(x0 + widths[i], big.width), rh))
            y = head + i * (rh + pad) + pad
            sheet.paste(row, (0, y))
            for mm in range(int(a), int(b) + 1):
                px = round((mm - a) * 48 * Z)
                ds.line([px, y - (10 if mm % 5 == 0 else 5), px, y], fill=(255, 230, 0))
                if mm % 5 == 0:
                    ds.text((px + 3, y - 24), f"{mm} m", font=F_S, fill=(255, 230, 0))
        sheet.save(OUT / name)
        print(OUT / name, sheet.size)


CASE = REPO / "assets/source/things/tries/deck6/case.png"
PILLOW = REPO / "assets/source/things/pillow-pair.png"

# --- Deck 6 forward, 18 to 128 m ------------------------------------------------------------------------------------
s = Sheet("d6fwd-1202-strip.png", 18, [(105, 128), (82, 105), (58, 82), (38, 58), (18, 38)],
          "Deck 6 forward of the trunk, in the order she walks it from the trunk (125 m) to the bow end. Red = can hit her, "
          "yellow = to hop, green = checkpoint, blue = built, changed.")
s.add("pic", 115.35, 115.95, "80", WAY, text="the DJ's flight case", pic=CASE)
s.add("lane", 97.2, 101.2, "81", HIT, 62, "the Viking: walks, poses")
s.add("box", 84.05, 85.45, "82", HIT, 66, "the couple, 24 px apart: one hop")
s.add("zone", 88.2, 96.2, "kept clear", OLD, 12, "the glass lift's glimpse of Bumbot")
s.add("door", 72.9, 73.6, "L10", LAMP, 72, "a checkpoint")
s.add("lane", 65.6, 70.9, "83", HIT, 46, "on his rolling chair")
s.add("zone", 70.6, 72.6, "84", HIT, 44, "toner")
s.add("pic", 59.4, 60.0, "85", WAY, text="his pillow; his door ajar", pic=PILLOW)
s.add("lane", 51.5, 58.0, "86", HIT, 62, "the sleepwalker")
s.add("zone", 40.9, 42.9, "87", HIT, 34, "water pistol")
s.add("lane", 24.6, 46.0, "robot", OLD, 52, "its lane to 46 m (from 60); it bounces her")
s.render("proposal-deck6-forward.png")

# --- Deck 7, 68 to 124 m ----------------------------------------------------------------------------------------------
s = Sheet("d7mid-1202-strip.png", 68, [(96, 124), (68, 96)],
          "Deck 7, its atrium, lobbies and Magnum's (68 to 124 m). Red = can hit her, green = something to read.")
s.add("zone", 110.9, 112.4, "88", HIT, 40, "the champagne cork lands")
s.add("lane", 97.0, 100.5, "89", HIT, 62, "at the plaques")
s.add("lane", 83.0, 86.5, "89", HIT, 62, "at the plaques")
s.add("door", 85.55, 86.35, "90", LAMP, 110, "one plaque she reads close (words: the user's)")
s.render("proposal-deck7-atrium.png")

# --- Deck 7, 182 to 254 m ----------------------------------------------------------------------------------------------
s = Sheet("d7aft-1202-strip.png", 182, [(182, 206), (206, 230), (230, 254)],
          "Deck 7, the Arcade and the Stardust balcony (182 to 254 m). Red = can hit her; blue = built.")
s.add("lane", 208.5, 216.5, "91", HIT, 62, "the ice-cream seller")
s.add("zone", 219.3, 219.9, "92", HIT, 8, "a dropped scoop")
s.add("zone", 223.1, 226.4, "lamp", OLD, 74, "built: swings after near-catch 3")
s.add("box", 228.05, 228.55, "93", HIT, 62, "the lighting man")
s.add("box", 241.95, 242.5, "pad", OLD, 30, "built: her massage pad")
s.add("box", 243.2, 243.7, "look", OLD, 62, "built: the look-out")
s.render("proposal-deck7-balcony.png")

# --- Deck 9, 22 to 76 m -------------------------------------------------------------------------------------------------
s = Sheet("d9fwd-1202-strip.png", 22, [(22, 50), (50, 76)],
          "Deck 9, the officers' corridor (22 to 76 m). Yellow = a placeholder, the user's to fill at the bow's step; blue = built.")
s.add("lane", 30.5, 50.0, "robot", OLD, 52, "built; it bounces her now")
s.add("zone", 30.5, 54.0, "placeholder", WAY, 10, "one thing here, the user's to say")
s.add("lane", 54.0, 70.0, "officer", OLD, 62, "planned: his round (the six checks)")
s.render("proposal-deck9-officers.png")
