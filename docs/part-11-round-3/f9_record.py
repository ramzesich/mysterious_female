"""F9 (the user's play, 2026-11-29: "When we hand over the dish, the animation doesn't make a lot of sense: he is
munching, and she is standing there with the closed dish"): the lunch handed to the gangway's officer, recorded in the
running game with real keys. Run from the repo's root:

    python docs/part-11-round-3/f9_record.py [name]

Into docs/part-11-round-3/f9/<name>.gif (100 ms a frame, the game's pixels three times) and <name>.png (a strip)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D4  # noqa: E402

OUT = Path(__file__).resolve().parent / "f9"
OUT.mkdir(exist_ok=True)
S = "window.__ship"
O = f"{S}.world.people.byId.npc_officer"
WD, HT, K = 150, 110, 3


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "now"
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=gangway&did=bb1", start=None)
        b.wait(1.0)
        # (The porter kept at his round's forward end: this is the officer's picture.)
        b.eval(f"(p => {{ p.x = p.walk.a; p.dir = -1; p.pausedUntil = {S}.time.now + 600000; {S}.world.people.place(p); }})({S}.world.people.byId.haz_porter)")
        b.eval(f"{S}.world.carryBox.take('lunch')")
        ox = b.eval(f"{O}.x")
        b.teleport(ox + 60, D4)
        b.wait(0.6)
        why = pt.walk_to(b, 4, (ox + 26 - 480) / 48, limit=6)
        b.wait(0.4)
        frames, labels, t = [], [], 0.0

        def grab():
            img = walk.snap(b)
            cam = walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
            x = max(0, min(480 - WD, int(round(ox + 14 - cam[0])) - WD // 2))
            y = int(round(D4 - cam[1])) - HT + 14
            frames.append(img.crop((x, y, x + WD, y + HT)))
            labels.append(f"{t:4.1f} {b.eval(f'{O}.sprite.anims.currentAnim?.key ?? null') or ''} | {pt.her(b)['anim']}")

        grab()
        b.tap("e")
        while t < 9.0:
            b.wait(0.1)
            t += 0.1
            grab()
            if t > 2 and pt.her(b)["mode"] == "play" and "deck" in pt.save_list(b, "cards"):
                break
        big = [f.resize((WD * K, HT * K), Image.NEAREST) for f in frames]
        big[0].save(OUT / f"{name}.gif", save_all=True, append_images=big[1:], duration=100, loop=0, disposal=2)
        pick = frames[::3]
        cols = 8
        sheet = Image.new("RGB", (cols * WD, ((len(pick) + cols - 1) // cols) * (HT + 11)), (20, 20, 28))
        d = ImageDraw.Draw(sheet)
        for i, f in enumerate(pick):
            x, y = (i % cols) * WD, (i // cols) * (HT + 11)
            sheet.paste(f, (x, y))
            d.text((x + 2, y + HT), labels[i * 3][:30], fill=(255, 255, 0))
        sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(OUT / f"{name}.png")
        print(name, why, len(frames), "frames;", sorted(set(l.split(' ', 2)[-1] for l in labels)))
        print(b.errors[-2:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
