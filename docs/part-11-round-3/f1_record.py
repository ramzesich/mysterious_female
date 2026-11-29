"""F1 (the user's play, 2026-11-29): the porter's gags where she ends on his bags (8a, 8c), recorded in the running game
as she meets them with real keys: on her feet and in the air. Run from the repo's root:

    python docs/part-11-round-3/f1_record.py [name ...]

Into docs/part-11-round-3/f1/: a strip of every case (a frame every 1/15 s, the game's own pixels doubled) and a GIF."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D4  # noqa: E402

OUT = Path(__file__).resolve().parent / "f1"
OUT.mkdir(exist_ok=True)
S = "window.__ship"
P = f"{S}.world.people.byId.haz_porter"
EVERY = 1 / 20
W, H = 200, 110


def porter(b, x, way, walking=True):
    b.eval(f"(p => {{ p.x = {x}; p.dir = {way}; p.pausedUntil = {'0' if walking else f'{S}.time.now + 600000'}; {S}.world.people.place(p); }})({P})")


def case(b, name, her_dx, his_way, keys, jump_after=None, secs=7.0, face=1):
    """He at the middle of his beat going `his_way`; she `her_dx` px from him (minus: forward of him), facing `face`;
    `keys` held from the start; Space after `jump_after` s."""
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0; {S}.world.touchCool = 0")
    x0 = b.eval(f"({P}.walk.a + {P}.walk.b) / 2")
    porter(b, x0, his_way, walking=False)
    b.teleport(x0 + her_dx, D4)
    b.wait(0.6)
    b.eval(f"{S}.player.setFlipX({'true' if face < 0 else 'false'})")
    porter(b, x0, his_way)
    frames, t, hit, jumped, t_hit = [], 0.0, None, False, None
    for k in keys:
        b.key(k, True)
    while t < secs:
        if jump_after is not None and not jumped and t >= jump_after:
            b.key("space", True)
            jumped = True
        img = walk.snap(b)
        s = pt.her(b)
        cam = walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
        cx, cy = int(round(s["x"] - cam[0])), int(round(D4 - cam[1]))
        x = max(0, min(480 - W, cx - W // 2))
        y = max(0, min(270 - H, cy - H + 14))
        gag = walk.js(b, f"(() => {{ const l = {S}.worldLayer.list.filter(o => o.texture && o.texture.key === 'her-mishaps' && o.visible); return l.length ? l[0].anims.currentAnim?.key + ':' + l[0].anims.currentFrame?.index : null; }})()")
        frames.append((t, s, gag, img.crop((x, y, x + W, y + H))))
        if s["hit"] and t_hit is None:
            t_hit = t
            for k in keys:
                b.key(k, False)
            b.key("space", False)
        hit = hit or s["hit"]
        b.wait(EVERY)
        t += EVERY
        if t_hit is not None and s["mode"] == "play" and t > t_hit + 1.0:
            break
    for k in list(keys) + ["space"]:
        b.key(k, False)
    # (From a third of a second before the hit.)
    i0 = max(0, next((i for i, f in enumerate(frames) if t_hit is not None and f[0] >= t_hit - 0.4), 0))
    frames = frames[i0:i0 + 64]
    cols = 8
    sheet = Image.new("RGB", (cols * W, ((len(frames) + cols - 1) // cols) * (H + 11)), (20, 20, 28))
    d = ImageDraw.Draw(sheet)
    for i, (t, s, gag, c) in enumerate(frames):
        x, y = (i % cols) * W, (i // cols) * (H + 11)
        sheet.paste(c, (x, y))
        d.text((x + 2, y + H), f"{t:4.2f} {gag or s['anim']}"[:33], fill=(255, 255, 0))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(OUT / f"{name}.png")
    big = [c.resize((W * 3, H * 3), Image.NEAREST) for _, _, _, c in frames]
    big[0].save(OUT / f"{name}.gif", save_all=True, append_images=big[1:], duration=50, loop=0, disposal=2)
    print(f"{name}: hit {hit} at {t_hit}, {len(frames)} frames")
    # (Out of the scare, at her checkpoint, before the next.)
    b.wait(1.5)


CASES = {
    # On her feet, the usual falls. 8a: she runs into the cart's front, bounces off and sits.
    "8a-run": dict(her_dx=-150, his_way=-1, keys=["right"]),
    # 8c: she stands with her back to him, the cart reaches her: she trips forward and lies dazed.
    "8c-stand": dict(her_dx=-60, his_way=-1, keys=[], face=-1),
    # 8b, as it was: she stands facing him.
    "8b-stand": dict(her_dx=-60, his_way=-1, keys=[]),
    # In a jump onto his bags. Facing him, coming down on them: draped at once.
    "air-down-facing": dict(her_dx=-140, his_way=-1, keys=["right"], jump_after=0.0),
    # Facing him, going up into their front (a jump begun too late).
    "air-up-facing": dict(her_dx=-150, his_way=-1, keys=["right"], jump_after=0.36),
    # Facing him, a jump over his bags that comes down on him.
    "air-onto-him": dict(her_dx=-150, his_way=-1, keys=["right"], jump_after=0.1),
    # Her back to him, a hop on the spot as the cart arrives: sat on them, wheeled on.
    "air-down-back": dict(her_dx=-52, his_way=-1, keys=[], face=-1, jump_after=0.05),
}


def main():
    names = sys.argv[1:] or list(CASES)
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=gangway", start=None)
        b.wait(1.0)
        print("porter:", b.eval(f"[{P}.walk.a, {P}.walk.b, {P}.walk.v, {P}.attached[0]?.dx, {P}.dir]"))
        for n in names:
            case(b, n, **CASES[n])
        print(b.errors[-3:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
