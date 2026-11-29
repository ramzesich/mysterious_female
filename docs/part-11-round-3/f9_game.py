"""F9 in the running game, by its own start link and real keys: `?play&at=gangway&did=bb1&carry=lunch`, she walks
forward to the officer and E is pressed; the game's own frames from then on, one every 1/15 s, cropped at his post.

    python docs/part-11-round-3/f9_game.py        (from the repo's root)

Into docs/part-11-round-3/f9/game.gif and game.png."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402

OUT = Path(__file__).resolve().parent / "f9"
S, W = "window.__ship", "window.__ship.world"
O = f"{W}.people.byId.npc_officer"
WD, HT, K = 170, 110, 3


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?play&at=gangway&did=bb1&carry=lunch", start=None)
        b.wait(1.0)
        ox, oy = b.eval(f"[{O}.x, {O}.y]")
        st = b.state()
        print("she starts", round(st["x"] - ox), "px from him, carrying", b.eval(f"{W}.carry?.kind"), "mode", st["mode"])
        # (The porter kept out of the picture.)
        b.eval(f"(p => {{ p.x = p.walk.a; p.dir = -1; p.pausedUntil = {S}.time.now + 600000; {W}.people.place(p); }})({W}.people.byId.haz_porter)")
        key = "left" if st["x"] > ox else "right"
        pt.hold_until(b, key, lambda s: abs(s["x"] - ox) < 40, 12)
        b.wait(0.3)
        print("she stops", round(b.state()["x"] - ox), "px from him; his bubble shows:", b.eval(f"{O}.bubbleItems[0].visible"))
        frames, log = [], []

        def grab():
            cam = walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
            x0, y0 = int(round(ox + 14 - cam[0])) - WD // 2, int(round(oy - cam[1])) - HT + 14
            frames.append(walk.snap(b).convert("RGB").crop((x0, y0, x0 + WD, y0 + HT)))
            log.append((b.eval(f"{O}.sprite.frame.name"), b.eval(f"{S}.mode"), round(b.eval(f"{S}.player.x") - ox), b.eval(f"{W}.carry?.kind ?? null")))

        for _ in range(4):
            grab()
            b.wait(1 / 15)
        b.tap("e")
        for _ in range(110):
            grab()
            b.wait(1 / 15)
            if "deck" in pt.save_list(b, "cards") and b.eval(f"{S}.mode") == "play" and len(frames) % 2 == 0 and log[-1][1] == "play" and log[-6][1] == "play":
                break
        big = [f.resize((WD * K, HT * K), Image.NEAREST) for f in frames]
        big[0].save(OUT / "game.gif", save_all=True, append_images=big[1:], duration=70, loop=0, disposal=2)
        cols = 10
        pick = frames[::2]
        sheet = Image.new("RGB", (cols * WD, ((len(pick) + cols - 1) // cols) * HT), (20, 20, 28))
        for i, f in enumerate(pick):
            sheet.paste(f, ((i % cols) * WD, (i // cols) * HT))
        sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(OUT / "game.png")
        meta = b.eval(f"({O}.meta.anims)")
        names = {n: f"{c}{i}" for c in ("idle", "take", "lunch") for i, n in enumerate(meta[c])}
        print(len(frames), "frames;", " ".join(f"{names.get(int(f), f)}" for f, *_ in log))
        print("modes:", "".join("s" if m == "scripted" else "p" for _, m, *_ in log))
        print("her x from him:", [x for _, _, x, _ in log][::6], "carrying at the end:", log[-1][3], "cards", pt.save_list(b, "cards"))
        print("sounds:", b.eval("window.__sfx?.played?.slice(-12) ?? null"))
    finally:
        b.close()


if __name__ == "__main__":
    main()
