"""A walk looked at before the user sees it (docs/fill-method.md, step 1): a stretch of a deck as one strip at the
game's own pixels, a sweep of take-offs against a thing, and a walk played with real keys and recorded.

    python tools/walk.py strip 5 79 134 [--query "?reset&play"] [--name deck5a] [--add pic.png@85.8[,dy[,depth]]] ...
        A deck from one metre to another, cut open, as the game draws it (the renderer's snapshot, never a
        screenshot resampled), in rows with a metre scale. `--add`: a picture that is not in the game yet, stood on
        the floor at its metre (`dy` px up; `depth`: props, the default, or back, front): the preview's picture.
        She is elsewhere, so what a deck draws only while she is on it (a sprinkler's rain) is not there.

    python tools/walk.py sweep 4 144.9 [--load lunch] [--query Q] [--live JS] [--from 12 --to 76 --step 4] [--hold 0.45]
        Her jump against a thing at that metre, from both sides, a take-off every `step` px from `from` to `to` px
        short of its middle: past it, on top of it, stopped by it, or hit. `--load`: with that load in her hands
        (its low hop). `--live`: the thing moves, its x in px read from the game by this JS each frame, and whether
        it was coming at her or going from her at the take-off.

    python tools/walk.py record "?play&at=atrium-floor" 5 120 [--from 5:100] [--load lunch] [--hops 104.1,..]
                               [--excuse haz_waiter] [--every 0.1] [--crop 480] [--name walk]
        From where the link puts her (walked exactly as given; `--from deck:m` says so when she is moved first) she
        runs to the metre with real keys, E at the doors across the deck, a jump at each take-off of `--hops`: a
        frame every `every` seconds on one sheet, her state under each, a GIF at the same pace, and a log of what
        changed (her mode, her load, a hit).

Pictures go to %TEMP%/bumbusik-playtest/walk/. Stepped, as the playtests are.
"""
import argparse
import base64
import io
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import playtest as pt
from playtest import exact_x as x_of, floor_y      # (a metre's exact px: playtest's `x_of` is a tile's middle)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

OUT = pt.OUT / "walk"
S, W = "window.__ship", "window.__ship.world"
TOP, BOTTOM = 150, 22           # a strip's rows over the floor line and under it


def metres(x):
    return round((x - 480) / 48, 1)


def snap(b):
    """The canvas exactly, at game px (480 x 270): the renderer's snapshot, halved."""
    b.eval("window.__snap = null; window.__game.renderer.snapshot(img => { window.__snap = img.src; })")
    b.advance(1 / 60, draw=True)
    data = b.eval("window.__snap")
    img = Image.open(io.BytesIO(base64.b64decode(data.split(",")[1]))).convert("RGB")
    return img.resize((img.width // 2, img.height // 2), Image.NEAREST)


def js(b, text):
    return b.eval(f"(() => {{ return {text}; }})()")


def add_picture(b, path, deck, m, dy=0, depth="props", key=None):
    """A picture that is not in the game stood on a deck's floor at its metre, its middle there (the preview's)."""
    key = key or "preview:" + Path(path).stem
    data = base64.b64encode(Path(path).read_bytes()).decode()
    depths = {"props": "s.DEPTH.props", "back": "s.DEPTH.decor", "front": "s.DEPTH.player + 0.5"}
    b.eval(f"""new Promise(done => {{ const s = {S}; const put = () => {{
            const img = s.add.image({x_of(m)}, {floor_y(deck) - dy}, '{key}').setOrigin(0.5, 1).setDepth({depths.get(depth, depth)});
            s.world.add([img]); (window.__previews ??= []).push(img); done(true); }};
        if (s.textures.exists('{key}')) put(); else {{ s.textures.once('addtexture-{key}', put); s.textures.addBase64('{key}', 'data:image/png;base64,{data}'); }} }})""",
           settle=True)


def panorama(b, deck, m0, m1):
    """One strip of a deck from m0 to m1 metres at game px: the deck cut open, the camera moved screen by screen."""
    fy = floor_y(deck)
    x0, x1 = int(x_of(m0)), int(x_of(m1))
    strip = Image.new("RGB", (x1 - x0, TOP + BOTTOM))
    x = x0
    while x < x1:
        b.eval(f"(() => {{ const s = {S}, c = s.cameras.main; s.viewOverride = {deck}; c.stopFollow(); c.centerOn({x + 240}, {fy - 65}); }})()")
        b.wait(2.0 if x == x0 else 0.5)      # (the first screen: the cut-away's fade to this deck)
        img = snap(b)
        sx, sy = js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
        dx, dy = int(round(sx)) - x, int(round(sy)) - (fy - 200)
        strip.paste(img.crop((-dx, 200 - TOP - dy, 480 - dx, 200 + BOTTOM - dy)), (x - x0, 0))
        x += 480
    return strip


def rows_of(strip, m0, width=1440, gap=6, label=None):
    """A long strip cut into rows, a metre scale along each row's top (a mark every metre, a number every five)."""
    n = (strip.width + width - 1) // width
    h = strip.height + 12
    out = Image.new("RGB", (min(width, strip.width), n * (h + gap) + (10 if label else 0)), (20, 20, 28))
    d = ImageDraw.Draw(out)
    first = (-m0 * 48) % 48
    for i in range(n):
        piece = strip.crop((i * width, 0, min((i + 1) * width, strip.width), strip.height))
        y = i * (h + gap)
        out.paste(piece, (0, y + 12))
        px = (first - i * width) % 48
        while px < piece.width:
            mm = round(m0 + (i * width + px) / 48)
            five = mm % 5 == 0
            d.line((px, y + (6 if five else 9), px, y + 11), fill=(255, 255, 0))
            if five:
                d.text((px + 2, y - 1), str(mm), fill=(255, 255, 0))
            px += 48
    if label:
        d.text((4, out.height - 13), label, fill=(120, 255, 255))
    return out


def strip(b, deck, m0, m1, name, adds=(), label=None):
    """The strip of a stretch, raw (`<name>-strip.png`) and in rows with its scale (`<name>.png`)."""
    OUT.mkdir(parents=True, exist_ok=True)
    b.eval(f"{S}.player.setAlpha(0)")
    for path, m, dy, depth in adds:
        add_picture(b, path, deck, m, dy, depth)
    raw = panorama(b, deck, m0, m1)
    raw.save(OUT / f"{name}-strip.png")
    rows = rows_of(raw, m0, label=label or f"deck {deck}, {m0:g} to {m1:g} m")
    rows.save(OUT / f"{name}.png")
    return OUT / f"{name}.png"


# --- The sweep of take-offs ------------------------------------------------------------------------------------
def take_off(b, deck, x, side, off, load=None, live=None, hold=0.45, run=110):
    """One jump at a thing whose middle is at x px (or where `live` says): she runs at it from `side` (-1 from forward
    of it going aft, 1 from aft of it going forward) and jumps `off` px short of its middle. What came of it."""
    fy = floor_y(deck)
    b.wait_for(f"{S}.mode === 'play'", timeout=20)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0; {S}.flinchUntil = 0")
    at = lambda: b.eval(live) if live else x
    b.eval(f"{S}.spawnAt({{x: {at() + side * (off + run)}, y: {fy}, route: 'inside'}})")
    b.wait(0.3)
    if load:
        b.eval(f"if (!{W}.carry) {W}.carryBox.take('{load}')")
        b.wait(0.1)
    key = "left" if side > 0 else "right"
    b.key(key, True)
    coming = None
    for _ in range(240):
        t0 = at()
        b.advance(1 / 60)
        t1 = at()
        if (js(b, f"{S}.player.x") - (t1 + side * off)) * side <= 0:
            coming = None if t1 == t0 else ((t1 - t0) * side > 0)
            break
    else:                           # (something else stands between her start and this take-off)
        b.key(key, False)
        return f"never reached the take-off (stopped at {pt.her(b)['m']} m)", None, 0
    b.key("space", True)
    top = 0
    for i in range(100):            # (1.67 s at the most: the jump, and down past the thing or onto it)
        if i == round(hold * 60):
            b.key("space", False)
        b.advance(1 / 60)
        y = fy - js(b, f"{S}.player.y")
        top = max(top, y)
        # (Down again on the floor: she stops there, short of whatever stands next along the deck.)
        if i > 12 and y < 1 and js(b, f"{S}.player.body.blocked.down || {S}.player.body.touching.down"):
            break
    b.key(key, False)
    b.key("space", False)
    b.wait(0.25)
    s = pt.her(b)
    mid = at()
    what = (f"hit:{s['hit']}" if s["hit"] else "lost" if load and s["carry"] != load else
            "past" if (s["x"] - mid) * side < -18 else "on top" if fy - s["y"] > 6 else "stopped")
    return what, coming, round(top)


def sweep(b, deck, m, load=None, live=None, lo=12, hi=76, step=4, hold=0.45, run=110):
    x = x_of(m)
    out = {}
    for side in (-1, 1):
        res = [(off,) + take_off(b, deck, x, side, off, load, live, hold, run) for off in range(lo, hi + 1, step)]
        out[side] = res
        way = "going aft" if side < 0 else "going forward"
        good = [r for r in res if r[1] in ("past", "on top")]
        print(f"  {way:14} {len(good)} of {len(res)} take-offs get by" + (f" (with the {load})" if load else " (hands free)"))
        for off, what, coming, top in res:
            how = "" if coming is None else " (it was coming at her)" if coming else " (it was going from her)"
            print(f"      {off:3} px short: {what}{how}, her feet {top} px up at the most")
    return out


# --- A walk played with real keys and recorded -------------------------------------------------------------------
def record(b, deck, m, name, every=0.1, crop=480, **walk):
    """She runs to `m` on `deck` (`walk`: pt.walk_to's hops, waits, excuse); a frame every `every` s. Returns why the walk
    ended ("" there), the frames and the log's lines."""
    OUT.mkdir(parents=True, exist_ok=True)
    frames, log, last, due = [], [], {}, [b.now()]
    t0 = b.now()

    def each(b, s):
        nonlocal last
        t = b.now() - t0
        changed = {k: s[k] for k in ("mode", "carry", "hit", "door", "bubble") if s[k] != last.get(k)}
        if changed:
            log.append(f"{t:6.2f} s  {s['m']:6.1f} m  " + "  ".join(f"{k}: {v}" for k, v in changed.items()))
        last = s
        if b.now() >= due[0]:
            due[0] += every
            img = snap(b)
            cam = js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
            frames.append((t, s, img, cam))

    why = pt.walk_to(b, deck, m, each=each, **walk)
    end = pt.her(b)
    log.append(f"{b.now() - t0:6.2f} s  {end['m']:6.1f} m  " + (f"STOPPED: {why}" if why else "there"))
    if not frames:
        return why, frames, log
    # (Each frame cut to its deck's band round her; four to a row; her state under each.)
    fy, cells = floor_y(deck), []
    for t, s, img, cam in frames:
        cy = int(round(s["y"] - cam[1]))
        cx = int(round(s["x"] - cam[0]))
        x0 = max(0, min(480 - crop, cx - crop // 2))
        y0 = max(0, min(270 - (TOP + BOTTOM), cy - TOP))
        cells.append((t, s, img.crop((x0, y0, x0 + crop, y0 + TOP + BOTTOM))))
    cols = max(1, 1920 // crop)
    ch = TOP + BOTTOM + 12
    sheet = Image.new("RGB", (cols * crop, ((len(cells) + cols - 1) // cols) * ch), (20, 20, 28))
    d = ImageDraw.Draw(sheet)
    for i, (t, s, cell) in enumerate(cells):
        x, y = (i % cols) * crop, (i // cols) * ch
        sheet.paste(cell, (x, y))
        d.text((x + 2, y + TOP + BOTTOM), f"{t:5.2f}s {s['m']:.1f}m {s['mode']} {s['anim']}" + (f" [{s['carry']}]" if s["carry"] else "")
               + (f" HIT {s['hit']}" if s["hit"] else ""), fill=(255, 255, 0))
    sheet.save(OUT / f"{name}-sheet.png")
    big = [c.resize((c.width * 2, c.height * 2), Image.NEAREST) for _, _, c in cells]
    big[0].save(OUT / f"{name}.gif", save_all=True, append_images=big[1:], duration=max(20, round(every * 100) * 10), loop=0, disposal=2)
    (OUT / f"{name}.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
    return why, frames, log


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("strip")
    a.add_argument("deck", type=int), a.add_argument("m0", type=float), a.add_argument("m1", type=float)
    a.add_argument("--query", default="?reset&play"), a.add_argument("--name"), a.add_argument("--add", action="append", default=[])
    a = sub.add_parser("sweep")
    a.add_argument("deck", type=int), a.add_argument("m", type=float)
    # (Never `?cards=all` by default: under it every flag reads as set, and what goes at a flag is gone.)
    a.add_argument("--load"), a.add_argument("--query", default="?reset&play"), a.add_argument("--live")
    a.add_argument("--from", dest="lo", type=int, default=12), a.add_argument("--to", dest="hi", type=int, default=76)
    a.add_argument("--step", type=int, default=4), a.add_argument("--hold", type=float, default=0.45)
    # (`--run`: her run-up, px before the take-off; shorter where a door or another thing stands 2 m off.)
    a.add_argument("--run", type=int, default=110)
    a = sub.add_parser("record")
    a.add_argument("query"), a.add_argument("deck", type=int), a.add_argument("m", type=float)
    a.add_argument("--from", dest="start"), a.add_argument("--load"), a.add_argument("--hops", default=""), a.add_argument("--excuse", default="")
    a.add_argument("--every", type=float, default=0.1), a.add_argument("--crop", type=int, default=480), a.add_argument("--name", default="walk")
    o = ap.parse_args()
    b = pt.Browser(stepped=True)
    try:
        if o.cmd == "strip":
            b.open(o.query, start=None)
            b.wait(1.0)
            adds = []
            for spec in o.add:
                path, rest = spec.rsplit("@", 1)
                parts = rest.split(",")
                adds.append((path, float(parts[0]), int(parts[1]) if len(parts) > 1 and parts[1] else 0, parts[2] if len(parts) > 2 else "props"))
            name = o.name or f"deck{o.deck}-{o.m0:g}-{o.m1:g}"
            print(strip(b, o.deck, o.m0, o.m1, name, adds, label=f"deck {o.deck}, {o.m0:g} to {o.m1:g} m   {o.query}"))
        elif o.cmd == "sweep":
            b.open(o.query, start=None)
            b.wait(1.0)
            print(f"deck {o.deck}, {o.m:g} m" + (f", live: {o.live}" if o.live else ""))
            sweep(b, o.deck, o.m, o.load, o.live, o.lo, o.hi, o.step, o.hold, o.run)
        else:
            b.open(o.query, start=None)
            b.wait(1.0)
            s = pt.her(b)
            print(f"the link puts her at deck {round(12 - (s['y'] - 416) / 144)}, {s['m']} m")
            if o.start:
                d, mm = o.start.split(":")
                b.teleport(x_of(float(mm)), floor_y(int(d)))
                print(f"moved by hand to deck {d}, {mm} m")
            if o.load:
                b.eval(f"{W}.carryBox.take('{o.load}')")
                b.wait(0.2)
            why, frames, log = record(b, o.deck, o.m, o.name, o.every, o.crop,
                                      hops=[float(v) for v in o.hops.split(",") if v], excuse=[v for v in o.excuse.split(",") if v])
            print("\n".join(log))
            print(f"{len(frames)} frames: {OUT / (o.name + '-sheet.png')}  {OUT / (o.name + '.gif')}")
        if b.errors:
            print("errors:", b.errors[-3:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
