"""The steward on his rounds: his clips cut out of their PixMiniMax frames (2026-12-11), as the breakfast stewardess's push
was (`../roomservice-push-start/strip.py`). Each clip was made with the game's own thing in its start picture (his cart for
`push`, the towel stack for `carry`), and the game draws its own: the generator's copy is taken out of every frame. Each frame
goes to a 96 px canvas with his middle on its middle (it stood at 36 in the start pictures), into `../steward_rounds/`;
the first frame (the start, the same as the last) left out, so each loop is 1 to 8.

- `push` (`push-start/pmm-1`, PixMiniMax a7d87384-974e-4c4a-ba3a-146a35514995 from `push-start/edit-1.png`, an edit of his
  stand beside the cart, `start-raw.png`): his hands on the handle's top at the same px in every frame; the cart goes
  wherever a pixel is nearer the cart's colours than his and is not skin. The game's cart: its middle `HANDLE` px ahead
  of his (29.5: its left edge 13 px ahead of his middle), its bottom row on his floor.
- `carry` (`carry-start/pmm-1`, PixMiniMax cc35b539-d66f-4731-8e50-abc54e3b67b7 from `carry-start/edit-2.png`): the stack
  found in each frame by its own picture (`STACK_AT`, its top left in the start canvas), and every px under its outline,
  grown by one, that is nearer the stack's colours than his, taken out; the game draws the stack there, over him.
- `walk`: his character's skeleton-v3 `walking-8-frames` (`char/walk/`), as it is.
"""
import colorsys
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "built")      # (copied into ../steward_rounds/ once approved)
MID = 36            # his middle in the start pictures
SHIFT = 48 - MID

load = lambda p: Image.open(os.path.join(HERE, p)).convert("RGBA")
cols = lambda im: {c[1][:3] for c in im.getcolors(65536) if c[1][3] > 128}
d2 = lambda a, b: sum((x - y) ** 2 for x, y in zip(a, b))
his = cols(load("tries/steward-a/east.png"))
for i in range(8):
    his |= cols(load(f"char/walk/{i}.png"))


def skin(c):
    h, s, v = colorsys.rgb_to_hsv(*[x / 255 for x in c[:3]])
    return h < 0.1 and s > 0.3 and v > 0.35


def specks(im, least=12):
    px, seen = im.load(), set()
    for y0 in range(im.height):
        for x0 in range(im.width):
            if px[x0, y0][3] == 0 or (x0, y0) in seen:
                continue
            part, todo = [], [(x0, y0)]
            seen.add((x0, y0))
            while todo:
                x, y = todo.pop()
                part.append((x, y))
                for a in (x - 1, x, x + 1):
                    for b in (y - 1, y, y + 1):
                        if 0 <= a < im.width and 0 <= b < im.height and (a, b) not in seen and px[a, b][3]:
                            seen.add((a, b))
                            todo.append((a, b))
            if len(part) < least:
                for q in part:
                    px[q] = (0, 0, 0, 0)


def placed(im):
    out = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
    out.alpha_composite(im.crop((0, 0, 96 - SHIFT, 96)), (SHIFT, 0))
    return out


def push():
    cart = cols(load("cart.png"))
    os.makedirs(os.path.join(OUT, "push"), exist_ok=True)
    for i in range(1, 9):
        im = load(f"push-start/pmm-1/{i}.png")
        px = im.load()
        for y in range(40, 96):
            for x in range(44, 96):
                c = px[x, y]
                # (Past the front of his hands, x 52, nothing of his: all of it the cart's.)
                if c[3] and (x > 52 or not skin(c) and min(d2(c[:3], t) for t in cart) <= min(d2(c[:3], h) for h in his)):
                    px[x, y] = (0, 0, 0, 0)
        specks(im)
        placed(im).save(os.path.join(OUT, "push", f"{i - 1}.png"))


STACK_AT = []


def find_stack(px, sp, pts):
    best = None
    for dy in range(30, 42):
        for dx in range(36, 48):
            e = sum(abs(px[dx + x, dy + y][0] - sp[x, y][0]) + abs(px[dx + x, dy + y][2] - sp[x, y][2])
                    + (0 if px[dx + x, dy + y][3] > 128 else 300) for x, y in pts)
            if best is None or e < best[0]:
                best = (e, dx, dy)
    return best[1:]


def carry():
    stack = load("stack.png")
    sp = stack.load()
    pts = [(x, y) for y in range(stack.height) for x in range(stack.width) if sp[x, y][3] > 128]
    sc = cols(stack)
    os.makedirs(os.path.join(OUT, "carry"), exist_ok=True)
    for i in range(1, 9):
        im = load(f"carry-start/pmm-1/{i}.png")
        px = im.load()
        dx, dy = find_stack(px, sp, pts)
        STACK_AT.append((dx + SHIFT, dy))
        # (Under the stack's own outline nothing of his shows in the game, the stack drawn over it: all of it goes but
        # his skin; round it, a px nearer the stack's colours than his.)
        inside = {(dx + x, dy + y) for x, y in pts}
        ring = {(x + a, y + b) for x, y in inside for a in (-1, 0, 1) for b in (-1, 0, 1)} - inside
        for x, y in inside:
            if px[x, y][3] and not skin(px[x, y]):
                px[x, y] = (0, 0, 0, 0)
        for x, y in ring:
            c = px[x, y]
            if c[3] and not skin(c) and min(d2(c[:3], t) for t in sc) <= min(d2(c[:3], h) for h in his):
                px[x, y] = (0, 0, 0, 0)
        specks(im)
        placed(im).save(os.path.join(OUT, "carry", f"{i - 1}.png"))


def walk():
    os.makedirs(os.path.join(OUT, "walk"), exist_ok=True)
    for i in range(8):
        load(f"char/walk/{i}.png").save(os.path.join(OUT, "walk", f"{i}.png"))


if __name__ == "__main__":
    push()
    carry()
    walk()
    print("the stack's top left in each carry frame (96 canvas, his middle 48):", STACK_AT)
