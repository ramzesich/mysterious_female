"""Serves the game locally with browser caching turned off, so a reload always picks up the latest
map, scripts and sprites (plain `python -m http.server` lets Chrome keep stale copies).

    python tools/serve.py [port]      (default 8000), then open http://localhost:8000
"""

import functools
import http.server
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class NoCache(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_POST(self):
        """The placement editor's Save (src/editor.js, `?edit`; the user, 2026-12-01): its placements and drawings into
        docs/editor/<stamp>/, nothing else. And the desk and the bed's arrangement (tools/arrange.html; the user,
        2026-12-02): assets/ship/<desk|bed>/arrangement.json (the game's data) and assets/source/closeups/<desk|bed>/
        arrangement.png (the picture, for the record), nothing else. Any other POST is refused."""
        if self.path == "/arrange/save":
            self.arrange_save()
            return
        if self.path != "/editor/save":
            self.send_error(404)
            return
        import base64
        import json
        import time
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        out = ROOT / "docs" / "editor" / time.strftime("%Y-%m-%d-%H%M%S")
        out.mkdir(parents=True, exist_ok=True)
        (out / "placements.json").write_text(json.dumps(body["placements"], indent=1), encoding="utf8")
        for name, data in body.get("pngs", {}).items():
            (out / Path(name).name).write_bytes(base64.b64decode(data.split(",", 1)[1]))
        msg = f"saved to docs/editor/{out.name}/ ({len(body['placements']['items'])} items)".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(msg)))
        self.end_headers()
        self.wfile.write(msg)

    def arrange_save(self):
        import base64
        import json
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        arr = body["arrangement"]
        if arr.get("scene") not in ("desk", "bed"):
            self.send_error(400, "scene must be desk or bed")
            return
        (ROOT / "assets" / "ship" / arr["scene"] / "arrangement.json").write_text(json.dumps(arr, indent=1), encoding="utf8")
        (ROOT / "assets" / "source" / "closeups" / arr["scene"] / "arrangement.png").write_bytes(base64.b64decode(body["png"].split(",", 1)[1]))
        msg = f"Saved: assets/ship/{arr['scene']}/arrangement.json (the game's) and its picture ({arr['saved']})".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(msg)))
        self.end_headers()
        self.wfile.write(msg)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    handler = functools.partial(NoCache, directory=str(ROOT))
    with http.server.ThreadingHTTPServer(("", port), handler) as httpd:
        print(f"serving {ROOT.name} at http://localhost:{port} (no caching); Ctrl+C to stop", flush=True)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
