"""The link as given, walked with real keys: ?reset&play&at=spa, from the reception aft into the sauna."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]; HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
S = "window.__ship"
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=spa", start=None); b.wait(1.5); print("start", (b.eval(f"{S}.player.x") / 48 - 10)); walk.snap(b).convert("RGB").resize((960, 540), 0).save(HERE / "spa-link.png")
    print(pt.walk_to(b, 11, 47.0, limit=12), b.eval(f"{S}.player.x / 48 - 10")); b.tap("e"); b.wait(0.4)
    print(pt.walk_to(b, 11, 50.0, limit=12), b.eval(f"{S}.player.x / 48 - 10"), b.eval("window.__errors || []"))
finally:
    b.close()
