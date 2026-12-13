"""Finding 4, VJ: what stands between 165 and 194 m of deck 9's corridor, measured in the running game (printed)."""
import sys, json
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
OUT = Path(__file__).resolve().parent
S = "window.__ship"
b = pt.Browser(stepped=True, closeups=False)
try:
    b.open("?play&at=steward&did=stage_clear", start=None); b.wait(0.8)
    y = b.eval(f"{S}.player.y")
    print("doors", b.eval(f"{S}.cabinDoorsDrawn.filter(d => Math.abs(d.y - {y}) < 80).map(d => +(d.x/48-10).toFixed(2)).filter(m => m > 155 && m < 196)"))
    print("spots", b.eval(f"{S}.doorSpots.filter(d => Math.abs(d.y - {y}) < 80).map(d => +(d.x/48-10).toFixed(2)).filter(m => m > 155 && m < 196)"))
    print("things", b.eval(f"{S}.world.things.filter(t => Math.abs((t.y||0) - {y}) < 80 && t.route === 'inside' && t.x/48-10 > 155 && t.x/48-10 < 196).map(t => [t.id, t.kind, +(t.x/48-10).toFixed(2), t.width||0])"))
    print("movers", b.eval(f"{S}.world.movers.filter(m => m.def && Math.abs((m.def.y||0) - {y}) < 80 && m.def.x/48-10 > 155 && m.def.x/48-10 < 196).map(m => [m.def.id, +(m.def.x/48-10).toFixed(2)])"))
    print("adjoin", b.eval(f"(r => r && JSON.stringify(r.doors || r.def || Object.keys(r)))({S}.world.rooms && ([].concat(Object.values({S}.world.rooms))).find(r => r.id === 'adjoin'))"))
finally:
    b.close()
