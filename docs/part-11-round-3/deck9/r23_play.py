"""The steward's round as built, played with real keys from the link's place, as play has it there (the dash known, no card, no crawling,
no tangerine): the block, the dash at it, the family's cabins, the fort, the push, the three doors, the card, he goes.
r23-play.png: the game's full view at each; r23-*.gif none. Prints what happened when."""
import sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
OUT = Path(__file__).resolve().parent
S = "window.__ship"; W = f"{S}.world"; Q = f"{W}.story.round"
LINK = "?play&at=steward&did=bb1,lunch,bb2,bb3,pills,stage_clear,hint_throw"
shots = []
def st(b): return b.eval(f"[{S}.route, {S}.mode, +{S}.player.x.toFixed(1), {S}.crawling, {S}.save.cards, {S}.save.tangerines, {S}.save.verbs]")
def shot(b, what): shots.append((what, walk.snap(b))); print(f"{what:34s}", st(b), b.eval(f"[{Q}.served, {Q}.T, +{W}.pushables.find(t => t.id === 'cart_steward').x.toFixed(1)]"))
if __name__ == "__main__":
    b = pt.Browser(stepped=True, closeups=True, hints=True)
    try:
        b.open(LINK, start=None); b.wait(0.8)
        shot(b, "start")
        b.key("right", True); b.wait(1.6); shot(b, "walks aft: stopped")
        b.tap("d"); b.wait(0.5); b.key("space", True); b.wait(0.6); b.key("space", False); b.key("right", False); b.wait(0.4); shot(b, "a dash and a jump at it")
        door = b.eval(f"{S}.rooms.find(r => r.route === 'adjoin').doors[0].outX")
        b.key("left", True)
        for _ in range(400):
            b.advance(1 / 60, draw=False)
            if b.eval(f"{S}.player.x") <= door + 4: break
        b.key("left", False); b.wait(0.2); b.tap("e"); b.wait(1.0); shot(b, "in at the family's door")
        b.key("right", True)
        for _ in range(400):
            b.advance(1 / 60, draw=False)
            if b.eval(f"{S}.save.flags.includes('hint_crawl')"): break
        b.wait(0.3); b.key("right", False)
        for _ in range(40):
            b.wait(0.1)
            if pt.hint_up(b): break
        b.wait(0.3); shot(b, "at the fort: the hint"); print("  hint:", pt.hint_up(b))
        b.tap("escape"); b.wait(0.6)
        b.key("down", True); b.key("right", True); b.wait(0.75); shot(b, "in at its mouth"); b.wait(0.7); shot(b, "through the fort")
        b.wait(2.2); b.key("down", False)
        b.wait(1.0); b.key("right", False); b.wait(0.3); shot(b, "past it")
        d2 = b.eval(f"{S}.rooms.find(r => r.route === 'adjoin').doors[1].x")
        k = "right" if b.eval(f"{S}.player.x") < d2 else "left"
        b.key(k, True)
        for _ in range(400):
            b.advance(1 / 60, draw=False)
            if abs(b.eval(f"{S}.player.x") - d2) < 5: break
        b.key(k, False); b.wait(0.3); b.tap("e"); b.wait(1.0); shot(b, "out at the far door")
        b.key("left", True); b.wait(0.8); shot(b, "behind the trolley")
        b.key("left", False); b.tap("e"); b.wait(0.4); shot(b, "E: she takes hold")
        b.key("left", True); t = 0; seen = None
        for _ in range(60 * 30):
            b.advance(1 / 60, draw=False); t += 1 / 60
            now = b.eval(f"[{Q}.served, {Q}.T !== null]")
            if now != seen:
                print(f"  {t:5.2f} s", now, st(b)[1]); seen = now
                if now[1]: b.advance(0.75, draw=False); t += 0.75; shot(b, f"door {now[0] + 1}")
            if b.eval(f"{S}.save.flags.includes('cart_free')"): break
        b.key("left", False); b.wait(1.2); shot(b, "thanks")
        for _ in range(300):
            b.advance(1 / 60, draw=False)
            if b.eval(f"{S}.save.cards.includes('hk')"): break
        b.wait(0.6); shot(b, "the card")
        b.tap("escape"); b.wait(1.2); shot(b, "he goes"); b.wait(1.5); shot(b, "past her")
        # After him, to his door.
        b.key("right", True)
        for _ in range(60 * 40):
            b.advance(1 / 60, draw=False)
            if b.eval(f"{Q}.away?.open || {Q}.gone"): break
            hx, x = b.eval(f"[{S}.player.x, {Q}.img.x]")
            b.key("right", hx < x - 60)
        b.key("right", False); b.wait(0.45); shot(b, "in at the crew door"); b.wait(0.7); shot(b, "he too"); b.wait(2); shot(b, "gone")
        print("flags", b.eval(f"{S}.save.flags"), "collected", b.eval(f"{S}.save.collected"), "errors", b.eval("window.__errors || []"))
    finally:
        b.close()
        n = len(shots); s = Image.new("RGB", (3 * 484, ((n + 2) // 3) * 274), (20, 20, 28))
        for i, (_, f) in enumerate(shots): s.paste(f, (i % 3 * 484, i // 3 * 274))
        s.save(OUT / "r23-play.png")
