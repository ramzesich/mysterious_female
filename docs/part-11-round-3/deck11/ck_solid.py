"""Would the game hold if nobody could jump over the old lady until the horn? Nothing of the game is changed: each page opened here gets her
block made 88 px wide and to the sky, and the playtests named are run on it.

    python docs/part-11-round-3/deck11/ck_solid.py golden region8 ..."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
SOLID = """(() => { const z = window.__ship.world.things.find(t => t.id === 'blk_oldlady')?.zone; if (!z) return 'none';
  z.setSize(88, 400).setOrigin(0.5, 1); z.body.setSize(88, 400); z.body.updateFromGameObject(); return [z.body.left, z.body.right, z.body.top, z.body.bottom, z.body.enable]; })()"""
was = pt.Browser.open


def opened(self, *a, **k):
    r = was(self, *a, **k)
    self.solid = self.eval(SOLID)
    return r


pt.Browser.open = opened
if __name__ == "__main__":
    import io, contextlib
    for n in sys.argv[1:]:
        fn = getattr(pt, "scenario_" + n.replace(".", "__"))
        b = pt.Browser(stepped=True)
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                ok = fn(b)
        except Exception as e:
            ok = f"stopped: {type(e).__name__} {str(e)[:200]}"
        finally:
            solid = getattr(b, "solid", None)
            b.close()
        out = [l for l in buf.getvalue().splitlines() if "ok " not in l[:8]]
        print("==", n, ok, "block", solid, "| checks", buf.getvalue().count("\n"), flush=True)
        for l in out[:12]:
            print("    ", l[:260], flush=True)
