"""The casino's two tables and their chairs made again (deck 7; the user, 2026-12-19: "The tables and the chairs are implemented poorly. Let's do everything properly"): flat drawings, strict side view, at their real
sizes next to her (59 px), on green, 128 x 96, the floor's line row 88: what is sent to be painted. Writes send-roulette.png, send-blackjack.png. Chairs: the seat's top 26 px up, its middle the column given."""
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent; G = (0, 200, 60)
WOOD, LIT, SHADE, LINE = "#b5763f", "#d79a5a", "#80492a", "#3a2030"
BRASS, BRASS_D, FELT, FELT_L, RED, RED_L, RED_D, CREAM = "#e8b64c", "#a9752c", "#1f7a50", "#34a36e", "#b3263a", "#d94a55", "#7c1a2c", "#f3ead6"
F = 88
def chair(d, x, back):
    """A high casino chair side-on: the padded seat, its low back on the `back` side (-1 left), a brass column, a foot bar, a flat base."""
    d.rectangle([x - 8, F - 26, x + 8, F - 21], fill=RED, outline=LINE); d.line([x - 7, F - 26, x + 7, F - 26], fill=RED_L); d.line([x - 7, F - 22, x + 7, F - 22], fill=RED_D)
    a, b = sorted((x + back * 7, x + back * 10)); d.rectangle([a, F - 42, b, F - 22], fill=RED, outline=LINE); d.line([b if back < 0 else a, F - 41, b if back < 0 else a, F - 27], fill=RED_L)
    d.rectangle([x - 7, F - 20, x + 7, F - 19], fill=BRASS_D, outline=LINE)
    d.rectangle([x - 2, F - 18, x + 1, F - 3], fill=BRASS, outline=LINE); d.rectangle([x - 6, F - 10, x + 5, F - 9], fill=BRASS, outline=LINE)
    d.rectangle([x - 8, F - 3, x + 7, F - 1], fill=BRASS_D, outline=LINE)
def chips(d, x, top, cols):
    for i, c in enumerate(cols): d.rectangle([x, top - 2 * i - 1, x + 5, top - 2 * i], fill=c); d.point([(x + 1, top - 2 * i - 1), (x + 4, top - 2 * i - 1)], fill=CREAM)
def leg(d, x):
    d.rectangle([x - 3, F - 17, x + 3, F - 15], fill=LIT, outline=LINE); d.rectangle([x - 2, F - 14, x + 2, F - 5], fill=WOOD, outline=LINE); d.line([x - 1, F - 13, x - 1, F - 6], fill=LIT)
    d.rectangle([x - 4, F - 4, x + 4, F - 1], fill=BRASS, outline=LINE)
def body(d, x0, x1):
    """The apron with its panels, the padded rail over it, the felt's edge."""
    d.rectangle([x0 + 2, F - 28, x1 - 2, F - 17], fill=WOOD, outline=LINE); d.line([x0 + 3, F - 18, x1 - 3, F - 18], fill=BRASS)
    n = max(3, round((x1 - x0) / 17)); w = (x1 - x0 - 8) / n
    for i in range(n): a = round(x0 + 4 + i * w); d.rectangle([a + 1, F - 26, a + round(w) - 2, F - 20], fill=LIT, outline=SHADE)
    d.rectangle([x0, F - 32, x1, F - 28], fill=RED, outline=LINE); d.line([x0 + 1, F - 31, x1 - 1, F - 31], fill=RED_L)
def roulette():
    im = Image.new("RGB", (128, 96), G); d = ImageDraw.Draw(im); x0, x1 = 24, 108; chair(d, 19, -1); chair(d, 113, 1)
    for x in (33, 99): leg(d, x)
    body(d, x0, x1); d.line([x0 + 3, F - 33, x1 - 3, F - 33], fill=FELT_L)
    # the wheel, edge on: its wooden bowl, its brass rim, the pockets just over it, the turret with its four arms
    d.polygon([(30, 50), (54, 50), (52, 54), (32, 54)], fill=WOOD, outline=LINE); d.line([31, 51, 53, 51], fill=LIT); d.line([30, 50, 54, 50], fill=BRASS)
    for i, x in enumerate(range(34, 51, 2)): d.line([x, 49, x + 1, 49], fill=(RED, "#1b1a22")[i % 2])
    d.rectangle([41, 44, 43, 49], fill=BRASS, outline=BRASS_D); d.line([38, 46, 46, 46], fill=BRASS); d.point([(42, 43)], fill=CREAM)
    chips(d, 70, 54, [RED, CREAM, RED, RED]); chips(d, 77, 54, ["#3f5fc0", "#3f5fc0", CREAM]); chips(d, 84, 54, ["#2b2a35", "#2b2a35", "#2b2a35", BRASS, BRASS])
    d.rectangle([94, 49, 103, 54], fill="#2b2a35", outline=LINE); d.line([96, 49, 101, 49], fill=CREAM)          # the chip rack
    return im
def blackjack():
    im = Image.new("RGB", (128, 96), G); d = ImageDraw.Draw(im); x0, x1 = 33, 95; chair(d, 28, -1); chair(d, 100, 1)
    d.rectangle([54, F - 17, 74, F - 5], fill=WOOD, outline=LINE); d.rectangle([57, F - 15, 71, F - 7], fill=LIT, outline=SHADE); d.rectangle([48, F - 4, 80, F - 1], fill=BRASS, outline=LINE)
    body(d, x0, x1); d.line([x0 + 3, F - 33, x1 - 3, F - 33], fill=FELT_L)
    d.rectangle([40, 48, 48, 54], fill="#2b2a35", outline=LINE); d.line([41, 50, 47, 50], fill=CREAM)            # the card shoe
    chips(d, 76, 54, [RED, CREAM, "#35a06b"]); chips(d, 83, 54, ["#2b2a35", CREAM])
    return im
if __name__ == "__main__":
    for n, f in (("roulette", roulette), ("blackjack", blackjack)): f().save(H / f"send-{n}.png")
