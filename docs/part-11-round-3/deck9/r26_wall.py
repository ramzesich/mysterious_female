"""The user's finding: after the card she could not pass where the steward had stood. From the end of the push, left at once."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
S = "window.__ship"; W = f"{S}.world"; Q = f"{W}.story.round"; C = f"{W}.pushables.find(t => t.id === 'cart_steward')"
b = pt.Browser(stepped=True, closeups="--closeups" in sys.argv)
try:
    b.open("?play&at=steward&did=bb1,lunch,bb2,bb3,pills,stage_clear,hint_throw,hint_crawl", start=None); b.wait(0.8)
    b.eval(f"{S}.player.body.reset({C}.x + 31, 848)"); b.wait(0.4); b.tap("e"); b.wait(0.3)
    b.key("left", True)
    for _ in range(60 * 30):
        b.advance(1 / 60, draw=False)
        if b.eval(f"{S}.save.cards.includes('hk')"): break
    for i in range(16):
        b.advance(0.25, draw=False)
        print(round(i * .25 + .25, 2), b.eval(f"[{S}.mode, +{S}.player.x.toFixed(1), {S}.player.body.blocked.left, {S}.player.body.touching.left, {C}.zone.body.enable, {C}.zone.body.x, {C}.zone.body.width, {S}.save.flags.includes('steward_gone')]"))
finally: b.close()
