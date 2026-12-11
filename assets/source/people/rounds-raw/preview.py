"""The steward's new clips over the running game's own picture of deck 8's hallway (2026-12-11): the renderer's snapshot
(halved: the canvas is 2x) with the old steward, his cart and swan and her hidden; then his frames composed offline at the
game's offsets, through the palette as the people's build puts him: pushing his cart (the game's cart under his hands,
`HANDLE` px ahead of his middle, the towel stack on its top shelf) and carrying the stack to a door (the stack over him at
each frame's place). Frames and GIFs into %TEMP%/bumbusik-fill/rounds/."""
import base64
import io
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
from palettize import palettize  # noqa: E402

T = Path(os.environ["TEMP"]) / "bumbusik-fill" / "rounds"
M = lambda m: 480 + m * 48
FLOOR = 992
HANDLE = 29.5
CART_SHELF = 5                    # the cart's top shelf, rows down from its top
CARRY_SINK = 1                    # his carry 1 px lower than its lowest row (the user)
STACK_ON_CART = 9                 # the stack's left edge, px from the cart's
STACK_AT = [(53, 35), (53, 36), (53, 36), (53, 35), (53, 36), (53, 36), (53, 35), (53, 35)]


def snap(b):
    b.eval("window.__snap = null; window.__game.renderer.snapshot(img => { window.__snap = img.src; })")
    b.advance(1 / 60, draw=True)
    im = Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",")[1]))).convert("RGBA")
    return im.resize((im.width // 2, im.height // 2), Image.NEAREST)


b = pt.Browser(stepped=True)
b.open("?play&at=fwd8&cards=all")
pt.wait(0.5)
b.teleport(M(170.5), FLOOR)
pt.wait(1.0)
b.eval("""(() => { const s = window.__ship, r = s.world.movers.find(m => m.def && m.def.id === 'haz_steward_rounds');
    for (const o of [r.p.sprite, r.cart, r.swan, r.dark]) o.setAlpha(0); s.player.setAlpha(0);
    r.update = () => {}; })()""")
pt.wait(0.3)
bg = snap(b)
cam = b.eval("(() => { const c = window.__ship.cameras.main; return { x: c.worldView.x, y: c.worldView.y, z: c.zoom }; })()")
b.close()
bg.save(T / "hall-bare.png")
print("camera", cam, bg.size)
sx = lambda wx: round(wx - cam["x"])      # (the snapshot halved: 1 world px a px)
sy = lambda wy: round(wy - cam["y"])

cart = Image.open(HERE / "cart.png").convert("RGBA")
stack = Image.open(HERE / "stack.png").convert("RGBA")
pal = lambda im: palettize(im.convert("RGBA"))


def lowest(im):
    a = im.getchannel("A")
    return max(y for y in range(im.height) if any(a.getpixel((x, y)) for x in range(im.width)))


def figure(canvas, im, x, floor, sink=0):
    # (As the people's build: the canvas centred on his middle, its lowest row on the floor's row over it; `sink` px lower:
    # his carry, the user, 2026-12-11: "Move his carry ground level 1px down".)
    canvas.alpha_composite(im, (sx(x) - im.width // 2, sy(floor) - 1 - lowest(im) + sink))


def push_frames(x0, speed=4.4):
    out = []
    for k in range(16):
        i = k % 8
        x = x0 + k * speed
        f = bg.copy()
        cx = x + HANDLE
        left = round(cx - cart.width / 2)
        f.alpha_composite(cart, (sx(left), sy(FLOOR) - cart.height))
        f.alpha_composite(stack, (sx(left + STACK_ON_CART), sy(FLOOR) - cart.height + CART_SHELF - stack.height))
        figure(f, pal(Image.open(HERE / "built" / "push" / f"{i}.png")), x, FLOOR)
        out.append(f)
    return out


def carry_frames(x0, speed=4.4):
    out = []
    for k in range(16):
        i = k % 8
        x = x0 + k * speed
        f = bg.copy()
        im = pal(Image.open(HERE / "built" / "carry" / f"{i}.png"))
        figure(f, im, x, FLOOR, CARRY_SINK)
        dx, dy = STACK_AT[i]
        # (The stack's place in the frame, relative to his middle (48) and his lowest row.)
        f.alpha_composite(stack, (sx(x) - 48 + dx, sy(FLOOR) - 1 - lowest(im) + CARRY_SINK + dy))
        out.append(f)
    return out


for name, frames in (("push", push_frames(M(166.0))), ("carry", carry_frames(M(169.6)))):
    frames[0].save(T / f"preview-{name}.png")
    big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST).convert("RGB") for f in frames]
    big[0].save(T / f"preview-{name}.gif", save_all=True, append_images=big[1:], duration=110, loop=0)
    strip = Image.new("RGBA", (160 * 4, 110 * 2))
    for k in range(8):
        f = frames[k]
        cx = sx((M(166.0) if name == "push" else M(169.6)) + k * 4.4)
        crop = f.crop((cx - 40, sy(FLOOR) - 90, cx + 120, sy(FLOOR) + 20))
        strip.alpha_composite(crop, ((k % 4) * 160, (k // 4) * 110))
    strip.resize((strip.width * 3, strip.height * 3), Image.NEAREST).save(T / f"preview-{name}-strip.png")
print("done")
