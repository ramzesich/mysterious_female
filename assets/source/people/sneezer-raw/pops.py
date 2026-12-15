"""The words of the rough's popups as the game draws them (pops/<n>.png)."""
import base64
from pathlib import Path
import place as P
HERE = Path(__file__).resolve().parent
(HERE / "pops").mkdir(exist_ok=True)
b = P.pt.Browser(stepped=True)
try:
    b.open("?reset&play", start=None); b.wait(1)
    for n, kind, text in (("ah1", "speech", "Ah..."), ("ah2", "speech", "Ah... ah..."), ("achoo", "shout", "ACHOO!")):
        d = b.eval(f"""(() => {{ const s = {P.S}; const k = s.popups.texture('{kind}', [{{ text: '{text}', bold: {'true' if kind == 'shout' else 'false'} }}]);
            const i = s.textures.get(k).getSourceImage(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; c.getContext('2d').drawImage(i, 0, 0); return c.toDataURL(); }})()""")
        (HERE / f"pops/{n}.png").write_bytes(base64.b64decode(d.split(",")[1])); print(n, len(d))
finally:
    b.close()
