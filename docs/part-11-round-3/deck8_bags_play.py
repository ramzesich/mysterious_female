"""Deck 8's lady with the bags as built (2026-12-09): with real keys, Bumbusik's tangerine (F) at her, the bags down and
up, Bumbusik walking through her meanwhile, and run into while she walks (10f); recorded as a GIF from the game's
own picture.
    python docs/part-11-round-3/deck8_bags_play.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import wait  # noqa: E402
from build_ship_map import FLOOR_ROW, TILE, exact_x  # noqa: E402

S, W = "window.__ship", "window.__ship.world"
D8 = FLOOR_ROW[8] * TILE
OUT = Path(__file__).parent / "deck8"
LADY = f"{W}.people.byId['haz_bagslady_8_1']"
Q = f"{W}.movers.find(m => m.def && m.def.id === 'haz_bagslady_8')"


def state(b):
    return b.eval(f"(p => ({{x: Math.round(p.x), dir: p.dir, bag: !!p.bag, blocking: p.blocking, frame: p.sprite.frame.name,"
                  f" her: Math.round({S}.player.x), hit: {S}.lastMishap?.id ?? null, mode: {S}.mode }}))({LADY})")


def main():
    b = pt.Browser(stepped=True)
    frames, ok = [], True
    try:
        b.open("?reset&play&at=party8&tangerines=infinite", start=None)
        wait(1.0)
        print("her line:", b.eval(f"(q => q ? [q.def.x0, q.def.x1, q.def.v, q.def.fed, q.def.hold] : null)({Q})"))
        # She waits at her forward end, facing aft; Bumbusik 2.2 m forward of her, facing her.
        b.eval(f"(q => {{ const p = q.people[0]; p.x = {exact_x(84.2)}; q.dir = 1; q.waitUntil = {S}.time.now + 1e9; }})({Q})")
        b.eval(f"{S}.spawnAt({{x: {exact_x(82.4)}, y: {D8}, route: 'inside'}})")
        wait(0.5)
        b.key("right", True); b.advance(2 / 60); b.key("right", False)
        wait(0.2)
        print("before:", state(b))
        b.tap("f")
        # (The camera held on her, so that the whole of it is in the picture.)
        b.eval(f"(c => {{ c.stopFollow(); c.centerOn({exact_x(85.6)}, {D8 - 40}); }})({S}.cameras.main)")
        t0 = b.now()
        walked = False
        while b.now() - t0 < 9:
            b.advance(1 / 20, draw=True)
            frames.append(walk.snap(b).convert("RGB"))
            st = state(b)
            if len(frames) == 40:
                print("her wash, bags down:", b.eval(f"(p => [{S}.highlight.figureLevel(p).k, Math.round(({S}.highlight.rest.get(p.sprite)?.over.alpha ?? 0) * 100) / 100])({LADY})"))
            # Once her bags are down (1.2 s on), Bumbusik walks aft through her.
            if st["bag"] and b.now() - t0 > 1.4 and not walked:
                b.key("right", True)
                walked = True
            if walked and st["her"] > exact_x(87.5):
                b.key("right", False)
            if st["hit"]:
                print("HIT", st)
                ok = False
                break
        b.key("right", False)
        print("after:", state(b), "bag sequence ran:", any(True for _ in frames))
        # Run into her while she walks: 10f.
        b.eval(f"(q => {{ q.waitUntil = 0; }})({Q})")
        b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0; {S}.spawnAt({{x: {exact_x(91.6)}, y: {D8}, route: 'inside'}})")
        wait(0.4)
        b.key("left", True)
        t1 = b.now()
        while b.now() - t1 < 6 and not state(b)["hit"]:
            b.advance(1 / 60)
        b.key("left", False)
        print("run into her:", state(b)["hit"])
        print("errors:", b.errors[-3:])
    finally:
        b.close()
    OUT.mkdir(exist_ok=True)
    v0 = frames[0]
    crop = (110, 95, 370, 180)
    big = [f.crop(crop).resize(((crop[2] - crop[0]) * 3, (crop[3] - crop[1]) * 3), Image.NEAREST) for f in frames]
    big[0].save(OUT / "bags-play.gif", save_all=True, append_images=big[1:], duration=50, loop=0)
    keys = list(range(0, len(big), max(1, len(big) // 12)))[:12]
    st = Image.new("RGB", (big[0].width * 3 + 8, (big[0].height + 4) * 4), (255, 255, 255))
    for n, k in enumerate(keys):
        st.paste(big[k], ((n % 3) * (big[0].width + 4), (n // 3) * (big[0].height + 4)))
    st.save(OUT / "bags-play-keys.png")
    print(len(frames), "frames;", "keys", keys)


if __name__ == "__main__":
    main()
