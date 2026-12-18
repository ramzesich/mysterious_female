"""Headless playtest driver: serves the game, opens it in headless Chrome, drives it with real key
events over the DevTools protocol, and reports state, console errors and screenshots.

    python tools/playtest.py [scenario ...]      (no arguments runs them all)
    python tools/playtest.py --real [scenario ...]   (in real time, as before: for comparing)
    python tools/playtest.py -j 6 [scenario ...]     (a process and a browser for each, six at a time)
    python tools/playtest.py --failed                (those that failed in the last run)
    python tools/playtest.py --times                 (every scenario's last time, slowest first)
    python tools/playtest.py --seed 7 region8        (the random draws from another seed; 1 by default)

The stepped clock (docs/plan-fast-tests.md): once a page has loaded, the test stops the game's own
loop and owns its clock (`takeover`): a wait of two seconds is 120 frames of a sixtieth of a second
stepped undrawn (`Browser.advance`), a few milliseconds; a frame is drawn only for a screenshot.
Every wait in the scenarios is `wait(seconds)` and every deadline `now()`, which go to that clock,
or to real time under `--real` and for the scenarios pinned to it (`REAL_TIME`: the sound runs on
the audio context's own clock, and `boot` proves the game's own loop still runs). Tools that use
`Browser` themselves (check_overlaps, shoot_people, render_ship, check_sound) run in real time
unless they ask for `Browser(stepped=True)`.

Screenshots go to the system temp folder (printed at the end). Needs Google Chrome and the
`websocket-client` package. Nothing here ships with the game.
"""

import atexit
import base64
import concurrent.futures
import functools
import http.server
import itertools
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

import websocket

from build_ship_map import (ATRIUM, CORES, FUNNEL, POOL_OPENING, POOLS, PROMENADE, ROOF_ROW, STAGE, TILE, TRUNKS, col, exact_x,
                            floor_y, region_at, walk_y, x_of)
from ship_layout import CARD_SPOTS, CREW_DECK, DOOR_LOCKS, END_WALL_LOCKS, FLIGHT_LOCKS

ROOT = Path(__file__).resolve().parent.parent
CHROME = os.environ.get("CHROME", r"C:\Program Files\Google\Chrome\Application\chrome.exe")
OUT = Path(tempfile.gettempdir()) / "bumbusik-playtest"

KEYS = {
    "left": (37, "ArrowLeft", "ArrowLeft"), "right": (39, "ArrowRight", "ArrowRight"),
    "up": (38, "ArrowUp", "ArrowUp"), "down": (40, "ArrowDown", "ArrowDown"),
    "space": (32, "Space", " "), "d": (68, "KeyD", "d"), "f": (70, "KeyF", "f"),
    "e": (69, "KeyE", "e"), "enter": (13, "Enter", "Enter"), "o": (79, "KeyO", "o"),
    "m": (77, "KeyM", "m"), "escape": (27, "Escape", "Escape"),
}


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class Server(http.server.ThreadingHTTPServer):
    # (Python's backlog is 5: with six browsers loading at once one of the game's files was refused,
    # a sheet's data never came, and the boot stopped. Chrome asks for many at a time.)
    request_queue_size = 128
    daemon_threads = True


# The page's side of the stepped clock: the game's loop stopped, `Date.now` and `performance.now`
# reading the stepped time (each keeps its own offset, so the tween manager, which reads `Date.now`,
# and the rumble follow it), and `__advance(frames, draw)` stepping it a sixtieth of a second a frame,
# the cameras moved each frame as drawing would move them, the browser given its turn between frames.
TAKEOVER = """(() => { const g = window.__game;
    if (window.__advance) return window.__t;
    g.loop.stop();
    window.__t = g.loop.now || performance.now();
    const d0 = Date.now() - window.__t;
    Date.now = () => Math.round(window.__t + d0);
    performance.now = () => window.__t;
    // (Between two frames the browser has its turn, as it has between two of the real loop's: the
    // game's scenes await their waits and tweens, and a promise's continuation runs only then. A
    // message on a channel is a turn with no delay of its own, after every pending continuation.)
    const mc = new MessageChannel();
    let turned = null;
    mc.port1.onmessage = () => turned();
    const turn = () => new Promise(r => { turned = r; mc.port2.postMessage(0); });
    window.__advance = async (frames, draw) => {
        for (let i = 0; i < frames; i++) {
            window.__t += 1000 / 60;
            // (The loop's own figures as the real loop keeps them: the cake's sway reads its delta.)
            const L = g.loop;
            L.time = L.now = window.__t;
            L.delta = L.rawDelta = 1000 / 60;
            L.frame++;
            if (draw) g.step(window.__t, 1000 / 60);
            else {
                g.headlessStep(window.__t, 1000 / 60);
                // (Undrawn, the cameras are still moved as drawing moves them: a camera follows her
                // and updates its view in its preRender, and the game reads that view.)
                for (const sc of g.scene.getScenes(true)) for (const c of sc.cameras.cameras) c.preRender();
            }
            await turn();
        }
        return window.__t;
    };
    return window.__t; })()"""
FRAME = 1 / 60
SEED = [1]      # the random draws' seed (`--seed N`)


class Browser:
    current = None      # the one browser of this process, for `wait()` and `now()`

    def __init__(self, stepped=False, closeups=False, hints=False):
        # (Stepped: each page, once loaded, is taken over, `takeover()`. `closeups`: a thing she gets is
        # shown close and waits for a key, `world.closeup`; off unless that is what is checked.)
        self.stepped = stepped
        self.taken = False
        self.clock = 0.0
        Browser.current = self
        self.http_port = free_port()
        handler = functools.partial(Quiet, directory=str(ROOT))
        self.httpd = Server(("127.0.0.1", self.http_port), handler)
        self.httpd.handle_error = lambda *a, **k: None      # Chrome dropping a connection is no news
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

        self.debug_port = free_port()
        self.profile = tempfile.mkdtemp(prefix="bumbusik-chrome-")
        # (A script stopped by a timeout or an error does not take its browser with it otherwise:
        # five were found still running, 2026-11-18.)
        self.closed = False
        atexit.register(self.close)
        self.proc = subprocess.Popen([
            CHROME, "--headless=new", f"--remote-debugging-port={self.debug_port}",
            f"--user-data-dir={self.profile}", "--window-size=960,540", "--no-first-run",
            # (Muted: the user heard every test run through their speakers, 2026-11-14: "please test
            # with sound off". The game's sound still runs and is checked; nothing comes out.)
            "--autoplay-policy=no-user-gesture-required", "--enable-unsafe-swiftshader", "--mute-audio", "about:blank",
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        for _ in range(50):
            try:
                targets = json.load(urllib.request.urlopen(f"http://127.0.0.1:{self.debug_port}/json"))
                page = next(t for t in targets if t["type"] == "page")
                break
            except Exception:
                time.sleep(0.2)
        self.ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=30)
        self.msg_id = 0
        self.errors = []
        self.send("Runtime.enable")
        self.send("Page.enable")
        # (The game's random draws from one seed, so that a failing run can be played again exactly:
        # `--seed`, docs/plan-fast-tests.md §3.6. Installed before the page's own scripts.)
        self.send("Page.addScriptToEvaluateOnNewDocument", source=f"""(() => {{ let a = {SEED[0]} >>> 0;
            Math.random = () => {{ a = (a + 0x6D2B79F5) >>> 0; let t = a;
                t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
                return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }}; }})();""")
        if not closeups:
            self.send("Page.addScriptToEvaluateOnNewDocument", source="window.__skipCloseups = true;")
        # (A hint's plate, which holds her until Esc or B, `world.hint`: skipped, each hint still waiting for its moment and
        # written to `world.hintLog` then, `hints_shown()`; the `intro` scenario turns the plate on and checks it.)
        if not hints:
            self.send("Page.addScriptToEvaluateOnNewDocument", source="window.__skipHints = true;")
        # (Her 2 s of blinking after a respawn, off in the tests, which meet one hazard after another: `checkpoints` turns
        # it on and checks it, 2026-11-30.)
        self.send("Page.addScriptToEvaluateOnNewDocument", source="window.__noRespawnGrace = true;")

    def send(self, method, **params):
        self.msg_id += 1
        my_id = self.msg_id
        self.ws.send(json.dumps({"id": my_id, "method": method, "params": params}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("method") == "Runtime.exceptionThrown":
                d = msg["params"]["exceptionDetails"]
                self.errors.append(d.get("exception", {}).get("description") or d.get("text"))
            elif msg.get("method") == "Runtime.consoleAPICalled" and msg["params"]["type"] in ("error", "warning"):
                self.errors.append(" ".join(str(a.get("value", a.get("description", ""))) for a in msg["params"]["args"]))
            if msg.get("id") == my_id:
                return msg.get("result", {})

    def open(self, query="", start="gangway"):
        """Opens the game. A scenario that goes straight into play begins where the game began when
        most of them were written: in the gangway lobby on deck 4, its crew door's checkpoint lit
        (`start`). The game's own start, deck 3's crew corridor (the user, 2026-11-14), is
        `start=None`: the `boot` and `deck3` scenarios. (A scenario that picks up a tangerine on its
        way and then checks a gull's swoop (20 to 22) empties her pocket first: with one on her, the
        gull takes it instead of its gag.)"""
        old = bool(start) and "play" in query and "at=" not in query
        if old:
            query += f"&at={start}"
        # (The game as she will get it, whatever `DEV_FRESH` in src/config.js says: its save kept
        # between loads, which some scenarios use.)
        if "real" not in query:
            query += ("&" if "?" in query else "?") + "real"
        # (A new page runs in real time until it is there: loading is the browser's own work.)
        self.taken = False
        before = len(self.errors)
        for attempt in (1, 2):
            self.send("Page.navigate", url=f"http://127.0.0.1:{self.http_port}/index.html{query}")
            time.sleep(0.3)
            # (The welcome screen and the intro are the ship scene's own: it is there whatever the link.)
            try:
                self.wait_for("window.__ship && window.__ship.player && window.__ship.soundscape", timeout=15)
                break
            except TimeoutError:
                # (Once more: a file refused under load is not the game's fault; the game's own fails
                # again, and its errors stay in `errors`.)
                if attempt == 2:
                    raise
                print("  (the page did not come up; loaded again. Its errors:", "; ".join(e.splitlines()[0] for e in self.errors[before:]) + ")")
                del self.errors[before:]
        if self.stepped:
            self.takeover()
        self.wait(0.5)
        if old:
            self.eval("window.__ship.reachCheckpoint('cp_gangway')")

    def eval(self, expr, settle=False):
        """`settle`: the expression is a promise, and its value is what it settles to."""
        res = self.send("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=settle)
        if "exceptionDetails" in res:
            raise RuntimeError(res["exceptionDetails"].get("exception", {}).get("description"))
        return res.get("result", {}).get("value")

    def wait_for(self, expr, timeout=10):
        end = self.now() + timeout
        while self.now() < end:
            try:
                if self.eval(f"!!({expr})"):
                    return
            except RuntimeError:
                pass
            self.wait(0.1)
        raise TimeoutError(f"timed out waiting for: {expr}  errors: {self.errors}")

    # --- The clock: stepped once the page is taken over, real before and under `--real` ----------

    def takeover(self):
        """Stops the game's own loop and owns its clock (docs/plan-fast-tests.md §3.1), and sows
        Phaser's own random draws from the seed."""
        self.eval(TAKEOVER)
        self.eval(f"Phaser.Math.RND.sow(['{SEED[0]}'])")
        self.taken = True

    def advance(self, seconds, draw=False):
        """Steps the game `seconds` of its time, a sixtieth of a second a frame (at least one),
        undrawn unless `draw`."""
        n = max(1, round(seconds * 60))
        self.eval(f"window.__advance({n}, {str(draw).lower()})", settle=True)
        self.clock += n * FRAME

    def wait(self, seconds):
        if self.taken:
            self.advance(seconds)
        else:
            time.sleep(seconds)

    def now(self):
        return self.clock if self.taken else time.time()

    def key(self, name, down):
        code, code_name, key = KEYS[name]
        self.send("Input.dispatchKeyEvent", type="rawKeyDown" if down else "keyUp",
                  windowsVirtualKeyCode=code, nativeVirtualKeyCode=code, code=code_name, key=key)

    def hold(self, names, seconds):
        names = [names] if isinstance(names, str) else names
        for n in names:
            self.key(n, True)
        self.wait(seconds)
        for n in names:
            self.key(n, False)

    def tap(self, name, seconds=0.08):
        self.hold(name, seconds)

    # --- A fake Xbox controller (headless Chrome has none) -----------------------------------
    # Installed before the page's own scripts: `navigator.getGamepads()` returns it, and Phaser
    # polls that every frame, as it does a real one. Buttons by name, in the standard layout.
    PAD = {"A": 0, "B": 1, "X": 2, "Y": 3, "LB": 4, "RB": 5, "LT": 6, "RT": 7, "VIEW": 8, "MENU": 9,
           "LS": 10, "RS": 11, "UP": 12, "DOWN": 13, "LEFT": 14, "RIGHT": 15}

    def fake_pad(self, on=True, index=0):
        if not on:
            if getattr(self, "pad_script", None):
                self.send("Page.removeScriptToEvaluateOnNewDocument", identifier=self.pad_script)
                self.pad_script = None
            return
        self.pad_script = self.send("Page.addScriptToEvaluateOnNewDocument", source=f"""
            window.__pad = {{ id: 'Xbox Wireless Controller (STANDARD GAMEPAD)', index: {index},
                connected: true, mapping: 'standard', axes: [0, 0, 0, 0],
                buttons: Array.from({{ length: 17 }}, () => ({{ pressed: false, touched: false, value: 0 }})),
                get timestamp() {{ return performance.now(); }},
                vibrationActuator: {{ type: 'dual-rumble', playEffect(type, p) {{
                    window.__rumbles.push([type, p.duration, p.strongMagnitude, p.weakMagnitude]);
                    return Promise.resolve('complete'); }} }} }};
            window.__rumbles = [];
            navigator.getGamepads = () => {{ const a = [null, null, null, null]; a[window.__pad.index] = window.__pad; return a; }};
        """)["identifier"]

    def pad(self, name, down):
        self.eval(f"(b => {{ b.pressed = {str(down).lower()}; b.touched = b.pressed; b.value = b.pressed ? 1 : 0; }})"
                  f"(window.__pad.buttons[{self.PAD[name]}])")

    def pad_tap(self, name, seconds=0.1):
        self.pad(name, True)
        self.wait(seconds)
        self.pad(name, False)
        self.wait(0.05)

    def stick(self, x, y):
        self.eval(f"window.__pad.axes[0] = {x}; window.__pad.axes[1] = {y};")

    def controls(self):
        return self.eval("window.__ship.controls.state")

    def state(self):
        return self.eval("""(() => { const s = window.__ship, p = s.player;
            return { mode: s.mode, x: Math.round(p.x), y: Math.round(p.y), tangerines: s.save.tangerines,
                     lunging: s.isLunging(), safe: s.isSafe(), activated: s.save.activated.slice() }; })()""")

    def teleport(self, x, y, route="inside"):
        self.eval(f"window.__ship.spawnAt({{x: {x}, y: {y}, route: '{route}'}})")
        self.wait(0.3)

    def shot(self, name):
        OUT.mkdir(exist_ok=True)
        if self.taken:
            # (Stepped, nothing is drawn until a picture is wanted: one frame, drawn.)
            self.advance(FRAME, draw=True)
        data = self.send("Page.captureScreenshot", format="png")["data"]
        path = OUT / f"{name}.png"
        path.write_bytes(base64.b64decode(data))
        return path

    def close_up(self, name, x, y, w=240, h=120, zoom=4, deck=None):
        """A close look at a spot (`name`-z.png): the camera on (x, y), the middle w x h game px of
        the view enlarged `zoom` times, hard-edged. `deck`: cut that deck open though she is not on
        it. What every placed person and thing is checked in (CLAUDE.md, "Looking closely")."""
        from PIL import Image
        cut = "null" if deck is None else str(deck)
        self.eval(f"(() => {{ const s = window.__ship, c = s.cameras.main; s.viewOverride = {cut}; c.stopFollow(); c.centerOn({x}, {y}); }})()")
        self.wait(0.8 if deck is not None else 0.4)
        img = Image.open(self.shot(name))
        # (The canvas is fitted into the window, smaller than it: a game px is its width / 480 on
        # the screenshot, about 1.7 px, and its middle is the canvas's, not the window's.)
        r = self.eval("(r => [r.left, r.top, r.width, r.height, window.innerWidth])(document.querySelector('canvas').getBoundingClientRect())")
        s = img.width / r[4]
        k = r[2] * s / 480
        mx, my = (r[0] + r[2] / 2) * s, (r[1] + r[3] / 2) * s
        out = OUT / f"{name}-z.png"
        img.crop((int(mx - w / 2 * k), int(my - h / 2 * k), int(mx + w / 2 * k), int(my + h / 2 * k)))            .resize((w * zoom, h * zoom), Image.NEAREST).save(out)
        self.eval("(() => { const s = window.__ship; s.viewOverride = null; s.followHer(); })()")
        return out

    def close(self):
        if self.closed:
            return
        self.closed = True
        try:
            self.ws.close()
        except Exception:
            pass
        finally:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proc.kill()
            self.httpd.shutdown()
            shutil.rmtree(self.profile, ignore_errors=True)


def wait(seconds):
    """A wait in a scenario: game time stepped, or real time (`--real`, `REAL_TIME`)."""
    if Browser.current:
        Browser.current.wait(seconds)
    else:
        time.sleep(seconds)


def now():
    """The clock a scenario's deadlines are read on (seconds): the stepped clock, or real time."""
    return Browser.current.now() if Browser.current else time.time()


# --- Scenarios -----------------------------------------------------------------------------------
# Positions come from the map builder (tools/build_ship_map.py), in metres from the bow.

D4, D5, D6, D7, D8, D9, D10, D11, D12 = (floor_y(d) for d in (4, 5, 6, 7, 8, 9, 10, 11, 12))
D3 = floor_y(3)
SPAWN_X = exact_x(CREW_DECK["cabin"])       # the start: her crew cabin's door on deck 3
CORE_L = col(CORES["forward"][0]) * TILE + 4 * TILE       # forward core: the 4-5 flight's foot
LADDER_X = (col(FUNNEL[0]) - 3) * TILE + TILE // 2        # the funnel ladder, deck 12 to the roof
ROOF_Y = ROOF_ROW * TILE


def check(cond, label, detail=""):
    print(("  ok    " if cond else "  FAIL  ") + label + (f"  ({detail})" if detail else ""))
    return cond


def scenario_boot(b):
    # (Straight into the game: the welcome screen and the intro have their own scenario, `intro`.)
    b.open("?reset&play", start=None)
    wait(0.5)
    s = b.state()
    b.shot("spawn")
    # (A sheet wider or taller than a texture may be is drawn as a black box, and nothing else
    # fails: her own sheet did, at 17,472 px, with every test passing. 8,192 is safe everywhere.)
    big = b.eval("""Object.values(window.__ship.textures.list).flatMap(t => t.source.map(s => [t.key, s.width, s.height]))
        .filter(([k, w, h]) => w > 8192 || h > 8192)""")
    check(not big, "no texture is larger than 8192 px a side", big)
    # (The people's sheet is laid together from its parts, `peopleSheet` in BootScene: a part given another's size drew
    # every frame in it as nothing, and every scenario passed with the scooter granny invisible, 2026-12-12. Each part
    # at its own picture's size, and each person's last frame inside the part it is cut from.)
    parts = b.eval("""(() => { const t = window.__ship.textures.get('people'), m = window.__ship.cache.json.get('people-meta');
        const last = Math.max(...Object.values(m.people).flatMap(p => [p.stand, ...Object.values(p.anims).flat()]));
        const f = t.get(last);
        return { sizes: t.source.map(s => [s.width, s.height, s.image.width, s.image.height]), parts: m.sheets.length,
                 last, inside: !!f && f.source === t.source[f.sourceIndex] && f.cutY + f.height <= f.source.height }; })()""")
    check(parts["parts"] == len(parts["sizes"]) and all(w == iw and h == ih for w, h, iw, ih in parts["sizes"]) and parts["inside"],
          "the people's sheet: every part at its own size, the last frame drawn from its own part", parts)
    ok = (not big) and check(s["mode"] == "play" and s["y"] == D3 and abs(s["x"] - SPAWN_X) < 4,
                 "spawns standing on deck 3 at her crew cabin's door", s)
    # The side is painted (step 11): its tiles are many different ones, and each of them that is
    # cut away with its deck is known to the game as one that is.
    kinds = b.eval("""(s => { const ids = new Set(); s.exteriorLayer.forEachTile(t => { if (t.index > 0) ids.add(t.index); });
        return [ids.size, s.cutIds.size, s.map.tilesets[0].total]; })(window.__ship)""")
    ok &= check(kinds[0] > 300 and kinds[1] > 100 and kinds[2] >= kinds[0], "the ship's side is painted: its tiles are of many kinds", kinds)
    # From outside (O), what stands inside a deck in front of her is behind the closed side.
    b.tap("o")
    wait(0.8)
    fronts = b.eval("(s => [!!s.overview, (s.insideFronts || []).length, (s.insideFronts || []).filter(f => f.item.alpha > 0.01).length])(window.__ship)")
    b.shot("outside-view")
    ok &= check(fronts[0] and fronts[1] >= 2 and fronts[2] == 0, "in the outside view nothing inside shows through the closed side", fronts)
    b.tap("o")
    wait(0.5)
    ok &= check(not b.eval("!!window.__ship.overview") and b.state()["mode"] == "play", "and O again is back in the game")
    return ok


def scenario_deck3(b):
    """The start (the user, 2026-11-14): deck 3's crew corridor, her cabin behind the door marked
    Crew, the service ladder up to deck 4. Nothing says what to do."""
    S = "window.__ship"
    a, z = (exact_x(m) for m in CREW_DECK["span"])
    ladder = x_of(CREW_DECK["ladder"])
    b.open("?reset&play", start=None)
    wait(0.8)
    s = b.state()
    ok = check(s["mode"] == "play" and s["y"] == D3 and abs(s["x"] - SPAWN_X) < 4, "the game starts on deck 3 at her cabin's door", s)
    ok &= check(s["activated"] == ["cp_crew"], "that door is the first checkpoint, lit from the start", s["activated"])
    ok &= check(b.eval(f"{S}.viewDeck") == 3 and b.eval(f"{S}.shellAlpha[3]") < 0.05, "the corridor's side is cut open round her")
    ok &= check(1 in save_list(b, "regions"), "deck 3 is region 1's", save_list(b, "regions"))
    ok &= check(not alert(b), "nothing pops up to say what to do", alert(b))
    b.shot("deck3-start")
    # Her cabin: in with E, out with E.
    b.tap("e")
    wait(1.0)
    ok &= check(route(b) == "crewcabin", "E at the door marked Crew: her cabin", route(b))
    b.shot("deck3-cabin")
    # The bowl on her desk (the user, 2026-11-15): its three tangerines are real, hers to take.
    bowl = b.eval(f"{S}.tangerines.filter(t => t.id.startsWith('tan_3_bowl') && t.sprite.visible && t.route === 'crewcabin').map(t => ({{ id: t.id, x: t.sprite.x }}))")
    ok &= check(len(bowl) == 3, "three tangerines in the bowl on her desk", bowl)
    door = b.state()["x"]
    bx = sum(e["x"] for e in bowl) / max(1, len(bowl))
    way = "right" if bx > door else "left"
    hold_until(b, way, lambda s: abs(s["x"] - bx) < 3, 6)
    wait(0.3)
    s = b.state()
    ok &= check(s["tangerines"] == 3 and all(e["id"] in save_list(b, "collected") for e in bowl), "walked to them: all three taken, the count 3", s)
    b.shot("deck3-bowl-empty")
    hold_until(b, "left" if way == "right" else "right", lambda s: abs(s["x"] - door) < 4, 6)
    b.tap("e")
    wait(1.0)
    s = b.state()
    ok &= check(route(b) == "inside" and s["y"] == D3 and s["mode"] == "play", "and E at its door again: back in the corridor", s)
    # The Medical Center (plan-the-rest §7j): in with E; its desk's bell; out with E.
    b.teleport(exact_x(CREW_DECK["medical"]), D3)
    b.tap("e")
    wait(1.0)
    ok &= check(route(b) == "medical" and b.eval(f"(a => a[0] <= a[1])([{S}.world.rooms.medical.room.x + {S}.world.rooms.medical.room.width, {S}.world.rooms.crewcabin.room.x])"),
                "E at the Medical Center's door: the room, which ends where her cabin begins", route(b))
    chimes = lambda: b.eval("window.__sfx.counts.secret || 0")
    c0 = chimes()
    bell = b.eval(f"(t => t.items[0].x)({S}.world.things.find(t => t.id === 'sec_bell'))")
    hold_until(b, "right", lambda s: s["x"] >= bell - 14, 6)
    wait(0.3)
    b.tap("e")
    rung = wait_js(b, f"{S}.world.things.find(t => t.id === 'sec_bell').items[0].frame.name === 'desk-bell-down'", 2)
    ok &= check(rung and b.state()["mode"] == "scripted", "E at its desk: her hand down on the bell")
    ok &= check(wait_js(b, f"{S}.mode === 'play' && {S}.player.anims.currentAnim?.key === 'her-shrug'", 5), "nobody comes: she looks round and shrugs, free")
    ok &= check("sec_bell" in save_list(b, "seen") and chimes() == c0 + 1, "a secret: the chime as she shrugs, recorded", (save_list(b, "seen"), chimes() - c0))
    wait(1.2)
    b.tap("e")
    wait(1.2)
    b.hold("left", 0.15)
    ok &= check(b.state()["mode"] == "play", "a key after the ring cuts it short", b.state())
    # Its eye chart: her back to us, her hand at the back of her head, then her shrug.
    chart = b.eval(f"(t => t.x)({S}.world.things.find(t => t.id === 'sec_eye_chart'))")
    hold_until(b, "right", lambda s: s["x"] >= chart - 10, 6)
    wait(0.3)
    b.tap("e")
    scratch = "s.cache.json.get('her-meta').anims['head-scratch'].includes(Number(s.player.frame.name))"
    ok &= check(wait_js(b, f"(s => s.mode === 'scripted' && s.player.texture.key === 'her' && {scratch})({S})", 3), "E at its eye chart: she looks at it, her hand at the back of her head", (chart, b.state(), b.eval(f"[{S}.player.texture.key, {S}.player.frame.name]")))
    ok &= check(wait_js(b, f"{S}.mode === 'play' && {S}.player.anims.currentAnim?.key === 'her-shrug'", 5), "then turns to us and shrugs, free")
    ok &= check("sec_eye_chart" in save_list(b, "seen") and chimes() == c0 + 2, "a secret: the chime as she shrugs, recorded", (save_list(b, "seen"), chimes() - c0))
    wait(1.2)
    # Its scale: up onto it, the needle round from its rest (further with more tangerines), her lean in, down again.
    scale = b.eval(f"(t => t.x)({S}.world.things.find(t => t.id === 'sec_scale'))")
    needle = f"{S}.world.story.swing.at"
    hold_until(b, "left", lambda s: s["x"] <= scale + 14, 8)
    wait(0.5)
    held = b.state()["tangerines"]
    rest, marks = b.eval(needle), []
    for n in (0, 20):
        b.eval(f"{S}.save.tangerines = {n}")
        b.tap("e")
        on = wait_js(b, f"{S}.world.story.onScale", 4)
        read = wait_js(b, f"{S}.cache.json.get('her-meta').anims['lean-read'].includes(Number({S}.player.frame.name)) && Math.abs({S}.world.story.swing.v) < 12", 4)
        marks.append((on and read, b.state()["y"] - D3, b.eval(needle)))
        wait_js(b, f"{S}.mode === 'play'", 5)
        wait(1.5)
    b.eval(f"{S}.save.tangerines = {held}")
    ok &= check(all(m[0] and m[1] == -4 for m in marks) and abs(rest + 135) < 1 and abs(b.eval(needle) + 135) < 3 and rest < marks[0][2] < marks[1][2],
                "E at its scale: up onto it, the needle round, further with more tangerines, and back as she steps down", (rest, marks))
    ok &= check(b.state()["y"] == D3 and route(b) == "medical", "and she is on the floor again, clear of the door", b.state())
    ok &= check("sec_scale" in save_list(b, "seen") and chimes() == c0 + 3, "a secret: the chime as she is down again, once for two goes", (save_list(b, "seen"), chimes() - c0))
    medical = b.eval(f"{S}.world.rooms.medical.door")
    hold_until(b, "right", lambda s: s["x"] >= medical - 6, 6)
    b.tap("e")
    wait(1.0)
    ok &= check(route(b) == "inside" and b.state()["y"] == D3, "and E at its door again: back in the corridor", b.state())
    # A bulkhead at each end; no stairs and no lift come down here.
    b.hold("left", 5.0)
    s = b.state()
    ok &= check(a + 16 <= s["x"] < a + 40 and s["y"] == D3, "the forward bulkhead stops her", (s["x"], a))
    b.shot("deck3-forward")
    hold_until(b, "right", lambda s: s["x"] >= ladder + 60, 12)
    b.hold("right", 1.2)
    s = b.state()
    ok &= check(z - 40 < s["x"] <= z - 16 and s["y"] == D3, "and the aft one", (s["x"], z))
    b.shot("deck3-aft")
    ok &= check(b.eval(f"{S}.lifts.every(l => l.floors.every(f => f.deck >= 4))"), "no lift comes down to deck 3")
    # The way up: the service ladder behind its door.
    b.teleport(ladder, D3)
    b.tap("e")
    wait(0.4)
    b.hold("up", 0.3)
    ok &= check(b.state()["mode"] == "trunk", "E at the ladder's door, then up: she is on the ladder", b.state())
    hold_until(b, "up", lambda s: s["y"] <= D4, 6)
    b.hold("left", 0.5)
    wait(0.9)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["y"] == D4, "up the ladder and out of its door on deck 4", s)
    ok &= check(b.eval(f"{S}.shellAlpha[3]") > 0.95 and b.eval(f"{S}.shellAlpha[4]") < 0.05, "deck 3 is closed again under her, deck 4 open")
    b.shot("deck3-up-on-4")
    return ok


def scenario_intro(b):
    """The welcome screen, the start sequence and the intro (docs/intro.md, src/intro.js): the
    menu and its two buttons, the camera's way from the sun to her cabin's door, her coming out
    a few steps to the left, the game handed over, and its one hint the first time she walks past
    her door; her cabin's mirror; the short one for a game
    under way; Esc; `?play` past it all."""
    S, I = "window.__ship", "window.__ship.intro"
    menu = f"[{I}.titleText, ...{I}.buttons.map(q => q.text)]"
    b.open("?reset", start=None)
    b.eval("window.__skipHints = false")        # (this once: the hints' plate, `world.hint`)
    ok = check(b.eval(f"{I}.stage") == "welcome" and b.eval(f"{I}.full"), "a new game opens on the welcome screen", b.eval(f"{I}.stage"))
    ok &= check(b.eval(menu) == ["BUMBUSIK", "PLAY", "LANGUAGE"], "the game's name and two buttons, PLAY and LANGUAGE", b.eval(menu))
    drawn = b.eval(f"[{I}.title, ...{I}.buttons.map(q => q.label)].map(o => o.texture.key + ':' + (o.width > 20))")
    ok &= check(drawn == ["menu-title:true", "menu-play:true", "menu-language:true"] and b.eval(f"{I}.buttons[0].plate.frame.name") == "plate",
                "in the menu's own lettering, on its plates", drawn)
    ok &= check(b.eval(f"!{S}.uiCam.visible && !{S}.player.visible && {S}.mode") == "scripted", "no HUD, no player, no controls yet")
    ok &= check(b.eval(f"!!{I}.blur && {I}.shade.alpha > 0.2"), "the sky behind is dimmed and out of focus")
    sun = b.eval(f"(c => [Math.abs(c.midPoint.x - {I}.sunX) < 30, Math.abs(c.midPoint.y - {I}.sunY) < 30])({S}.cameras.main)")
    ok &= check(sun == [True, True], "the sun is in the middle of the screen", sun)
    b.shot("intro-welcome")
    b.hold("right", 0.5)
    ok &= check(b.eval(f"{I}.stage") == "welcome" and b.eval(f"{I}.T") == 0, "the movement keys start nothing")
    b.tap("down")
    b.tap("enter")
    wait(0.2)
    ok &= check(b.eval(menu) == ["БУМБУСІК", "ГРАТИ", "МОВА"], "LANGUAGE switches to Ukrainian", b.eval(menu))
    b.shot("intro-welcome-uk")
    b.tap("enter")
    wait(0.2)
    ok &= check(b.eval(menu)[1:] == ["PLAY", "LANGUAGE"] and b.eval("window.__lang.language()") == "en", "and back to English", b.eval(menu))
    b.tap("up")
    b.tap("enter")
    wait(1.2)
    ok &= check(b.eval(f"{I}.stage") == "running" and b.eval(f"{I}.T") > 0.8, "PLAY starts the sequence")
    ok &= check(b.eval(f"{I}.title.alpha") == 0 and b.eval(f"{I}.shade.alpha") < 0.36, "the menu is gone, the shade lifting", b.eval(f"{I}.shade.alpha"))
    wait(1.6)
    ok &= check(b.eval(f"!{I}.blur && {I}.shade.alpha === 0"), "the sky is in focus and at its full brightness")

    def at(part, k=0.5):
        b.eval(f"{I}.seek('{part}', {k})")
        wait(0.5)
        return b.eval(f"(c => ({{ x: c.midPoint.x, y: c.midPoint.y, z: c.zoom }}))({S}.cameras.main)")

    sky, sea = at("sky"), at("sea")
    ok &= check(sea["y"] > sky["y"] + 2000 and abs(sea["x"] - sky["x"]) < 20, "the camera moves down to the sea", (sky, sea))
    water = b.eval(f"(c => ({S}.waterY - c.worldView.y) / c.worldView.height)({S}.cameras.main)")
    ok &= check(0.55 < water < 0.9, "the horizon and the sea are in the picture", water)
    b.shot("intro-sea")
    still = f"[...{S}.backdrop.layers.map(l => l.s.tilePositionX), {S}.backdrop.clouds.tilePositionX, ...{I}.clouds.map(c => c.x), {I}.sun.x]"
    before = b.eval(still)
    wait(1.2)
    ok &= check(b.eval(still) == before, "the islands, the clouds and the sun hold still together: nothing drifts past the sun")
    ship = at("ship")
    ok &= check(ship["x"] > sea["x"] + 8000 and abs(ship["y"] - sea["y"]) < 20, "then right, to the ship", (sea, ship))
    whole = b.eval(f"(v => v.x < {S}.hullMinX && v.right > {S}.hullMaxX)({S}.cameras.main.worldView)")
    ok &= check(whole and b.eval(f"{S}.fromAfar && {S}.shellAlpha['3']") == 1 and b.eval(f"{S}.deckDim.shown") == 0,
                "the whole ship is in view, every deck closed, nothing dimmed")
    t_sea, t_right = b.eval(f"{I}.parts.find(q => q.name === 'sea').len"), b.eval(f"{I}.parts.find(q => q.name === 'right').from")
    ok &= check(t_sea <= 0.6, "the camera goes right soon after the sea has come into view", (t_sea, t_right))
    at("dive", 0.86)         # (its side is opening while the zoom goes from 1.6 to 1.99)
    mid = b.eval(f"[{S}.shellAlpha['3'], {S}.deckDim.shown]")
    ok &= check(0 < mid[0] < 1 and abs((1 - mid[0]) - mid[1]) < 0.25, "the dark round deck 3 comes on as its side opens", mid)
    b.shot("intro-ship")
    corridor = at("corridor")
    ok &= check(abs(corridor["z"] - 2) < 0.01 and abs(corridor["x"] - SPAWN_X) < 2 and abs(corridor["y"] - (D3 - 41.5)) < 1
                and b.eval(f"{S}.shellAlpha['3']") == 0 and b.eval(f"{S}.deckDim.shown") == 1,
                "the camera zooms in on deck 3 and stops at the game's scale, on her cabin's door, the ship dim round the deck",
                (corridor, b.eval(f"{S}.shellAlpha['3']"), b.eval(f"{S}.deckDim.shown")))
    door = f"{S}.world.rooms.crewcabin.outside[0].frame.name"
    ok &= check(b.eval(f"{S}.route") == "inside" and not b.eval(f"{S}.player.visible") and b.eval(door) == "door-crew",
                "the door marked CREW, shut, nobody about")
    b.shot("intro-corridor")
    at("step", 0.6)
    ok &= check(b.eval(door) == "door-crew-ajar" and not b.eval(f"{S}.player.visible"), "her door opens", b.eval(door))
    at("walk", 0.05)
    her = b.eval(f"(p => ({{ shown: p.visible && p.alpha === 1, left: p.flipX, x: p.x, leaf: !!{I}.leaf && {I}.leaf.visible && {I}.leaf.depth > p.depth }}))({S}.player)")
    ok &= check(b.eval(door) == "door-crew-ajar" and her["shown"] and her["left"] and her["leaf"] and SPAWN_X - 10 < her["x"] < SPAWN_X,
                "she walks out of it to the left, its open leaf in front of her", (b.eval(door), her))
    b.shot("intro-step")
    at("walk", 0.6)
    ok &= check(b.eval(door) == "door-crew" and not b.eval(f"{I}.leaf.visible"), "the door shuts behind her")
    her = f"(p => ({{ x: p.x, left: p.flipX, walk: {S}.cache.json.get('her-meta').anims.walk.includes(p.frame.name), stand: p.frame.name === {S}.herFrames.stand, cam: {S}.cameras.main.midPoint.x }}))({S}.player)"
    at("walk", 0.4)
    w = b.eval(her)
    ok &= check(w["left"] and w["walk"] and SPAWN_X - 56 < w["x"] < SPAWN_X - 10, "she walks a few steps to the left", w)
    at("walk", 1)
    w = b.eval(her)
    ok &= check(w["left"] and w["stand"] and abs(w["x"] - (SPAWN_X - 56)) < 1 and abs(w["cam"] - w["x"]) < 1,
                "and stops, the camera on her", w)
    clip, frames = b.eval(f"{S}.cache.json.get('her-meta').anims.badge"), set()
    for k in (0.1, 0.3, 0.5, 0.7, 0.9):
        at("badge", k)
        frames.add(b.eval(f"{S}.player.frame.name"))
    ok &= check(len(frames) >= 4 and frames <= set(clip), "she straightens her name badge", sorted(frames))
    b.shot("intro-badge")
    at("turn", 0.9)
    ok &= check(b.eval(f"{S}.player.frame.name === {S}.herFrames.stand && {S}.player.flipX"), "and turns to go, to the left")
    ok &= check(b.eval(f"{S}.cameras.cameras.length") == 4 and abs(b.eval(f"{S}.cameras.main.midPoint.y") - (D3 - 41.5)) < 1,
                "the camera has not moved since it stopped: no close-up")
    b.eval(f"{I}.seek('turn', 0.5, false)")
    b.wait_for(f"!{I}", timeout=6)
    wait(0.3)
    s = b.state()
    ok &= check(b.eval(f"{S}.mode") == "play" and b.eval(f"{S}.cameras.main.zoom") == 2, "the controls are hers", b.eval(f"{S}.mode"))
    ok &= check(b.eval(f"{S}.route") == "inside" and abs(s["x"] - (SPAWN_X - 56)) < 2 and s["y"] == D3
                and b.eval(f"{S}.player.visible && {S}.player.alpha === 1 && {S}.player.flipX"),
                "she stands in the corridor a few steps left of her door, turned to go on to the left", s)
    ok &= check(not hint_up(b), "no hint at the very hand-over (the user: not too early)", hint_up(b))
    KEYS_HINT, PAD_HINT = "← and → to move, Space to jump\nE to interact", "← and → to move, A to jump\nX to interact"
    ok &= check(wait_js(b, f"{S}.world.hintShown === {KEYS_HINT!r}", 2) and b.eval(f"{S}.mode") == "scripted"
                and b.eval(f"{S}.viewing"), "then on the plate in the middle of the screen, she held: how to move and jump, and E's line under it",
                hint_up(b))
    ok &= check(not alert(b), "nothing over her head", alert(b))
    ok &= check(b.eval(f"{S}.cameras.cameras.length") == 3 and b.eval(f"{S}.save.intro") is True, "nothing of the intro is left; it is saved as seen",
                b.eval(f"{S}.cameras.cameras.length"))
    wait(0.5)
    ok &= check(b.eval(f"{S}.uiCam.visible && {S}.uiCam.alpha === 1"), "the HUD has come up", b.eval(f"{S}.uiCam.alpha"))
    b.shot("intro-play")
    b.hold("right", 0.4)
    ok &= check(hint_up(b) and abs(b.state()["x"] - (SPAWN_X - 56)) < 2, "a direction does not close it, nor move her", b.state())
    # (In the controller's buttons when that is what she plays with: the user, 2026-11-29, X for E.)
    b.eval(f"{S}.controls.device = 'pad'")
    wait(0.1)
    ok &= check(hint_up(b) == PAD_HINT, "with the controller in use, in its buttons", hint_up(b))
    b.shot("intro-play-pad")
    b.tap("e")
    wait(0.4)
    # (A key of the keyboard makes it the one in use: the words its own again.)
    ok &= check(hint_up(b) == KEYS_HINT and b.eval(f"{S}.route") == "inside", "E does not close it, nor open anything; in the keys' words again",
                hint_up(b))
    b.tap("escape")
    wait(0.4)
    ok &= check(not hint_up(b) and b.eval(f"{S}.mode") == "play" and not b.eval(f"{S}.viewing"), "Esc closes it: she is hers", hint_up(b))
    hold_until(b, "right", lambda q: q["x"] >= SPAWN_X + 40, timeout=3)
    hold_until(b, "left", lambda q: q["x"] <= SPAWN_X - 40, timeout=3)
    wait(1)
    ok &= check(not alert(b) and not hint_up(b) and not b.eval(f"{S}.world.hintQueue.length"), "past her door and back: no hint of its own there",
                hint_up(b))

    # Her cabin: she stops in front of her mirror; E there turns her to it and she fixes her hair, once a press.
    b.eval(f"{S}.spawnAt({{ x: {SPAWN_X}, y: {D3} }})")
    wait(0.3)
    b.tap("e")
    wait(1.2)
    x0 = b.eval(f"{S}.world.rooms.crewcabin.def.x0")
    ok &= check(b.eval(f"{S}.route") == "crewcabin", "E at her door: into her cabin")
    b.eval(f"window.__hair = 0; {S}.player.on('animationstart', a => {{ if (a.key === 'her-hair') window.__hair++; }})")
    b.hold("left", 1.2)
    stop = b.state()["x"] - x0
    ok &= check(35 <= stop <= 37, "she stops in front of her mirror", stop)
    wait(3.0)
    ok &= check(b.eval("window.__hair") == 0, "standing there alone does nothing", b.eval("window.__hair"))
    b.tap("right")
    wait(0.3)
    off = b.state()["x"] - x0 - 36
    ok &= check(not b.eval(f"{S}.player.flipX") and off < 14, "turned from it, a step off", off)
    b.tap("e")
    wait(0.4)
    ok &= check(b.eval("window.__hair") == 1 and b.eval(f"{S}.player.flipX"), "E: she turns to it and fixes her hair", b.eval("window.__hair"))
    b.shot("mirror-hair")
    wait(4.0)
    ok &= check(b.eval("window.__hair") == 1, "once a press", b.eval("window.__hair"))
    b.tap("e")
    wait(0.4)
    ok &= check(b.eval("window.__hair") == 2, "and again at the next", b.eval("window.__hair"))
    wait(3.0)
    b.hold("right", 1.0)
    b.tap("e")
    wait(0.6)
    ok &= check(b.eval("window.__hair") == 2, "away from it, E does not", b.eval("window.__hair"))
    ok &= check(b.errors == [], "no errors", b.errors)

    # A game under way: the same welcome, a shorter way in, to wherever she is.
    b.eval(f"""(s => {{ const c = s.checkpoints.find(c => c.id === 'cp_gangway'); s.progress.openAll = true; s.spawnAt(c); }})({S})""")
    wait(0.6)
    b.wait_for(f"{S}.save.lastCheckpoint === 'cp_gangway'", timeout=4)
    b.open("", start=None)
    ok &= check(b.eval(f"{I}.stage") == "welcome" and b.eval(f"{I}.full") is False, "a game under way: the welcome screen, and the short way in")
    b.tap("enter")
    wait(0.5)
    b.eval(f"{I}.seek('near', 0.5, false)")
    b.wait_for(f"!{I}", timeout=8)
    wait(1.0)
    s = b.state()
    ok &= check(b.eval(f"{S}.mode") == "play" and abs(s["y"] - D4) < 2 and b.eval(f"{S}.shellAlpha['4']") == 0,
                "it ends where she was: the gangway lobby, deck 4 open", s)
    b.shot("intro-back")
    # Esc ends it at once.
    b.open("", start=None)
    b.tap("enter")
    wait(0.6)
    b.tap("escape")
    wait(1.0)
    ok &= check(b.eval(f"!{I} && {S}.mode") == "play" and b.eval(f"{S}.uiCam.visible"), "Esc ends the intro at once")
    # And ?play goes past the welcome and the intro.
    b.open("?reset&play", start=None)
    ok &= check(b.eval(f"{I}") is None and b.eval(f"{S}.mode") == "play" and b.eval(f"{S}.cameras.cameras.length") == 3, "?play goes straight into the game")
    ok &= check(b.errors == [], "no errors", b.errors)
    return ok


def scenario_pause(b):
    """The pause screen (docs/plan-pause.md; the user's design, 2026-12-10): Esc pauses, the game and its clock held (her
    place, the scene's time); no counts and one separator before the ending; nothing chosen until an arrow; Enter on the first
    asks; Esc takes the question back; Enter again loads her last checkpoint, keeping what she found; the language switches
    at once; after the finale the rows above nothing, "n of N"; Esc is a close-up's while one is open; restart keeps the save as a backup and goes
    to the welcome screen."""
    S = "window.__ship"
    P = "window.__game.scene.getScene('pause')"
    st = lambda: json.loads(b.eval(f"JSON.stringify({P}.state())"))  # noqa: E731
    paused = lambda: b.eval("window.__game.scene.isActive('pause') && window.__game.scene.isPaused('ship')")  # noqa: E731
    b.open("?reset&play")
    cp = b.eval(f"(c => [c.x, c.y])({S}.checkpoint())")
    b.teleport(cp[0] + 300, cp[1] - 2, "inside"); wait(0.5)
    b.eval(f"{S}.save.collected.push('tan_test_a', 'tan_test_b'); {S}.save.keeps.push('keep:cat:test')")
    b.tap("escape"); wait(0.3)
    ok = check(paused(), "Esc pauses: the pause screen over the ship, the ship paused")
    s1 = st()
    ok &= check(s1["sel"] is None and s1["asking"] is None, "nothing chosen at first", s1)
    ok &= check(s1["rows"] == [] and s1["rules"] == 1, "before the ending no counts, though she has found things, and one separator", s1)
    b.shot("pause-before")
    ok &= check(s1["go"] == "Press Esc to resume", "its line", s1["go"])
    t0, x0 = b.eval(f"{S}.time.now"), b.eval(f"{S}.player.x")
    wait(1.5)
    ok &= check(b.eval(f"{S}.time.now") == t0 and b.eval(f"{S}.player.x") == x0, "held: the scene's time and her place do not move",
                (t0, b.eval(f"{S}.time.now")))
    b.tap("down"); wait(0.1)
    sel = [st()["sel"]]
    b.tap("down"); wait(0.1); sel.append(st()["sel"])
    b.tap("up"); wait(0.1); sel.append(st()["sel"])
    ok &= check(sel == [0, 1, 0], "↓ chooses the first, then the next; ↑ back", sel)
    b.tap("enter"); wait(0.1)
    s2 = st()
    b.shot("pause-asks")
    ok &= check(s2["asking"] == "pause.load" and s2["rules"] == 1 and s2["go"] == "Press Enter to confirm, Esc to cancel", "Enter asks first", s2)
    b.tap("escape"); wait(0.1)
    ok &= check(st()["asking"] is None and paused(), "Esc takes the question back, still paused", st())
    b.tap("enter"); wait(0.1); b.tap("enter"); wait(0.2)
    ok &= check(not paused(), "Enter on the question: back to the game")
    t1 = b.eval(f"{S}.time.now")
    ok &= check(0 < t1 - t0 < 400, "its clock goes on from where it was held, no jump", t1 - t0)
    ok &= check(wait_js(b, f"Math.abs({S}.player.x - {cp[0]}) < 20 && !{S}.respawning", 3), "loaded at her last checkpoint",
                b.eval(f"{S}.player.x"))
    ok &= check(b.eval(f"{S}.save.collected.includes('tan_test_b') && {S}.save.keeps.includes('keep:cat:test')"),
                "what she found is kept")
    # The language, at once; back again.
    wait(0.5)
    b.tap("escape"); wait(0.3)
    for _ in range(3):
        b.tap("down"); wait(0.1)
    b.tap("enter"); wait(0.1)
    ok &= check(b.eval("window.__lang.language()") == "ua" and st()["go"] == "Натисни Esc, щоб продовжити" and st()["asking"] is None,
                "the language: switched at once, no question", st())
    b.tap("enter"); wait(0.1)
    ok &= check(b.eval("window.__lang.language()") == "en", "and back")
    # After the finale: "n of N".
    b.tap("escape"); wait(0.3)
    b.eval(f"{S}.save.flags.push('home')")
    b.tap("escape"); wait(0.3)
    rows = st()["rows"]
    ok &= check(paused() and rows[0][1] == "2" and rows[1][1].startswith("1 of ") and len(rows) == 2 and st()["rules"] == 2,
                "after the finale: the rows above nothing, \"n of N\", the tangerines a count alone, both separators", st())
    b.shot("pause-after")
    b.tap("escape"); wait(0.3)
    # Esc is a close-up's while one is open: no pause.
    b.eval(f"{S}.viewing = true")
    b.tap("escape"); wait(0.3)
    ok &= check(not paused(), "not while something Esc closes is open")
    b.eval(f"{S}.viewing = false"); wait(0.2)
    # Restart: the save kept as a backup, the welcome screen.
    b.eval("localStorage.setItem('bumbusik-save-v3', '{\"test\":1}'); Object.keys(localStorage).filter(k => k.includes('-backup-')).forEach(k => localStorage.removeItem(k))")
    b.tap("escape"); wait(0.3)
    b.tap("down"); wait(0.1); b.tap("down"); wait(0.1)
    b.tap("enter"); wait(0.1)
    ok &= check(st()["asking"] == "pause.restart", "restart asks first", st())
    b.key("enter", True)
    b.eval(f"{P}.act(1)")
    time.sleep(3)
    back = b.eval("""(() => ({ search: location.search, kept: Object.keys(localStorage).filter(k => k.includes('-backup-'))
        .map(k => localStorage.getItem(k)), save: localStorage.getItem('bumbusik-save-v3'),
        stage: window.__ship?.intro?.stage ?? null }))()""")
    ok &= check(back["kept"] == ['{"test":1}'] and back["save"] is None, "the save kept as a backup, a new one begun", back)
    ok &= check("play" not in back["search"] and back["stage"] == "welcome", "to the welcome screen", back)
    ok &= check(not b.errors, "no errors", b.errors[-3:])
    return ok


def scenario_sides(b):
    """She uses a thing, or sets it off, only on her own side of the wall (the user, 2026-12-17: on the promenade she danced
    Bliss's dance through it). Every thing E acts on, or standing still sets off, tried from where it is, and from every
    floor outside and every room at its height: there neither E nor the pulse finds it. Then the real thing with real keys:
    no dance, no photo out on the promenade, and the dance in Bliss."""
    S = "window.__ship"
    b.open("?reset&play&cards=all&did=bb1,bb2,bb3,bb4,bb5")
    # (Each thing's own doing taken out, who reached it written down: the scenes are their own tests'.)
    things = json.loads(b.eval(f"""(() => {{ window.__used = [];
        const L = {S}.world.things.filter(t => {S}.world.shown({{ ...t, route: 'inside' }}) && (t.interact || (t.quirk && t.trigger.startsWith('still'))));
        L.forEach((t, i) => {{ t.testId = i; if (t.interact) t.interact = () => {{ window.__used.push(i); return true; }}; }});
        {S}.world.quirk = t => {{ window.__used.push(t.testId); }};
        {S}.world.story.interact = () => false;
        {S}.scareContact = () => {{}};
        return JSON.stringify(L.map((t, i) => ({{ i, id: t.id, x: t.x, y: t.y, level: t.level ?? null, from: t.from ?? null, high: !!t.high,
            route: t.route, e: !!t.interact }}))); }})()"""))
    rooms = json.loads(b.eval(f"JSON.stringify({S}.rooms.filter(r => r.room.getBounds).map(r => [r.route, r.floor, r.room.getBounds().x, r.room.getBounds().right]))"))
    outside = [D6, D7, D8, D9, D10]

    def used(x, y, route):
        """What E, or standing still, reaches at a spot, and what pulses there."""
        b.eval(f"{S}.spawnAt({{x: {x}, y: {y}, route: '{route}'}}); window.__used.length = 0")
        wait(0.1)
        pulse = b.eval(f"{S}.highlight.target()?.thing?.testId ?? null")
        b.eval(f"{S}.world.interact()")
        # (Standing still: the second and a half gone by at once.)
        b.eval(f"(w => {{ const t = {S}.time.now; w.updateQuirks(t, {{}}); w.updateQuirks(t + 1600, {{}}); w.things.forEach(q => {{ q.again = 0; q.stillSince = null; q.waitMove = false; }}); }})({S}.world)")
        return b.eval("window.__used.slice()"), pulse

    lost, through, tried = [], [], 0
    for t in things:
        y = t["y"] - t["from"] if t["from"] is not None else t["level"] if t["high"] else t["y"]
        got, _ = used(t["x"], y, t["route"])
        # (Two at one spot: the first takes E.)
        if t["i"] not in got and not any(abs(things[g]["x"] - t["x"]) < 40 for g in got):
            lost.append((t["id"], t["route"]))
        if t["route"] != "inside":
            continue
        for floor in {t["y"], t["level"] or t["y"]}:
            spots = [("promenade", floor)] if any(abs(f - floor) <= 8 for f in outside) else []
            spots += [(r, f) for r, f, x0, x1 in rooms if abs(f - floor) <= 8 and x0 - 10 < t["x"] < x1 + 10]
            for route, y in spots:
                tried += 1
                got, pulse = used(t["x"], y, route)
                bad = [things[g]["id"] for g in [*got, *([pulse] if pulse is not None else [])] if things[g]["route"] != route]
                if bad:
                    through.append((route, sorted(set(bad))))
    ok = check(len(things) > 60 and not lost, f"each of the {len(things)} things she can use or set off is hers on its own side", lost)
    ok &= check(tried > 25 and not through, f"and none of them through a wall: {tried} tries from outside and from the rooms", through)
    for x, what in ((6219, "Bliss's dance"), (8102, "Bumbot's photo")):
        b.open("?reset&play")
        # (The jogger and the reader's papers are the promenade's own: not what this asks.)
        b.eval(f"{S}.scareContact = () => {{}}")
        b.teleport(x - 150, D6, "promenade")
        hold_until(b, "right", lambda s: s["x"] >= x - 14, 5)
        wait(2.5)
        ok &= check(b.eval(f"{S}.mode") == "play", f"standing still on the promenade before {what}: nothing", b.state())
    b.open("?reset&play")
    b.teleport(6219 - 100, D6)
    hold_until(b, "right", lambda s: s["x"] >= 6219 - 14, 5)
    ok &= check(wait_js(b, f"{S}.player.anims.currentAnim?.key === 'her-dance'", 4), "in Bliss itself she dances")
    ok &= check(not b.errors, "no errors", b.errors[-3:])
    return ok


def scenario_lang(b):
    """The two languages (the user, 2026-11-14): every text the game says has an English and a
    Ukrainian version; `?lang=` sets one for a session. And no hint is left to translate."""
    L, S = "window.__lang", "window.__ship"
    texts = "[window.__ship.intro.titleText, ...window.__ship.intro.buttons.map(q => q.text)]"
    # (Every letter of the menu's words has its shape in the menu's lettering: src/pixeltext.js.)
    lost = "(i => [['T', i.titleText], ...i.buttons.map(q => ['S', q.text])].flatMap(([f, s]) => window.__pixeltext.missing(window.__ship, f, s)))(window.__ship.intro)"
    b.open("?reset")
    keys = b.eval(f"{L}.KEYS")
    ok = check(sorted(keys["en"]) == sorted(keys["ua"]) and len(keys["en"]) > 20, "every text has both versions",
               sorted(set(keys["en"]) ^ set(keys["ua"])))
    ok &= check(b.eval(f"{L}.language()") == "en" and b.eval(texts) == ["BUMBUSIK", "PLAY", "LANGUAGE"] and b.eval(lost) == [], "English is the default: the welcome screen", (b.eval(texts), b.eval(lost)))
    b.shot("lang-title-en")
    b.open("?reset&lang=ua")
    ok &= check(b.eval(f"{L}.language()") == "ua" and b.eval(texts) == ["БУМБУСІК", "ГРАТИ", "МОВА"] and b.eval(lost) == [], "?lang=ua: the welcome screen in Ukrainian, every letter drawn", (b.eval(texts), b.eval(lost)))
    b.shot("lang-title-uk")
    said = {}
    for code in ("en", "ua"):
        b.open(f"?reset&play&lang={code}")
        wait(0.4)
        b.eval(f"{S}.lockedUntil = 0; {S}.showLocked('deck')")
        lock = alert(b)
        b.eval(f"{S}.alert.setVisible(false); {S}.lockedUntil = 0; {S}.world.say({L}.t('say.oops'), 600)")
        said[code] = (lock, alert(b), b.eval(f"{L}.t('fright.startled')"), b.eval(f"{L}.t('win.of', 1, 2)"))
        wait(0.7)
    ok &= check(said["en"][:3] == ("🔒 Deck card", "Oops!", "Oh, sorry!"), "a lock, her word, a fright: in English", said["en"])
    ok &= check(said["ua"][:3] == ("🔒 Палубна картка", "Ой!", "Ой, вибачте!"), "and in Ukrainian", said["ua"])
    ok &= check("1 of 2" in said["en"][3] and "1 з 2" in said["ua"][3], "the win screen's counts take their numbers in both", (said["en"][3], said["ua"][3]))
    ok &= check(b.eval(f"{S}.bubble.text") == "Кісюнічка!!!", "her shout is hers in both")
    # (The old in-world hints with a key's cap; `world.hint` is the hints' plate since 2026-12-06.)
    ok &= check(b.eval(f"typeof {S}.world.glyph") == "undefined", "no key's cap is left in the game")
    b.open("?reset")
    ok &= check(b.eval(f"{L}.language()") == "en", "a language set by the link is not kept")
    return ok


def scenario_run_jump(b):
    b.open("?reset&play")
    wait(0.4)
    x0 = b.state()["x"]
    b.hold("right", 0.6)
    s = b.state()
    ok = check(s["x"] > x0 + 30, "runs right", f"{x0} -> {s['x']}")
    b.key("space", True)
    wait(0.25)
    peak = b.state()["y"]
    b.key("space", False)
    wait(0.8)
    ok &= check(peak < D4 - 30, "jumps", f"y at 0.25s {peak}")
    ok &= check(b.state()["y"] == D4, "lands back on deck 4", b.state())
    return ok


def scenario_stairs(b):
    b.open("?reset&play")
    b.teleport(CORE_L, D4)
    b.hold("up", 1.4)
    b.shot("stairs-climbing")
    b.key("up", True)
    wait(3.0)
    s = b.state()
    ok = check(s["mode"] == "play" and s["y"] == D5, "holding up climbs to deck 5", s)
    # (The key held from the climb only stops her at the closed deck: her shrug is for a press there; the user, 2026-12-17.)
    ok &= check(not b.eval("window.__ship.lastBlocked") and not b.eval("window.__ship.shrugAt"), "the flight up is closed: still held, no shrug", b.eval("window.__ship.lastBlocked"))
    b.key("up", False)
    wait(0.1)
    b.key("up", True)
    wait(0.4)
    last = js(b, "window.__ship.lastBlocked")
    said = b.eval("window.__ship.alert.visible && window.__ship.alert.text")
    b.shot("stairs-locked")
    b.key("up", False)
    # (No rope and no sign: the security officer on the steps, looking up them; the user, 2026-12-17.)
    ok &= check(last and last["shrug"] and not last["text"] and not said and b.state()["y"] == D5, "pressed again: she shrugs, nothing over her", (last, said))
    off = js(b, "(p => [p.on, p.sprite.x, p.sprite.y, p.dir, p.sprite.anims.currentAnim.key, p.sprite.depth])(window.__ship.world.people.byId.amb_search_5)")
    x0, y0 = flight_feet("stairs-forward-5-6")[0]
    ok &= check(off[:5] == [True, x0 - 22, y0 - 18, -1, "people-rival-upstairs"] and not js(b, "window.__ship.progress.blockDrawings.filter(d => d.id === 'search').length"),
                "the security officer stands on its second step, looking up, no rope", off)
    b.hold("down", 3.0)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["y"] == D4, "holding down carries her back to deck 4", s)
    b.open("?reset&play&cards=all")
    b.teleport(CORE_L, D4)
    # (Held until she is there: the climb takes about nine seconds, a little more on a slow machine.)
    b.key("up", True)
    end = now() + 14
    while now() < end and b.state()["y"] > floor_y(8):
        wait(0.05)
    b.key("up", False)
    s = b.state()
    ok &= check(s["y"] <= floor_y(8), "with every card she climbs on past deck 6", s)
    return ok


def scenario_ladder(b):
    b.open("?reset&play")
    # (The technical ladder is chained off until the engineer has had his coffee: region 8.)
    b.eval("window.__ship.progress.setFlag('engineer')")
    b.teleport(LADDER_X, D12)
    b.hold("up", 0.6)
    b.shot("ladder-climbing")
    b.hold("up", 2.0)
    s = b.state()
    ok = check(s["y"] == ROOF_Y and s["mode"] == "play", "climbs the funnel ladder onto the roof", s)
    b.hold("down", 0.3)
    b.shot("ladder-top")
    b.hold("down", 2.2)
    s = b.state()
    ok &= check(s["y"] == D12, "climbs back down to deck 12", s)
    # (Walked until she is past the ladder's hole, not for a time: the funnel stairway's foot is 14 px on, and a 0.4 s
    # walk under load took her a frame or two up its steps; 2026-12-11.)
    b.teleport(LADDER_X, ROOF_Y)
    hold_until(b, "right", lambda s: s["x"] >= LADDER_X + 10, timeout=2)
    wait(0.2)
    s = b.state()
    ok &= check(s["y"] == ROOF_Y, "walks off the ladder top without falling through", s)
    return ok


def trunk_x(name):
    return next(x_of(m) for n, m, _, _ in TRUNKS if n == name)


def trunk_door(b, name, deck, field="open"):
    """A trunk door's state: `open`, or the texture of its `up` / `down` arrow lamp."""
    door = f"window.__ship.trunks.find(t => t.id === 'trunk-{name}').doors.find(d => d.y === {floor_y(deck)})"
    return b.eval(f"{door}.open" if field == "open" else f"{door}.{field}.texture.key")


def scenario_trunk(b):
    b.open("?reset&play")
    x = trunk_x("fwd-cabins")
    b.teleport(x, D4)
    b.hold("up", 0.5)
    s = b.state()
    ok = check(s["mode"] == "play" and s["y"] == D4, "a shut trunk door doesn't take ↑", s)
    b.tap("e")
    wait(0.1)
    ok &= check(trunk_door(b, "fwd-cabins", 4), "E opens it")
    b.shot("trunk-open")
    b.hold("up", 0.4)
    b.shot("trunk-entering")
    b.hold("up", 2.0)
    s = b.state()
    ok &= check(s["mode"] == "trunk" and s["y"] == D5, "climbs the shaft up to deck 5", s)
    ok &= check(not trunk_door(b, "fwd-cabins", 4), "the deck 4 door shut behind her")
    ok &= check(trunk_door(b, "fwd-cabins", 5), "and the deck 5 door opened as she reached it")
    b.shot("trunk-arrived")
    b.hold("right", 0.5)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["y"] == D5 and s["x"] > x + 20, "steps out onto deck 5", s)
    ok &= check(not trunk_door(b, "fwd-cabins", 5), "and that door shuts once she is away")

    # Three decks: letting go just short of the middle door settles her level with it. (The midships
    # trunk wants the Deck card, §6.1.5.)
    x = trunk_x("midships")
    b.eval("window.__ship.save.cards.push('deck')")
    b.teleport(x, D4)
    b.tap("e")
    b.hold("up", 1.7)
    wait(0.5)
    s = b.state()
    ok &= check(s["mode"] == "trunk" and s["y"] == D5, "settles at the middle door, deck 5", s)
    ok &= check(trunk_door(b, "midships", 5, "up") == "arrow-up-on"
                and trunk_door(b, "midships", 5, "down") == "arrow-down-on", "whose arrows show both ways")
    b.key("left", True)
    wait(0.1)
    b.shot("trunk-stepping-out")
    wait(0.3)
    b.key("left", False)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["y"] == D5 and s["x"] < x - 20, "steps out there", s)

    # Climbing on past a door: it opens as she reaches it and shuts again once she has gone by.
    b.teleport(x, D4)
    b.tap("e")
    b.key("up", True)
    wait(1.85)
    passing = trunk_door(b, "midships", 5)
    wait(2.0)
    b.key("up", False)
    s = b.state()
    ok &= check(passing and not trunk_door(b, "midships", 5) and trunk_door(b, "midships", 6)
                and s["mode"] == "trunk" and s["y"] == D6,
                "the deck 5 door opens and shuts as she climbs past it to deck 6", s)

    # One-way: shut from below until she has come down through it.
    x = trunk_x("theatre")
    b.teleport(x, D4)
    b.tap("e")
    wait(0.1)
    ok &= check(not trunk_door(b, "theatre", 4) and trunk_door(b, "theatre", 4, "up") == "arrow-up",
                "the one-way trunk won't open from below", trunk_door(b, "theatre", 4, "up"))
    b.teleport(x, D6)
    b.tap("e")
    b.hold("down", 4.2)
    s = b.state()
    ok &= check(s["mode"] == "trunk" and s["y"] == D4, "comes down it from deck 6, past deck 5", s)
    b.hold("right", 0.4)
    ok &= check(trunk_door(b, "theatre", 4, "up") == "arrow-up-on", "and from then on it opens from below too")
    b.teleport(x, D4)
    b.tap("e")
    wait(0.1)
    ok &= check(trunk_door(b, "theatre", 4), "it does")

    # Card-locked.
    b.teleport(trunk_x("magnums"), D6)
    b.tap("e")
    wait(0.1)
    locked = b.eval("window.__ship.alert.visible && window.__ship.alert.text")
    b.shot("trunk-locked")
    ok &= check(not trunk_door(b, "magnums", 6) and bool(locked) and "Entertainment" in locked,
                "a card-locked trunk asks for the Entertainment card", locked)
    return ok


LIFT_X = col(CORES["forward"][0]) * TILE + 18 * TILE     # the forward core's elevator
ATRIUM_MID = x_of(sum(ATRIUM["span"]) / 2)          # the atrium's middle: its double staircase's foot
GLASS_X = ATRIUM_MID - round(ATRIUM["lifts"] * 48)   # the atrium's forward glass elevator (the other one as far aft of the middle)


def lift_cursor(b):
    return b.eval("window.__ship.liftRun && window.__ship.liftRun.lift.floors[window.__ship.liftRun.cursor].deck")


def scenario_lift(b):
    b.open("?reset&play")
    b.teleport(LIFT_X, D4)
    b.tap("e")
    wait(0.5)
    ok = check(b.state()["mode"] == "lift" and b.eval("!!window.__ship.liftPanel"), "E opens the doors and shows the panel")
    for _ in range(4):
        b.tap("up")
        wait(0.1)  # separate presses, not one long one
    ok &= check(lift_cursor(b) == 5, "in region 1, ↑ picks no higher than deck 5", lift_cursor(b))
    b.shot("lift-panel")
    b.tap("e")
    wait(0.1)
    ok &= check(not b.eval("window.__ship.liftPanel"), "the panel goes once the deck is chosen")
    wait(0.8)
    b.shot("lift-riding")
    wait(1.8)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["y"] == D5 and abs(s["x"] - LIFT_X) < 2, "E rides it up to deck 5", s)
    b.shot("lift-arrived")
    b.hold("right", 0.5)
    wait(0.4)
    ok &= check(b.eval("window.__ship.lifts[0].floors.every(f => f.leaves.open === 0)"), "the doors shut once she steps away")

    # Called from deck 4 while it waits on deck 5, the car comes down to her: she stays put.
    b.teleport(LIFT_X, D4)
    b.tap("e")
    ys = []
    for _ in range(12):
        wait(0.15)
        ys.append(b.state()["y"])
    ok &= check(set(ys) == {D4} and b.eval("window.__ship.liftRun.choosing"),
                "called from another deck, the car comes to her and she stays put", sorted(set(ys)))
    b.tap("left")
    wait(0.6)

    b.teleport(LIFT_X, D5)
    b.tap("e")
    b.wait_for("window.__ship.liftRun && window.__ship.liftRun.choosing", timeout=4)  # it comes up first
    b.tap("left")
    wait(0.1)
    ok &= check(b.state()["mode"] == "play" and not b.eval("window.__ship.liftPanel"), "←/→ backs out of the panel")

    # The glass elevator: on deck 6 to start with (its lowest landing since 2026-12-11), it comes up to fetch her on deck 7.
    b.open("?reset&play&cards=all")
    glass = b.eval("window.__ship.lifts.filter(l => l.glass).map(l => [l.x, l.floors.map(f => f.deck)])")
    ok &= check(len(glass) == 2 and all(g[1] == [10, 9, 8, 7, 6] for g in glass) and glass[0][0] == GLASS_X and glass[1][0] == 2 * ATRIUM_MID - GLASS_X,
                "two glass lifts side by side in the atrium, decks 6 to 10, none on deck 5", glass)
    b.teleport(GLASS_X, floor_y(5))
    b.tap("e")
    wait(0.3)
    ok &= check(b.state()["mode"] == "play", "on deck 5, under them, E calls nothing")
    b.teleport(GLASS_X, walk_y(7))
    b.tap("e")
    wait(0.6)
    b.shot("glass-coming")
    wait(1.6)
    ok &= check(b.eval("window.__ship.liftRun.choosing && window.__ship.lifts.find(l => l.glass).carY") == walk_y(7),
                "the glass car comes up to her deck")
    for _ in range(2):
        b.tap("up")
        wait(0.1)
    ok &= check(lift_cursor(b) == 9, "with every card she can pick deck 9", lift_cursor(b))
    b.tap("e")
    wait(1.2)
    b.shot("glass-riding")
    wait(1.8)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["y"] == walk_y(9), "and rides it to deck 9", s)
    # The other glass lift, beside it, works by itself: its own car, the first one's left where it is.
    b.teleport(2 * ATRIUM_MID - GLASS_X, walk_y(8))
    b.tap("e")
    b.wait_for("window.__ship.liftRun && window.__ship.liftRun.choosing", timeout=5)
    cars = b.eval("window.__ship.lifts.filter(l => l.glass).map(l => l.carY)")
    ok &= check(cars == [walk_y(9), walk_y(8)], "the aft glass lift comes to her on deck 8, the forward one stays on deck 9", cars)
    b.tap("left")
    wait(0.1)
    return ok


ATRIUM_X0 = col(ATRIUM["span"][0]) * TILE                 # where the atrium opens
ATRIUM_X1 = col(ATRIUM["span"][1]) * TILE


def scenario_atrium(b):
    b.open("?reset&play&cards=all")
    # The side walks are floor: she runs straight across the atrium, through the doors at its ends
    # (E opens each: a wall with a door between every two parts of the ship, 2026-11-07).
    # (On deck 9: deck 7's walk has the carpet fitter at work since 2026-12-07, who bounces her, 10f; this run met him and
    # had failed since. Deck 9's gallery has the holiday granny on her scooter since 2026-12-12, row 73, who bounces her too:
    # her line is stood still and out of the way for this run, which is about the walk as floor; `region4.scooter` has her.)
    b.eval("(m => { m.update = function () { for (const p of this.people) p.blocking = false; }; })"
           "(window.__ship.world.movers.find(m => m.def?.id === 'haz_scooter_9'))")
    b.teleport(ATRIUM_X0 - 20, walk_y(9))
    b.tap("e")
    wait(0.3)
    b.hold("right", 7.4)
    b.tap("e")
    wait(0.3)
    b.hold("right", 0.8)
    s = b.state()
    ok = check(s["y"] == walk_y(9) and s["x"] > ATRIUM_X1, "she runs straight across the atrium on deck 9", s)

    # The double staircase, decks 5 to 6 (the user's stairs overhaul, 2026-12-11; src/world/horseshoe.js): one foot in the
    # atrium's middle, an arm round each side of the two glass lifts. ↑ held from the foot, facing aft: the two base steps
    # her back to us, across the landing, up the aft arm side on, her back to us from where it turns away, onto deck 6.
    shoe = "window.__ship.shoe"
    names = b.eval("window.__ship.flights.filter(f => f.name.startsWith('stairs-atrium')).map(f => f.name)")
    ok &= check(names == ["stairs-atrium-5-6"], "the atrium has one staircase, decks 5 to 6", names)
    tops = b.eval(f"[{shoe}.tops[-1], {shoe}.tops[1]]")
    anims = b.eval("(a => ({ up: a['stairs-up'], away: a['stairs-up-away'], down: a['stairs-down'], to: a['stairs-down-to'] }))(window.__ship.herAnims)")
    frame = lambda: int(b.eval("window.__ship.player.frame.name"))
    b.teleport(ATRIUM_MID - 40, floor_y(5))
    hold_until(b, "right", lambda s: s["x"] >= ATRIUM_MID - 4, timeout=3)
    seen = []
    b.key("up", True)
    t0 = now()
    while now() - t0 < 8 and b.state()["mode"] != "play" or not seen:
        b.advance(0.05)
        st = b.eval(f"{shoe}.state()")
        if st:
            seen.append((st["seg"], st["d"], round(st["u"], 2), frame(), b.eval("window.__ship.player.flipX")))
    b.key("up", False)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["y"] == D6 and s["x"] == tops[1]["x"], "↑ from the foot, facing aft: up the aft arm onto deck 6 at its top", (s, tops))
    segs = [q[0] for q in seen]
    ok &= check(segs.index("base") < segs.index("land") < segs.index("arm") and all(q[1] == 1 for q in seen if q[0] == "arm"),
                "by the base steps, the landing and the aft arm", sorted(set(segs)))
    ok &= check(all(q[3] in anims["away"] for q in seen if q[0] == "base"), "the base steps with her back to us", [q[3] for q in seen if q[0] == "base"][:4])
    low, high = [q for q in seen if q[0] == "arm" and q[2] < 8], [q for q in seen if q[0] == "arm" and q[2] >= 8]
    ok &= check(low and all(q[3] in anims["up"] and not q[4] for q in low), "the sweep side on, facing up it", [q[3] for q in low][:4])
    ok &= check(high and all(q[3] in anims["away"] for q in high), "and from where the arm turns away, her back to us", [q[3] for q in high][:4])
    # (A frame by how far along a step she is: a foot lands at every whole step, eight frames to two steps.)
    ok &= check(all(q[3] == anims["up"][int((q[2] % 2) * 4 + 1e-6) % 8] for q in low), "each frame of her climb by where she is on the step", low[:3])
    # ↓ at the top: back down, facing us, then side on facing down the arm, to the floor at the foot.
    seen = []
    b.key("down", True)
    t0 = now()
    while now() - t0 < 8 and b.state()["mode"] != "play" or not seen:
        b.advance(0.05)
        st = b.eval(f"{shoe}.state()")
        if st:
            seen.append((st["seg"], st["d"], round(st["u"], 2), frame(), b.eval("window.__ship.player.flipX")))
    b.key("down", False)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["y"] == floor_y(5) and abs(s["x"] - ATRIUM_MID) <= 22, "↓ at its top: back down to the atrium's floor at the foot", s)
    high, low = [q for q in seen if q[0] == "arm" and q[2] >= 8], [q for q in seen if q[0] == "arm" and q[2] < 8]
    ok &= check(high and all(q[3] in anims["to"] for q in high) and low and all(q[3] in anims["down"] and q[4] for q in low),
                "facing us on the upper half, side on and facing down it on the sweep", ([q[3] for q in high][:3], [q[3:] for q in low][:3]))
    # Facing forward at the foot, ↑ takes the forward arm; let go between two steps, she finishes the step and stands.
    b.teleport(ATRIUM_MID + 40, floor_y(5))
    hold_until(b, "left", lambda s: s["x"] <= ATRIUM_MID + 4, timeout=3)
    b.key("up", True)
    b.wait_for(f"{shoe}.state() && {shoe}.state().seg === 'arm' && {shoe}.state().u > 2.3", timeout=6)
    b.key("up", False)
    wait(0.5)
    st = b.eval(f"{shoe}.state()")
    ok &= check(st["d"] == -1 and st["u"] == 3, "facing forward: the forward arm; let go between two steps she finishes the step", st)
    wait(0.4)
    ok &= check(b.eval(f"{shoe}.state().u") == 3 and b.state()["mode"] == "stairs", "and stands there, a foot on each tread", b.eval(f"{shoe}.state()"))
    # → on an arm that rises forward is down it: back to the landing, across it, and on up the aft arm.
    b.key("right", True)
    b.wait_for(f"{shoe}.state() && {shoe}.state().seg === 'arm' && {shoe}.state().d === 1 && {shoe}.state().u > 1", timeout=8)
    b.key("right", False)
    ok &= check(True, "→ down the forward arm, across the landing and up the aft one")
    hold_until(b, "up", lambda s: s["mode"] == "play", timeout=6)
    s = b.state()
    ok &= check(s["y"] == D6 and s["x"] == tops[1]["x"], "and so onto deck 6", s)
    # ↓ at the forward arm's top too.
    b.teleport(tops[0]["x"], D6)
    b.key("down", True)
    wait(0.3)
    st = b.eval(f"{shoe}.state()")
    b.key("down", False)
    ok &= check(st and st["seg"] == "arm" and st["d"] == -1, "↓ at the forward arm's top: onto it", st)
    b.shot("atrium-staircase")
    # With a load in her hands: the same climbs with her forearms level (`carry-stairs-...`), the tray at her fists on
    # the sweep, at her middle while her back is to us.
    b.teleport(ATRIUM_MID + 40, floor_y(5))
    b.eval("window.__ship.world.carryBox.take('lunch')")
    hold_until(b, "left", lambda s: s["x"] <= ATRIUM_MID + 4, timeout=3)      # (facing forward: the forward arm)
    carry = b.eval("(a => ({ up: a['carry-stairs-up'], away: a['carry-stairs-up-away'] }))(window.__ship.herAnims)")
    # (`|| 0`: a rounded -0 comes back from the browser as nothing.)
    tray = "(s => Math.round(s.world.carryBox.items[0].x - s.player.x) || 0)(window.__ship)"
    seen = []
    b.key("up", True)
    t0 = now()
    while now() - t0 < 8 and b.state()["mode"] != "play" or not seen:
        b.advance(0.05)
        st = b.eval(f"{shoe}.state()")
        if st and st["seg"] == "arm":
            seen.append((round(st["u"], 2), frame(), b.eval(tray)))
    b.key("up", False)
    low, high = [q for q in seen if q[0] < 7.9], [q for q in seen if q[0] > 8.1]
    ok &= check(low and all(q[1] in carry["up"] and -11 <= q[2] <= -9 for q in low), "with the lunch: up the sweep by her load's own clip, the tray at her fists (10 px ahead of her)", low[:3])
    # (To a px: the tray stands on whole px, she between them.)
    ok &= check(high and all(q[1] in carry["away"] and q[2] in (-1, 0, 1) for q in high), "her back to us from the turn, the tray at her middle",
                [q for q in high if q[2] not in (-1, 0, 1)][:3] or high[:3])
    ok &= check(b.state()["y"] == D6 and b.eval("window.__ship.world.carry?.kind") == "lunch", "and onto deck 6 with it", b.state())
    b.eval("window.__ship.world.carryBox.drop()")
    return ok


def scenario_pool(b):
    b.open("?reset&play&cards=all")
    b.eval("window.__ship.cats.forEach(c => { c.gone = true; })")      # Bumbot's beat at the rim is not this test's
    a, z = POOLS[0]
    # Deck 12's side walk over the pool area: along it; ↓ drops her through it no more (the user, 2026-12-17).
    b.teleport(col(POOL_OPENING[0]) * TILE - 16, D12)
    b.hold("right", (x_of((a + z) / 2) - col(POOL_OPENING[0]) * TILE + 16) / 140)
    s = b.state()
    ok = check(s["mode"] == "play" and s["y"] == D12, "deck 12's side walk is floor over the pools", s)
    b.tap("down")
    wait(1.0)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["y"] == D12, "↓ does not drop her through it", s)
    # Walking off the deck's edge into the water.
    b.teleport(col(a) * TILE - 40, D11)
    b.hold("right", 0.8)
    s = b.state()
    ok &= check(s["mode"] == "swim", "she walks straight into the pool", s)
    b.shot("pool-swimming")
    x0 = s["x"]
    b.hold("right", 1.0)
    s = b.state()
    ok &= check(s["mode"] == "swim" and s["x"] > x0 + 40, "she swims breaststroke", s)
    b.hold("right", 8.0)
    b.key("right", True)
    b.tap("space")
    wait(0.4)
    b.key("right", False)
    wait(0.8)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["y"] == D11 and col(z) * TILE < s["x"] < col(POOLS[1][0]) * TILE,
                "jump climbs her out at the edge", s)
    return ok


def scenario_promenade(b):
    # Deck 6's two routes (§5.3): E at a door crosses between the rooms and the promenade; the
    # promenade's ends are closed.
    door = x_of(PROMENADE["doors"][1])
    route = lambda: b.eval("window.__ship.route")
    b.open("?reset&play&at=promenade")
    ok = check(route() == "promenade", "?at=promenade starts her on the promenade", route())
    b.eval(f"window.__ship.spawnAt({{x: {door + 8}, y: {floor_y(6)}, route: 'promenade'}})")
    b.tap("e")
    wait(0.8)
    s = b.state()
    ok &= check(route() == "inside" and s["mode"] == "play" and s["x"] == door, "E at a door takes her inside", (route(), s))
    b.shot("promenade-inside")
    b.tap("e")
    wait(0.8)
    ok &= check(route() == "promenade", "and E again back out", route())
    b.eval(f"window.__ship.spawnAt({{x: {x_of(PROMENADE['span'][0]) + 120}, y: {floor_y(6)}, route: 'promenade'}})")
    b.hold(["left"], 1.5)
    s = b.state()
    ok &= check(route() == "promenade" and s["x"] >= x_of(PROMENADE["span"][0]) and s["y"] == floor_y(6),
                "its fore end is closed", (route(), s))
    b.shot("promenade-fore")
    # Nothing that stands or hangs out here is on a davit, a porthole, a sign, a ladder (tools/build_promenade.py's boxes;
    # the user, 2026-12-17, of a lamp half on a davit's leg: "They have to make sense"). People pass before them; the
    # card's reader is its ladder's own, the drill's sign and the rope's card stood by their posts before.
    boxes = json.loads((ROOT / "assets/ship/promenade/promenade.json").read_text(encoding="utf-8"))["boxes"]
    things = json.loads(b.eval("""(() => { const s = window.__ship, E = s.DEPTH.exterior, P = s.DEPTH.player, o = [];
        for (const c of s.worldLayer.list) { if (c.type !== 'Image' || c.depth < E + 0.085 || c.depth > P + 0.35) continue;
            const r = c.getBounds(), k = c.texture.key, f = String(c.frame.name);
            if (r.right < 5280 || r.x > 11580 || r.bottom < 1010 || r.y > 1290 || r.width > 160) continue;
            if (k !== 'things' && !k.startsWith('sign:') || /hatch|shop-rack|^book/.test(f)) continue;
            if (f.startsWith('gull') && !c.visible) continue;
            o.push([k === 'things' ? f : k, r.x, r.y, r.right, r.bottom]); }
        return JSON.stringify(o); })()"""))
    fine = {("sign:bulletin:BOAT DRILL", "column"), ("sign:rope:MAINTENANCE", "davit-plinth")}
    bad = [(t, q) for t in things for q in boxes if t[1] < q[3] + 2 and q[1] - 2 < t[3] and t[2] < q[4] and q[2] < t[4]
           and (t[0], q[0]) not in fine and not (q[0] == "davit-foot" and t[0].startswith("gull"))]
    ok &= check(len(things) > 15 and not bad, "every lamp, sign, gull and fitting clear of the davits, portholes and ladders", (len(things), bad))
    return ok


def scenario_cabin(b):
    # Cabin 8206 on deck 8 (§5.3): E at its open door takes her in; its walls hold her; E again
    # takes her back out to the corridor.
    route = lambda: b.eval("window.__ship.route")
    b.open("?reset&play&at=cabin")
    door = b.eval("window.__ship.cabin.door")
    s = b.state()
    ok = check(route() == "cabin" and s["x"] == door and s["y"] == floor_y(8), "?at=cabin starts her inside, by its door", (route(), s))
    b.eval("window.__ship.route = 'inside'")
    b.teleport(door + 6, floor_y(8))
    b.tap("e")
    wait(0.8)
    s = b.state()
    ok &= check(route() == "cabin" and s["mode"] == "play" and s["x"] == door, "E at the open door takes her in", (route(), s))
    b.shot("cabin-desk")
    b.hold(["right"], 0.6)
    wait(0.3)
    b.hold(["right"], 2.0)
    s = b.state()
    ok &= check(route() == "cabin" and door < s["x"] < door + 200 and s["y"] == floor_y(8), "the cabin's far wall holds her", s)
    b.shot("cabin-inside")
    b.hold(["left"], 2.0)
    s = b.state()
    ok &= check(door - 60 < s["x"] < door and s["y"] == floor_y(8), "and so does its near wall", s)
    # She can jump onto the bed (its top 32px over the floor) and stand there.
    b.eval(f"window.__ship.spawnAt({{x: {door + 50}, y: {floor_y(8)}, route: 'cabin'}})")
    wait(0.4)
    b.key("right", True)
    b.tap("space")
    wait(0.5)
    b.key("right", False)
    wait(0.8)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["y"] == floor_y(8) - 32, "she jumps onto the bed and stands on it", s)
    b.shot("cabin-bed")
    # Standing still on it a second, she bounces for joy; any key and she stops, still on the bed.
    wait(1.4)
    ys = []
    for _ in range(12):
        ys.append(b.state()["y"])
        wait(0.05)
    ok &= check(b.state()["mode"] == "scripted" and min(ys) < floor_y(8) - 32 - 3 and max(ys) == floor_y(8) - 32,
                "a second still on the bed: she bounces for joy, off it and back", ys)
    b.shot("cabin-bed-joy")
    b.tap("left")
    wait(0.5)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["y"] == floor_y(8) - 32, "a key stops it, her feet on the bed", s)
    b.teleport(door, floor_y(8))
    b.eval("window.__ship.route = 'cabin'")
    b.tap("e")
    wait(0.8)
    ok &= check(route() == "inside", "E at the door takes her back out", route())
    b.shot("cabin-door")
    # Its desk seen close (§4 2.4): E at it any time, the bare desk with nothing found, her things and his as found.
    desk = "(() => { const s = window.__ship; const k = s.textures.exists('desk-seen') && s.textures.get('desk-seen').getSourceImage(); return [!!s.viewing, k ? k.width : 0]; })()"
    for q, what in (("", "nothing found: the bare desk"), ("&keeps=flag,pick", "two found"), ("&did=catch,home&keeps=desk", "all eight, the day after")):
        b.open("?reset&play&at=cabin" + q)
        b.teleport(door + 51, floor_y(8))
        b.eval("window.__ship.route = 'cabin'")
        b.tap("e")
        wait(0.6)
        got = b.eval(desk)
        ok &= check(got == [True, 400], f"E at the desk shows it close ({what})", got)
        b.tap("e")
        wait(0.6)
        ok &= check(not b.eval("window.__ship.viewing"), "  and a key closes it", None)
    # Bumbot's bed seen close on the day after (§4 2.4, the user's): E by him from the floor, his things as found, the
    # bare bed with none; on the bed, by her seat 18 px from him, E is her reading. (Book 5, on the bed, taken first.)
    bed = desk.replace("desk-seen", "bed-seen")
    for q, what in (("", "none found: the bare bed"), ("&keeps=ball,car", "two found"), ("&keeps=bed", "all eight")):
        b.open("?reset&play&at=cabin&did=catch,home&books=5" + q)
        cat = b.eval("window.__ship.world.data.finale.home.catX")
        b.teleport(cat - 6, floor_y(8), route="cabin")
        b.tap("e")
        wait(0.6)
        got = b.eval(bed)
        ok &= check(got == [True, 400], f"E by Bumbot from the floor shows the bed close ({what})", got)
        b.tap("e")
        wait(0.6)
        ok &= check(not b.eval("window.__ship.viewing"), "  and a key closes it", None)
    b.teleport(door - 59 + 196, floor_y(8) - 32, route="cabin")
    b.tap("e")
    wait(1.0)
    ok &= check(b.eval("!!window.__ship.world.library.reading") and not b.eval("window.__ship.viewing"),
                "on the bed by him, E is her reading", None)
    return ok


def scenario_linen(b):
    # The linen room on deck 9 (§5.3): E at its crew door takes her in, its walls hold her, E again
    # takes her back out. (Bumbot's checks went with his spots, 2026-11-07: they come back with him.)
    route = lambda: b.eval("window.__ship.route")
    b.open("?reset&play&at=linen&cards=all")      # its crew door is green (§6.1.5)
    door = b.eval("window.__ship.rooms.find(r => r.route === 'linen').door")
    b.eval("window.__ship.route = 'inside'")
    b.teleport(door + 6, floor_y(9))
    b.tap("e")
    wait(0.8)
    s = b.state()
    ok = check(route() == "linen" and s["x"] == door, "E at the crew door takes her in", (route(), s))
    b.shot("linen-inside")
    # (Mirrored 2026-11-23: its door at its aft end, the room forward of it; the near wall is aft of the door.)
    b.hold(["right"], 2.0)
    s = b.state()
    ok &= check(door < s["x"] < door + 60 and s["y"] == floor_y(9), "the room's near wall holds her", s)
    b.teleport(door, floor_y(9))
    b.eval("window.__ship.route = 'linen'")
    b.tap("e")
    wait(0.8)
    ok &= check(route() == "inside", "E at the door takes her back out", route())
    return ok


def scenario_bridge(b):
    # The bridge on deck 10 (§5.3): its shut crew door stops her; E opens it; its piece of the ship's
    # side is cut open with the deck's, from either side (LOCKED_PARTS is off for now).
    shell = lambda key: b.eval(f"window.__ship.shellAlpha['{key}']")
    b.open("?reset&play&cards=all")      # its door is gold (§6.1.5)
    bridge = "window.__ship.bulkheads.find(b => b.key === '10:bridge')"
    door = b.eval(f"{bridge}.x")
    b.teleport(door + 60, floor_y(10))
    wait(2.5)    # the cut-away fades over from deck 4
    ok = check(shell("10") < 0.05 and shell("10:bridge") < 0.05, "from the corridor the bridge is in sight",
               (shell("10"), shell("10:bridge")))
    b.hold("left", 0.8)
    s = b.state()
    ok &= check(s["x"] > door, "the shut door stops her", s)
    b.tap("e")
    wait(0.2)
    ok &= check(b.eval(f"{bridge}.open"), "E opens it")
    # Well past the shutting distance (0.6 s left her right at it, and the door open: 2026-11-07).
    b.hold("left", 0.9)
    wait(1.0)
    s = b.state()
    ok &= check(s["x"] < door and shell("10:bridge") < 0.05 and shell("10") < 0.05,
                "on the bridge the deck is cut open too", (s, shell("10"), shell("10:bridge")))
    ok &= check(not b.eval(f"{bridge}.open"), "the door shuts behind her")
    return ok


def scenario_balcony(b):
    # The Stardust Lounge's balcony (deck 7) ends in a railing over the stage: she can hop it and
    # drop one deck onto the stage, no scare (§5.3).
    b.open("?reset&play")
    b.teleport(x_of(STAGE - 1.4), floor_y(7))
    wait(0.4)
    b.key("right", True)
    b.key("space", True)         # (held: a tap can come out as a cut-short hop on a slow machine)
    wait(0.4)
    b.key("space", False)
    wait(1.0)
    b.key("right", False)
    # (The hop crosses near-catch 3's line since its remake, 2026-11-24: she comes down onto the stage and is the scene's
    # for some 4 s.)
    s = hold_until(b, [], lambda s: s["mode"] == "play" and s["y"] == floor_y(6), 8)
    b.shot("balcony-hop")
    return check(s["mode"] == "play" and s["y"] == floor_y(6) and s["x"] > x_of(STAGE),
                 "she hops the balcony railing and lands on the stage", s)


def scenario_idle(b):
    b.open("?reset&play")
    b.wait_for("window.__ship && window.__ship.player")
    anim = "(window.__ship.player.anims.isPlaying ? window.__ship.player.anims.currentAnim.key : '')"
    # Timed by the game's own clock: a cold start's first frames are slow, so wall-clock seconds
    # after loading drift (the test failed on main too, 2026-11-11).
    ok = check(b.eval(anim) == "" and b.eval("window.__ship.idleAt - window.__ship.time.now") > 500,
               "stands plainly for the first few seconds")
    b.wait_for(f"{anim}.startsWith('her-idle-')", timeout=8)
    first = b.eval(anim)
    ok &= check(first.startswith("her-idle-"), "an idle plays after standing still", first)
    b.shot("idle")
    b.hold("right", 0.2)
    ok &= check(not b.eval(anim).startswith("her-idle-"), "moving ends the idle at once")
    b.wait_for(f"{anim}.startsWith('her-idle-')", timeout=20)
    second = b.eval(anim)
    ok &= check(second != first, "the next idle is a different one", f"{first} then {second}")
    # Climbing out at the top of the funnel ladder: her hands are on the rim, not reaching for rungs.
    b.eval("window.__ship.progress.setFlag('engineer')")
    b.teleport(LADDER_X, ROOF_Y)
    b.hold("down", 1.2)
    b.hold("up", 0.8)
    frame = b.eval("window.__ship.player.frame.name")
    out = b.eval("window.__ship.climbOutFrames")
    ok &= check(frame in out, "climbing out at a ladder top uses a climb-out frame", f"frame {frame}")
    b.shot("climb-out")
    return ok


def scenario_falls(b):
    b.open("?reset&play")
    b.eval("window.__ship.cats.forEach(c => { c.gone = true; })")      # (Bumbot at the pool's rim would stop her)
    # The hot tub canopy's tangerine: a jump under it from deck 11 (nothing drops her from deck 12 since 2026-12-17).
    had = len(save_list(b, "collected"))
    b.teleport(x_of(131.2), D11)
    wait(0.3)
    b.key("right", True)
    for _ in range(6):
        b.key("space", True); wait(0.35); b.key("space", False); wait(0.35)
        if len(save_list(b, "collected")) > had:
            break
    b.key("right", False)
    wait(0.5)
    ok = check("tan_11_canopy" in save_list(b, "collected"), "a jump from deck 11 takes the tangerine on the hot tub's canopy", (b.state(), save_list(b, "collected")[-3:]))
    # Two decks: off deck 12's aft end, past deck 11, onto the deck 10 terrace below.
    b.teleport(x_of(245.5), D12)  # past deck 12's (233 m) and deck 11's (244 m) aft ends
    wait(0.6)
    b.shot("long-fall")
    s = b.state()
    ok &= check(s["mode"] == "scripted", "a two-deck fall is a scare", s)
    wait(2.0)
    s = b.state()
    ok &= check(s["mode"] == "play", "she comes back afterwards", s)
    return ok


def scenario_vacuum(b):
    b.open("?reset&play")
    b.teleport(x_of(120), D4)  # the deck 4 corridor the robot vacuum patrols
    b.eval(f"window.__ship.vacuums[0].sprite.x = {x_of(120) + 40}; window.__ship.vacuums[0].dir = -1")
    wait(0.8)
    b.shot("vacuum-scare")
    s = b.state()
    ok = check(s["mode"] == "scripted", "touching the vacuum is a scare", s)
    # (Head-on, 5a: she rides it off too, the other way, turned round onto it: the user, 2026-11-16.)
    ok &= check(b.eval("(g => !!g && g.flipX)(window.__ship.worldLayer.list.find(o => o.texture?.key === 'her-mishaps'))"),
                "head-on: she rides it off the way it was going")
    b.wait_for("window.__ship.mode === 'play'", timeout=6)
    s = b.state()
    ok &= check(s["mode"] == "play", "she comes back afterwards", s)
    # 5b: it catches her from behind as she stands: she rides it off down the corridor, out of the
    # screen (her with it in one picture, its own hidden, no smoke of a choked one), and is back.
    S, G = "window.__ship", "window.__ship.worldLayer.list.find(o => o.texture?.key === 'her-mishaps')"
    b.teleport(x_of(126), D4)
    b.eval(f"(v => {{ v.sprite.x = {x_of(126) - 60}; v.dir = 1; v.minX = {x_of(110)}; v.maxX = {x_of(145)}; }})({S}.vacuums[0]);"
           f" {S}.player.setFlipX(false)")
    b.wait_for(f"{S}.mode === 'scripted'", timeout=6)
    ok &= check(b.eval(f"{S}.lastMishap?.id") == "5b" and b.eval(f"!!{G} && !{S}.vacuums[0].sprite.visible && {S}.vacuums[0].alive"),
                "5b: from behind she rides it off (her with it in one picture; its own hidden)",
                b.eval(f"[{S}.lastMishap?.id, {G}?.anims.currentAnim?.key]"))
    b.wait_for(f"{S}.mode === 'play'", timeout=8)
    ok &= check(b.eval(f"!{G} && {S}.vacuums[0].sprite.visible && !{S}.vacuums[0].ridden && {S}.player.visible"),
                "5b: out of the screen, back at her checkpoint, the vacuum in its place")
    return ok


def scenario_dash(b):
    """D (docs/plan-three-uses.md §1.1): before the dash is learned, nothing at all (the user, 2026-11-28). Then every
    press costs one tangerine. With a tray, no dash and "Excuse me!!!" for the cry: the porter stops and stands aside,
    and is deaf to a second one a while. Hands free, the cry and the lunge with it: through the luggage, the vacuum sent spinning, about a second
    long; a fright by contact refused during it, not after. With none on her, nothing."""
    S, P = "window.__ship", "window.__ship.world.people.byId.haz_porter"
    b.open("?reset&play")
    b.teleport(x_of(50), D4)
    wait(0.3)
    b.eval(f"{S}.save.tangerines = 4; {S}.refreshHud()")
    # The porter held at his forward end, facing her; she two metres from him.
    b.eval(f"(p => {{ p.x = p.walk.a; p.dir = -1; p.pausedUntil = 0; window.__ship.world.people.place(p); }})({P})")
    b.teleport(person(b, "haz_porter")["x"] - 100, D4)
    b.eval(f"{P}.pausedUntil = 0")
    b.tap("d")
    wait(0.15)
    s = b.state()
    ok = check(s["tangerines"] == 4 and not s["lunging"] and not b.eval(f"{S}.bubble.visible") and not b.eval(f"{P}.aside"),
               "before the dash is learned D does nothing, and costs nothing", s)
    # With a tray in her hands, once the dash is learned: "Excuse me!!!", no dash.
    b.eval(f"{S}.save.verbs.push('dash'); {S}.world.carryBox.take('lunch')")
    wait(0.8)
    b.eval(f"(p => {{ p.x = p.walk.a; p.dir = -1; p.pausedUntil = 0; window.__ship.world.people.place(p); }})({P})")
    b.teleport(person(b, "haz_porter")["x"] - 100, D4)
    b.eval(f"{P}.pausedUntil = 0")
    b.tap("d")
    wait(0.15)
    b.shot("dash-excuse-porter")
    s = b.state()
    ok &= check(s["tangerines"] == 3 and not s["lunging"], "with a tray: no dash, for one", s)
    ok &= check(b.eval(f"{S}.bubble.visible && {S}.bubble.text === 'Excuse me!!!'"), "her bubble: \"Excuse me!!!\"",
                b.eval(f"{S}.bubble.text"))
    aside = b.eval(f"({P}.aside === true) && {P}.pausedUntil > {S}.time.now + 2000")
    ok &= check(aside, "the porter stops and stands aside", b.eval(f"[{P}.aside, {P}.pausedUntil - {S}.time.now]"))
    until = b.eval(f"{P}.pausedUntil")
    wait(0.8)
    b.tap("d")
    wait(0.15)
    ok &= check(b.state()["tangerines"] == 2, "a second one costs another", b.state())
    ok &= check(b.eval(f"{P}.pausedUntil") == until, "and the porter is deaf to it", b.eval(f"{P}.pausedUntil - {until}"))
    b.eval(f"{S}.world.carryBox.drop()")
    # The lunge: deck 4's stacked luggage (30 m) ahead of her, the vacuum standing beyond it, both
    # within the second of it.
    b.teleport(x_of(33), D4)
    wait(0.3)
    b.eval(f"{S}.save.tangerines = 1; {S}.player.setFlipX(true)")
    b.eval(f"{S}.vacuums[0].sprite.x = {x_of(29)}; {S}.vacuums[0].speed = 0")
    t0 = b.eval(f"{S}.time.now")
    b.tap("d")
    wait(0.1)
    b.shot("dash-lunge")
    s = b.state()
    ok &= check(s["lunging"] and s["tangerines"] == 0, "learned: D cries out and lunges, for one", s)
    length = b.eval(f"{S}.lungeUntil") - t0
    ok &= check(900 <= length <= 1100, "the lunge lasts about a second", length)
    b.hold("left", 1.2)
    s = b.state()
    ok &= check("haz_luggage_4" in save_list(b, "broken") and s["x"] < x_of(29.5), "the lunge breaks through the luggage", (s, save_list(b, "broken")))
    ok &= check(b.eval(f"{S}.vacuums[0].asideUntil > 0") and s["mode"] == "play", "and sends the vacuum spinning", s)
    ok &= check(not s["lunging"], "and is over", s)
    # A fright by contact refused during it; none refused after.
    b.teleport(x_of(200), D4)
    b.eval(f"{S}.save.tangerines = 1")
    b.tap("d")
    wait(0.1)
    b.eval(f"{S}.scareContact({S}.player.x + 10, 'cart')")
    wait(0.1)
    ok &= check(b.state()["mode"] == "play", "in a lunge a bump is nothing", b.state())
    wait(1.5)
    b.eval(f"{S}.scareContact({S}.player.x + 10, 'cart')")
    wait(0.1)
    ok &= check(b.state()["mode"] == "scripted", "after it, a bump is a fright again", b.state())
    b.wait_for(f"{S}.mode === 'play'", timeout=6)
    # With none on her: nothing.
    b.eval(f"{S}.save.tangerines = 0")
    wait(0.7)
    b.tap("d")
    wait(0.1)
    s = b.state()
    ok &= check(not s["lunging"] and s["tangerines"] == 0 and not b.eval(f"{S}.time.now < {S}.bubbleUntil"),
                "with none: D does nothing", s)
    return ok


def scenario_pocket(b):
    """A hit is its gag whatever she carries (docs/plan-the-rest.md §3 1.2a; the user, 2026-11-19):
    with tangerines on her, a paper and a "Do Not Disturb" door are each her mishap
    and her checkpoint, the count as it was and nothing left lying; the porter walking into her tray
    spills it, the count as it was. Only a gull takes one: she ducks, blinks, keeps her place and her
    tray. (The rest: `mishaps`.) A fall is a fright, tangerines or not. A
    tangerine she gets flies to the count."""
    S, P = "window.__ship", "window.__ship.world.people.byId.haz_porter"
    b.open("?reset&play")
    # The porter at his aft end, walking forward her way; she stands in his path with her tray.
    b.teleport(x_of(50), D4)
    wait(0.3)
    b.eval(f"(p => {{ p.x = p.walk.b; p.dir = -1; p.pausedUntil = 0; window.__ship.world.people.place(p); }})({P})")
    b.teleport(person(b, "haz_porter")["x"] - 70, D4)
    b.eval(f"{S}.save.tangerines = 2; {S}.refreshHud(); {S}.world.carryBox.take('lunch'); {S}.player.setFlipX(false)")
    ok = check(wait_js(b, f"!{S}.world.carry", 8), "the porter walks into her tray, two tangerines on her")
    s = b.state()
    ok &= check(s["mode"] == "play" and s["tangerines"] == 2 and b.eval(f"{S}.loose.all.length") == 0,
                "the tray is spilled all the same, none lost, nothing lying", s)
    b.shot("pocket-spill")
    b.eval(f"{P}.pausedUntil = {S}.time.now + 600000")

    def hit(js, n=2, carry=None):
        b.teleport(x_of(48), D4)
        wait(0.3)
        b.eval(f"{S}.save.tangerines = {n}; {S}.refreshHud(); {S}.safeUntil = 0; {S}.flinchUntil = 0; {S}.player.setFlipX(false)")
        if carry:
            b.eval(f"{S}.world.carryBox.take('{carry}')")
        x = b.state()["x"]
        got = b.eval(f"{S}.scareContact({js})")
        wait(0.1)
        return got, x, b.state()

    def mishap(js, want, what):
        got, x, s = hit(js)
        r = check(got == want and s["mode"] == "scripted" and s["tangerines"] == 2 and b.eval(f"{S}.loose.all.length") == 0,
                  f"{what}, two on her: her mishap ({want}), none lost, nothing lying", (got, s))
        b.wait_for(f"{S}.mode === 'play'", timeout=12)
        s = b.state()
        return r & check(abs(s["x"] - x) > 100 and s["tangerines"] == 2, "then her checkpoint, still two", (x, s))
    # (The cart's and a door's hits, and a gull's with none on her, are the `mishaps` cases now, made
    # through their own movers: called from here with no ride, they played the built fall or the old
    # run-off, not their gags (§3 1.3, 2026-11-19).)
    ok &= mishap(f"{S}.player.x + 12, 'papers', {{ vx: -60 }}", "4a", "a paper at her front")
    got, x, s = hit(f"{S}.player.x + 12, 'dnd'")
    ok &= check(got == "23" and s["mode"] == "scripted" and s["tangerines"] == 2 and b.eval(f"{S}.player.anims.currentAnim?.key") != "her-apology",
                "a \"Do Not Disturb\" door: her tiptoe, no tangerine held out", (got, s))
    b.wait_for(f"{S}.mode === 'play'", timeout=12)
    # A gull takes one: she ducks, keeps her place and her tray.
    b.eval(f"window.__gull = {S}.add.image({S}.player.x + 30, {S}.player.y - 60, 'tangerine')")
    got, x, s = hit(f"{S}.player.x + 8, 'railgull', {{ snatch: window.__gull }}", carry="lunch")
    clip = b.eval(f"{S}.player.anims.currentAnim?.key")
    ok &= check(got == "20" and clip == "her-duck" and s["mode"] == "play" and s["safe"] and s["tangerines"] == 1
                and b.eval(f"{S}.loose.all.length") == 0 and b.eval(f"{S}.world.carry?.kind === 'lunch'"),
                "a gull: she ducks, it takes one, she keeps her tray", (got, clip, s))
    b.shot("pocket-gull")
    b.wait_for(f"!{S}.isSafe()", timeout=4)
    ok &= check(abs(b.state()["x"] - x) < 4, "and her place", (x, b.state()["x"]))
    b.eval(f"{S}.world.carryBox.drop()")
    # A tangerine she gets flies to the count, which changes as it lands.
    b.eval(f"{S}.save.tangerines = 0; {S}.refreshHud(); {S}.gainTangerine({S}.player.x + 40, {S}.player.y - 10)")
    shown = b.eval(f"[{S}.save.tangerines, {S}.hud.items.tangerine.value]")
    wait(0.7)
    landed = b.eval(f"{S}.hud.state().tangerine")
    ok &= check(shown == [1, "x 0"] and landed == "x 1", "picked up: hers at once, counted when it lands", (shown, landed))
    # A fall: two decks off deck 12's aft end, with three on her.
    b.eval(f"{S}.save.tangerines = 3")
    b.teleport(x_of(245.5), D12)
    wait(0.6)
    s = b.state()
    ok &= check(s["mode"] == "scripted" and s["tangerines"] == 3, "a long fall is a fright, tangerines or not", s)
    return ok


def scenario_throw(b):
    """The throw (docs/plan-three-uses.md §1.2, §2): F rolls a tangerine, ↑ and F lob it. A roll that
    nothing takes lies where it stops and is hers again by walking over it; deck 4's vacuum swallows
    one and chokes, dead until she has left the deck; a gull at the pool takes one; a lob brings the
    piñata down (two for one); Bumbot at his spot bats one back, and his beat is what it was."""
    S = "window.__ship"
    b.open("?reset&play&cards=all")

    def throw(x, y, face=1, lob=False):
        b.teleport(x, y)
        wait(0.4)
        b.eval(f"{S}.save.tangerines = 3; {S}.refreshHud(); {S}.player.setFlipX({'true' if face < 0 else 'false'})")
        if lob:
            b.key("up", True)
        b.tap("f")
        if lob:
            b.key("up", False)

    def loose():
        return b.eval(f"{S}.loose.all.map(t => ({{ x: Math.round(t.img.x), y: Math.round(t.img.y), resting: t.resting }}))")

    # A roll nothing takes: one less, it lies on the floor some metres off, and is hers again.
    throw(x_of(150), D4)
    x0 = b.state()["x"]
    b.wait_for(f"{S}.loose.all.length === 1 && {S}.loose.all[0].resting", timeout=6)
    t = loose()[0]
    b.shot("throw-roll")
    ok = check(b.state()["tangerines"] == 2, "F throws one: one less", b.state())
    ok &= check(5 * 48 < t["x"] - x0 < 7.5 * 48 and abs(t["y"] + 3 - D4) <= 2, "it rolls about six metres and lies on the floor", (x0, t))
    ok &= check(b.eval(f"{S}.save.loose.length") == 1, "kept in the save where it lies")
    hold_until(b, "right", lambda st: st["tangerines"] == 3, timeout=5)
    ok &= check(b.state()["tangerines"] == 3 and not loose(), "walked over, it is hers again", b.state())

    # A lob: high and short.
    throw(x_of(150), D4, lob=True)
    top = D4
    for _ in range(30):
        y = b.eval(f"(t => t ? t.img.y : null)({S}.loose.all[0])")
        if y is not None:
            top = min(top, y)
        wait(0.03)
    ok &= check(80 < D4 - top < 125, "↑ and F lob it, high", D4 - top)
    b.eval(f"{S}.loose.all.slice().forEach(t => {S}.loose.remove(t))")

    # Deck 4's vacuum: it swallows it and chokes, dead, no fright; alive again once she has left.
    b.eval(f"(v => {{ v.sprite.x = {x_of(150) + 150}; v.dir = 1; v.speed = 0; }})({S}.vacuums[0])")
    throw(x_of(150), D4)
    b.wait_for(f"!{S}.vacuums[0].alive", timeout=5)
    b.shot("throw-vacuum")
    ok &= check(not loose() and b.state()["tangerines"] == 2, "deck 4's vacuum swallows it", loose())
    vx = b.eval(f"{S}.vacuums[0].sprite.x")
    b.teleport(vx, D4)
    wait(0.5)
    ok &= check(b.state()["mode"] == "play", "choked, it frightens nobody", b.state())
    b.teleport(x_of(150), D5)
    wait(0.3)
    ok &= check(b.eval(f"{S}.vacuums[0].alive"), "and it is going again once she has left the deck")
    b.eval(f"{S}.vacuums[0].speed = 40")

    # A gull at the pool: one comes down for it and goes off with it.
    g = f"{S}.world.foodGulls.gull_pool"
    # (From the deck past them, facing back: short of them is the pool.)
    gx1 = b.eval(f"{g}.def.x1")
    throw(gx1 + 150, D11, face=-1)
    # (Its fruit is the one it took; `up` is its flight off with it: there is no `fed` since e4f719c.)
    b.wait_for(f"{g}.fruit", timeout=6)
    ok &= check(b.eval(f"!!{g}.fruit"), "a gull at the pool comes down for it", b.eval(f"{g}.state"))
    wait(0.5)
    b.shot("throw-gull")
    b.wait_for(f"!{g}.fruit && {g}.state === 'up' && {g}.loot.visible", timeout=5)
    ok &= check(not loose() and b.state()["tangerines"] == 2, "and goes off with it", loose())

    # The piñata, by a lob from under it (it hangs in a small room past a wall): down it comes, two
    # for one (three until 2026-12-12: one went to deck 9's first balcony).
    pin = f"{S}.world.breakables.find(t => t.id === 'sec_pinata')"
    px = b.eval(f"{pin}.x")
    throw(px - 34, D12, lob=True)
    b.wait_for(f"{pin}.done", timeout=5)
    wait(0.4)
    b.shot("throw-pinata")
    ok &= check(b.eval(f"{S}.save.broken.includes('sec_pinata')"), "a lob brings the piñata down")
    ok &= check(b.eval(f"{S}.tangerines.filter(t => t.id.startsWith('tan_12_pinata')).length") == 2,
                "and its two tangerines are there", b.eval(f"{S}.tangerines.map(t => t.id).filter(i => i.startsWith('tan_12'))"))

    # Bumbot at his first spot: he bats it straight back to her, and his beat is what it was.
    cat = f"{S}.cats.find(c => c.name === 'bb1')"
    cx, cf = b.eval(f"[{cat}.sprite.x, {cat}.floor]")
    # (From outside his sight, 200 px: nearer, the near-catch begins. A lob, up onto the pass's counter where he is.)
    throw(cx - 216, cf, lob=True)
    b.wait_for(f"{cat}.batting", timeout=5)
    vx = b.eval(f"(t => t ? t.img.body.velocity.x : 0)({S}.loose.all[0])")
    b.shot("throw-bumbot")
    ok &= check(vx < -50, "Bumbot bats it straight back to her", vx)
    ok &= check(not b.eval(f"{cat}.gone"), "and stays at his spot")
    b.wait_for(f"{S}.loose.all.length === 0 || {S}.loose.all[0].resting", timeout=5)
    hold_until(b, "right", lambda st: b.eval(f"{cat}.gone"), timeout=6)
    ok &= check(b.eval(f"{cat}.gone"), "walking up to him, the near-catch goes as it always did")

    # The gull with Bumbot's owl toy on the promenade's wall light (§4 2.1, thing 4): it keeps its place
    # as she walks under it; her cry sends it up with the owl; a throw in a jump, or a lob from about 2 m, is
    # caught, the owl drops to the deck under its beak, and E takes it (the thing to find).
    G = f"{S}.world.movers.find(m => m.def?.id === 'gull_owl')"
    owl = f"{S}.world.things.find(t => t.id === 'keep_owl')"
    gx = b.eval(f"{G}.def.x")
    b.wait_for(f"{S}.mode === 'play'", timeout=12)        # (the near-catch above played out)
    b.teleport(gx - 120, D6, "promenade")
    wait(0.4)
    ok &= check(not b.eval(f"{owl}.pick.visible"), "the owl gull: the owl in its beak, none on the deck")
    hold_until(b, "right", lambda st: st["x"] > gx + 20, timeout=4)
    ok &= check(b.eval(f"{G}.rise") == 0, "it keeps its light as she walks under it", b.eval(f"{G}.rise"))
    b.eval(f"{S}.save.tangerines = 3; {S}.refreshHud()")
    b.tap("d")
    wait(0.4)
    ok &= check(b.eval(f"{G}.rise") > 0 and not b.eval(f"{G}.gone"), "her cry sends it up, the owl kept", b.eval(f"{G}.rise"))
    b.wait_for(f"{G}.rise === 0", timeout=8)
    # A throw in a jump (the user, 2026-11-20): 1.5 m short, F as she rises; a second F in the same jump
    # throws nothing; she flies on; the gull catches it.
    b.teleport(gx - 72, D6, "promenade")
    wait(0.4)
    b.eval(f"{S}.player.setFlipX(false); {S}.save.tangerines = 3; {S}.refreshHud()")
    b.key("space", True)
    wait(0.2)
    b.key("space", False)
    b.tap("f", 0.05)
    air = b.eval(f"[{S}.player.anims.currentAnim?.key, !{S}.player.body.blocked.down, {S}.throwing?.air]")
    b.tap("f", 0.05)
    ok &= check(air == ["her-airtoss", True, True], "F in a jump: her throw in the air, and she flies on", air)
    b.wait_for(f"{G}.gone", timeout=3)
    ok &= check(b.state()["tangerines"] == 2, "one throw a jump: a second F threw nothing", b.state())
    b.wait_for(f"!{G}.fall && !{G}.away", timeout=4)
    b.shot("throw-owl")
    ok &= check(b.eval(f"{S}.save.flags.includes('owl_dropped')") and b.eval(f"{owl}.pick.visible")
                and abs(b.eval(f"{owl}.pick.y") - D6) < 1, "the gull catches it: the owl drops to the deck",
                b.eval(f"[{owl}.pick.x, {owl}.pick.y, {owl}.pick.visible]"))
    # (Again, by a lob from the deck about 2 m off: the gull put back as it was.)
    b.eval(f"(g => {{ g.gone = false; g.away = null; g.fall = null; g.rise = 0; {S}.save.flags = {S}.save.flags.filter(f => f !== 'owl_dropped');"
           f" g.sprite.setVisible(true).setAlpha(1); g.pose('gull-perched'); g.sprite.setPosition(g.def.x, g.def.y); g.thing.pick.setVisible(false); }})({G})")
    b.wait_for(f"{S}.mode === 'play' && {S}.player.body.blocked.down", timeout=3)
    b.teleport(gx - 117, D6, "promenade")
    wait(0.4)
    b.eval(f"{S}.player.setFlipX(false)")
    b.key("up", True)
    b.tap("f")
    b.key("up", False)
    b.wait_for(f"{G}.gone", timeout=3)
    b.wait_for(f"!{G}.fall && !{G}.away", timeout=4)
    ok &= check(b.eval(f"{S}.save.flags.includes('owl_dropped')") and abs(b.eval(f"{owl}.pick.y") - D6) < 1,
                "or a lob from the deck: caught, the owl drops", b.eval(f"[{owl}.pick.x, {owl}.pick.y, {owl}.pick.visible]"))
    b.teleport(b.eval(f"{owl}.x") - 6, D6, "promenade")
    wait(0.3)
    b.tap("e")
    wait(0.4)
    ok &= check("keep:cat:owl" in b.eval(f"{S}.save.keeps"), "and E takes it", b.eval(f"{S}.save.keeps"))
    return ok


def scenario_throw__sardines(b):
    """The sushi chef's tin of sardines (§4 2.1, thing 7; deck 12): his cloud shows a tangerine once she is near;
    E with none, it hops, nothing else; E with one, she hands it over with a bow, he takes it over his case and hands
    her Bumbot's tin (one tangerine fewer, his cloud gone); again, a lob that reaches him is caught, and he sets the
    tin on his case for E to take."""
    S = "window.__ship"
    C = f"{S}.world.people.byId.amb_sushi_chef"
    tin = f"{S}.world.things.find(t => t.id === 'keep_sardines')"
    b.open("?reset&play&at=sushi")
    cx = b.eval(f"{C}.x")
    b.teleport(cx - 200, D12)
    wait(0.3)
    ok = check(not b.eval(f"{C}.bubbleItems[0].visible"), "the sushi chef's cloud: not from afar")
    b.teleport(cx + 30, D12)
    wait(0.4)
    ok &= check(b.eval(f"{C}.bubbleItems[0].visible"), "near him, his cloud shows a tangerine",
                b.eval(f"{C}.bubbleItems[1].texture.key"))
    b.eval(f"{S}.save.tangerines = 0; {S}.refreshHud()")
    b.tap("e")
    wait(0.5)
    got = b.eval(f"[{S}.mode, {S}.save.keeps.slice(), {C}.state]")
    ok &= check(got[0] == "play" and "keep:cat:sardines" not in got[1], "E with no tangerine: nothing but his cloud's hop", got)
    b.eval(f"{S}.save.tangerines = 2; {S}.refreshHud()")
    b.tap("e")
    b.wait_for(f"{S}.save.keeps.includes('keep:cat:sardines')", timeout=10)
    ok &= check(b.eval(f"{S}.save.keeps.includes('keep:cat:sardines')") and b.state()["tangerines"] == 1,
                "E with one: handed over, the tin is hers, one tangerine fewer", [b.eval(f"{S}.save.keeps"), b.state()["tangerines"]])
    b.shot("sardines-given")
    b.wait_for(f"{S}.mode === 'play' && {C}.state === 'idle'", timeout=6)
    ok &= check(not b.eval(f"{C}.bubbleItems[0].visible") and not b.eval(f"{tin}.pick.visible"),
                "his cloud gone, no tin on the counter")
    # Again, by a lob from the floor about a metre off his front: caught, the tin set on his case.
    b.eval(f"{S}.save.keeps = []; {S}.save.flags = {S}.save.flags.filter(f => !f.startsWith('sushi')); {S}.world.refresh()")
    b.teleport(cx - 45, D12)
    wait(0.4)
    b.eval(f"{S}.player.setFlipX(false); {S}.save.tangerines = 3; {S}.refreshHud()")
    b.key("up", True)
    b.tap("f")
    b.key("up", False)
    b.wait_for(f"{S}.save.flags.includes('sushi')", timeout=3)
    ok &= check(b.eval(f"{S}.save.flags.includes('sushi')"), "a lob that reaches him: caught")
    b.wait_for(f"{S}.save.flags.includes('sushi_tin')", timeout=8)
    b.shot("sardines-counter")
    # (Bumbot's flamingo since 2026-12-02: it lies on the case's top, `level`, its legs hanging 7 px down its end, `hang`.)
    top, foot = b.eval(f"{tin}.level"), b.eval(f"{tin}.pick.y")
    ok &= check(b.eval(f"{tin}.pick.visible") and abs(top - (D12 - 40)) < 1 and abs(foot - top - 7) < 1,
                "the tin set on his case's top", [top, foot, D12 - 40])
    b.wait_for(f"{C}.state === 'idle'", timeout=4)
    b.teleport(b.eval(f"{tin}.x"), D12)
    wait(0.3)
    b.tap("e")
    wait(0.4)
    ok &= check("keep:cat:sardines" in b.eval(f"{S}.save.keeps"), "and E takes it", b.eval(f"{S}.save.keeps"))
    return ok


def scenario_throw__funnel(b):
    """A tangerine thrown at the funnel's gulls (part 5): rolled off the funnel's top it bounces down the stairway's
    treads (it fell straight through them before) and lies on one; a gull comes down to it only once it lies still,
    stands on its tread, and goes off with it; thrown the other way, out of their reach, it lies on the top."""
    S = "window.__ship"
    W = f"{S}.world.story.funnelWind"
    b.open("?reset&play&at=funnel")
    wait(0.5)
    b.eval(f"{W}.taker = {{}}")     # (the gulls held off at first: where does it go by itself?)
    b.eval(f"{S}.save.tangerines = 3; {S}.refreshHud(); {S}.player.setFlipX(true)")
    b.tap("f")
    b.wait_for(f"{S}.loose.all[0]?.resting", timeout=8)
    t = b.eval(f"(t => [t.img.x, t.img.y + 3])({S}.loose.all[0])")
    # (By its whole width: its middle a px past a tread's edge, it still lies on that tread, not on the next one 9 px lower; 2026-12-17.)
    tops = [q for q in (b.eval(f"{S}.treadTop({t[0] + dx})") for dx in (-4, 0, 4)) if q is not None]
    top = min(tops, key=lambda q: abs(t[1] - q), default=None)
    ok = check(top is not None and abs(t[1] - top) <= 3 and t[1] < D12 - 100, "off the top, it bounces down the stairway and lies on a tread", (t, top))
    b.eval(f"{W}.taker = null")
    ok &= check(wait_js(b, f"!!{W}.taker", 4), "a gull comes down to it")
    b.wait_for(f"{W}.taker?.sprite.frame.name === 'gull-perched'", timeout=4)
    g = b.eval(f"(g => [g.sprite.x, g.sprite.y])({W}.taker)")
    ok &= check(abs(g[1] - b.eval(f"{S}.treadTop({g[0]})")) <= 2, "and stands on a tread, not in a step", g)
    b.shot("throw-funnel-gull")
    ok &= check(wait_js(b, f"!{W}.taker && !{S}.loose.all.length", 6), "and goes off with it")
    # The other way, out of their reach: it lies on the funnel's top.
    b.eval(f"{W}.quietUntil = 0; {S}.player.setFlipX(false)")
    b.tap("f")
    b.wait_for(f"{S}.loose.all[0]?.resting", timeout=8)
    wait(1.0)
    ok &= check(b.eval(f"{S}.loose.all.length") == 1 and not b.eval(f"!!{W}.taker"), "thrown away from them, it lies on the top, untouched")
    return ok


def scenario_throw__tip(b):
    """A tangerine thrown at Bumbot on the tip of the bow (part 5): one rolling at him sends him back along the deck,
    away from it, and once he is cornered at the tip it sends him darting past her; a lob over his head that lands
    behind him and rolls away does nothing (he went after it before)."""
    S = "window.__ship"
    T = f"{S}.world.story"
    b.open("?reset&play&at=bow&did=sunset")
    wait(0.5)
    Mo = b.eval(f"{S}.world.data.finale.mooring")
    cat = lambda: b.eval(f"Math.round({T}.tipCat.x)")
    b.teleport(Mo["catX"] + 250, Mo["y"])
    wait(0.3)
    her = b.state()["x"]
    b.eval(f"{S}.save.tangerines = 3; {S}.refreshHud(); {S}.player.setFlipX(true)")
    b.tap("f")
    ok = check(wait_js(b, f"{T}.tip.spooks >= 1", 3), "a roll at him: he backs off")
    b.wait_for(f"!{T}.tip.busy", timeout=3)
    ok &= check(cat() < Mo["catX"] - 40, "along the deck, away from it", cat())
    ok &= check(wait_js(b, f"{T}.tip.spooks >= 2", 3), "it rolls on at him, cornered")
    wait(1.5)
    ok &= check(cat() > her + 60, "he darts past her", (cat(), her))
    b.open("?reset&play&at=bow&did=sunset")
    wait(0.5)
    b.teleport(Mo["catX"] + 150, Mo["y"])
    wait(0.3)
    b.eval(f"{S}.save.tangerines = 3; {S}.refreshHud(); {S}.player.setFlipX(true)")
    b.key("up", True)
    b.tap("f")
    b.key("up", False)
    b.wait_for(f"{S}.loose.all[0]?.resting", timeout=4)
    ok &= check(b.eval(f"{S}.loose.all[0].img.x") < cat() and b.eval(f"{T}.tip.spooks") == 0,
                "a lob over his head, landing behind him: he takes no notice", (b.eval(f"{S}.loose.all[0].img.x"), cat()))
    return ok


def scenario_deck4(b):
    """Region 1's decks filled (docs/plan-three-uses.md §4.2; step 4): deck 4's suitcase (a bump),
    the dog's lead (held back, never a fright; hopped), its three fetches and the tennis ball, the
    the two pillows (the climb's shelf gone, a picture in its place, 2026-12-09; the feather taken on deck 7's air hockey table with E);
    deck 5's wool in the knitter's basket, her flag at the desk, a sliding paper (a slip); the
    HUD's counts, each from its first find."""
    S, W = "window.__ship", "window.__ship.world"
    b.open("?reset&play&cards=all")

    def keeps():
        return b.eval(f"{S}.save.keeps.slice()")

    # The suitcase: walked into, a bump.
    R = f"{W}.movers.find(m => m.def?.id === 'haz_suitcase_4')"
    b.eval(f"{R}.phase = 0")
    b.teleport(exact_x(36), D4)
    s = hold_until(b, "right", lambda st: st["mode"] != "play", timeout=6)
    ok = check(s["mode"] == "scripted", "the suitcase: walked into, a bump", s)
    # (6a: she rides it off too, the user, 2026-11-16.)
    ok &= check(b.eval(f"!!{S}.worldLayer.list.find(o => o.texture?.key === 'her-mishaps')"), "6a: walked into, she rides it off")
    b.wait_for(f"{S}.mode === 'play'", timeout=12)

    # 6b: rolled into her back as she stands facing its way, whatever she carries (1.2a): she rides it to the
    # end of its roll, it tips her off, and she is back at her checkpoint with it in its place.
    G = f"{S}.worldLayer.list.find(o => o.texture?.key === 'her-mishaps')"
    b.eval(f"{R}.phase = Math.PI / 2 - 0.35")
    b.teleport(b.eval(f"{R}.mid - {R}.half * Math.cos(Math.PI / 2 - 0.35)") + 26, D4)
    b.eval(f"{S}.player.setFlipX(false)")
    b.wait_for(f"{S}.mode === 'scripted'", timeout=6)
    ok &= check(b.eval(f"{S}.lastMishap?.id") == "6b" and b.eval(f"!!{G} && !{R}.sprite.visible && !{S}.player.visible"),
                "6b: rolled into her back, she rides it (her with it in one picture; its own hidden)",
                b.eval(f"[{S}.lastMishap?.id, {G}?.anims.currentAnim?.key]"))
    b.wait_for(f"{G}?.anims.currentAnim?.key === 'gag-suitcase-tip'", timeout=8)
    ok &= check(abs(b.eval(f"{G}.x") - b.eval(f"{R}.def.x1")) < 2, "6b: tipped off at the end of its roll",
                (b.eval(f"{G}.x"), b.eval(f"{R}.def.x1")))
    b.wait_for(f"{S}.mode === 'play'", timeout=8)
    ok &= check(b.eval(f"!{G} && {R}.sprite.visible && {S}.player.visible && !{R}.parked"),
                "6b: back at her checkpoint, the suitcase in its place")
    # 6c: standing facing it as it rolls at her: she rides it off too, turned round onto it.
    b.eval(f"{R}.phase = Math.PI / 2 - 0.35; {S}.player.setFlipX(true)")
    b.teleport(b.eval(f"{R}.mid - {R}.half * Math.cos(Math.PI / 2 - 0.35)") + 50, D4)
    b.eval(f"{S}.player.setFlipX(true)")
    b.wait_for(f"{S}.mode === 'scripted'", timeout=6)
    ok &= check(b.eval(f"{S}.lastMishap?.id") == "6c" and b.eval(f"!!{G} && !{G}.flipX"),
                "6c: rolled into her front, she rides it off the way it was going",
                b.eval(f"[{S}.lastMishap?.id, {G}?.flipX]"))
    b.wait_for(f"{S}.mode === 'play'", timeout=12)

    # The dog's lead where it lies on the carpet: run into with no tangerine, she trips and falls flat
    # (a fright: the user, 2026-11-16); hopped, nothing.
    F = f"{W}.movers.find(m => m.def?.id === 'haz_dog_4')"
    # (The dog forward of its owner's door: aft of it, two metres on, is a bulkhead's wall, which its
    # lead stops short of.)
    ok &= check(b.eval(f"{F}.range().hi < {F}.def.x + {F}.def.reach"), "the lead stops short of the bulkhead's wall",
                b.eval(f"[{F}.def.x, {F}.range()]"))
    b.eval(f"(f => {{ f.dog.x = f.def.x - 120; f.go('sit', 60000); }})({F})")
    wait(0.3)
    sag = b.eval(f"{F}.sag().x")
    b.teleport(sag - 60, D4)
    s = hold_until(b, "right", lambda st: st["x"] > sag + 30 or st["mode"] != "play", timeout=3)
    ok &= check(s["mode"] == "scripted" and b.eval(f"{S}.player.anims.currentAnim?.key").startswith("her-tripfall"),
                "run into the lead with none on her: she trips and falls flat", (sag, s, b.eval(f"{S}.player.anims.currentAnim?.key")))
    b.wait_for(f"{S}.player.anims.currentAnim?.key === 'her-dazed-lie'", timeout=3)
    ok &= check(True, "dazed where she fell, butterflies over her head")
    # The dog comes and licks her face: her and it in one picture, its own sprite and her hidden,
    # the lead to its collar there; her checkpoint after it (the dog's together clips, 2026-11-17).
    b.wait_for(f"{F}.state === 'licking'", timeout=5)
    ok &= check(b.eval(f"!!{F}.lickGag && {F}.lickGag.anims.currentAnim?.key === 'gag-dog-lick' && {F}.dog.sprite.alpha === 0"
                       f" && !{S}.player.visible && {S}.mode === 'scripted'"),
                "the dog licks her face (one picture of the two; she waits for it)")
    b.wait_for(f"{S}.mode === 'play'", timeout=8)
    ok &= check(b.eval(f"!{F}.lickGag && {F}.dog.sprite.alpha === 1 && {S}.player.visible"),
                "back at her checkpoint, the dog its own again")
    # With tangerines on her too (every hit since 1.2a; the user, 2026-11-17 first for this one): down and back to her
    # checkpoint, and she keeps them all.
    b.eval(f"(f => {{ f.dog.x = f.def.x - 120; f.go('sit', 60000); }})({F})")
    b.eval(f"{S}.save.tangerines = 3; {S}.refreshHud()")
    b.teleport(sag - 60, D4)
    wait(0.6)
    s = hold_until(b, "right", lambda st: st["x"] > sag + 30 or st["mode"] != "play", timeout=3)
    ok &= check(s["mode"] == "scripted" and b.eval(f"{S}.player.anims.currentAnim?.key").startswith("her-tripfall")
                and s["tangerines"] == 3,
                "with tangerines on her too: she falls flat, and none flies out", (s, b.eval(f"{S}.player.anims.currentAnim?.key")))
    b.wait_for(f"{S}.mode === 'play'", timeout=8)
    ok &= check(b.state()["tangerines"] == 3, "back at her checkpoint with all three", b.state())
    b.eval(f"{S}.save.tangerines = 0; {S}.refreshHud()")
    b.eval(f"(f => {{ f.dog.x = f.def.x - 120; f.go('sit', 60000); }})({F})")
    b.teleport(sag + 60, D4)
    wait(0.3)
    b.key("left", True)
    wait(0.12)
    b.tap("space", 0.25)
    wait(0.7)
    b.key("left", False)
    s = b.state()
    ok &= check(s["x"] < sag and s["mode"] == "play", "hopped, no trip", (sag, s))
    b.shot("deck4-dog")

    # Her cry: it runs to its owner and round her legs (their picture: the dog and the lead in it),
    # stands tied, unwinds, and trots off; no trip on the lead all the while.
    b.eval(f"(f => {{ f.dog.x = f.def.x - 90; f.go('sit', 60000); }})({F})")
    b.teleport(b.eval(f"{F}.def.x") - 150, D4)
    wait(0.4)
    b.eval(f"{S}.save.tangerines = 3; {S}.tryCry({S}.time.now)")
    b.wait_for(f"{F}.state === 'tied'", timeout=6)
    ok &= check(b.eval(f"{F}.together && {F}.dog.sprite.alpha === 0 && {F}.owner.sprite.anims.currentAnim?.key === 'people-dogowner-tied'"
                       f" && {F}.flatUntil === Infinity"),
                "her cry: the dog winds the lead round its owner's legs (their picture), nothing to trip on")
    b.wait_for(f"{F}.state === 'walk'", timeout=10)
    ok &= check(b.eval(f"!{F}.together && {F}.dog.sprite.alpha === 1 && {F}.flatUntil === 0"),
                "unwound, the dog trots off, the lead its own again")

    # Three fetches: each brought back to her, hers again; then the tennis ball.
    for i in range(3):
        b.eval(f"(f => {{ f.go('sit', 0); f.dog.x = f.def.x + 40; }})({F})")
        b.teleport(b.eval(f"{F}.def.x") - 140, D4)
        wait(0.4)
        b.eval(f"{S}.save.tangerines = 3; {S}.player.setFlipX(false)")
        b.tap("f")
        b.wait_for(f"{F}.fetches > {i}", timeout=8)
        wait(0.4)
        ok &= check(b.state()["tangerines"] == 3, f"fetch {i + 1}: brought back to her and hers again", b.state())
    # (Her toss: out of her pocket, held out, a lob to her chest: about two seconds.)
    b.wait_for(f"{S}.save.keeps.includes('keep:cat:ball')", timeout=5)
    ok &= check("keep:cat:ball" in keeps(), "three fetches, and the owner tosses her the tennis ball", keeps())

    # The feather toy on Entourage's air hockey table on deck 7 (since 2026-12-09, the user: it had been on this climb's shelf),
    # mirrored, its cord off the table's forward end: taken with E from the floor.
    K = f"{W}.things.find(t => t.id === 'keep_feather')"
    ok &= check(b.eval(f"{K}.pick.flipX && !{K}.high"), "the feather lies mirrored on the air hockey table, to be had from the floor")
    b.teleport(b.eval(f"{K}.x") - 10, D7)
    wait(0.3)
    b.tap("e")
    wait(0.3)
    ok &= check("keep:cat:feather" in keeps(), "the feather taken with E", keeps())

    # The climb's shelf gone, a picture in its place (the user, 2026-12-09); the two pillows stay, a hop onto them.
    b.open("?reset&play&cards=all")
    ok &= check(b.eval(f"!{W}.solids.some(t => t.id === 'climb_1') && {W}.solids.some(t => t.id === 'climb_0')"), "no shelf; the pillows stay")
    ok &= check(b.eval(f"!!{W}.things.find(t => t.id === 'prop_pic_4')?.items?.[0]?.visible"), "the picture hangs in the shelf's place")
    px = b.eval(f"{W}.solids.find(t => t.id === 'climb_0').x")
    b.teleport(px - 40, D4)
    wait(0.3)
    b.key("space", True)
    hold_until(b, "right", lambda st: st["x"] >= px - 2, timeout=1.5)
    wait(0.25)
    b.key("space", False)
    wait(0.5)
    heights = [round(D4 - b.state()["y"])]
    ok &= check(heights == [10], "a hop onto the two pillows", heights)
    b.eval(f"{W}.take({W}.things.find(t => t.id === 'keep_feather'))")      # (the feather, deck 7's now, for the HUD's counts below)
    wait(0.3)
    b.shot("deck4-climb")

    # Deck 5: the wool, her flag; the HUD's counts.
    ok &= check(b.eval("window.__ship.hud.state().her") == "", "her count is not shown before her first find")
    for tid, what in (("keep_wool", "keep:cat:wool"), ("keep_flag", "keep:her:flag")):
        b.teleport(b.eval(f"{W}.things.find(t => t.id === '{tid}').x"), D5)
        wait(0.3)
        b.tap("e")
        wait(0.3)
        ok &= check(what in keeps(), f"{tid}: taken with E", keeps())
    hud = b.eval("window.__ship.hud.state()")
    hud = {k: hud[k] or None for k in ("cat", "her", "him")} | {"order": hud["order"]}
    ok &= check(hud == {"cat": "2/8", "her": "1/4", "him": None, "order": ["cat", "her"]},
                "the HUD counts each kind from its first find, in the order found", hud)
    b.shot("deck4-hud")

    # The paper round (the user, 2026-11-16 and 17): a paper sliding at a steady speed right to her
    # foot; at her heel she sits with it over her head (4b), at her front she goes down on her belly
    # with it on her back (4a), standing or not; the paper is the one in her gag, the world's gone.
    P = f"{W}.movers.find(m => m.def?.id === 'haz_papers_5')"
    GAG = f"{S}.worldLayer.list.find(o => o.texture?.key === 'her-mishaps')"
    def paper_hit(face_right, label):
        b.wait_for(f"{S}.mode === 'play'", timeout=10)
        b.eval(f"(p => {{ p.x = p.def.x0; p.dir = 1; p.next = 0; p.until = 0; p.papers.forEach(q => q.img.destroy()); p.papers = []; }})({P})")
        b.teleport(b.eval(f"{P}.def.doors[1]") - 40, D5)
        wait(0.2)
        b.eval(f"{S}.player.setFlipX({'false' if face_right else 'true'})")
        b.wait_for(f"{P}.papers.some(q => q.img.x > {S}.player.x - 90)", timeout=12)
        x1 = b.eval(f"{P}.papers[0].img.x"); wait(0.1); x2 = b.eval(f"{P}.papers[0]?.img.x ?? 0")
        hx = b.eval(f"{S}.player.x")
        b.wait_for(f"{S}.mode !== 'play'", timeout=4)
        got = b.eval(f"[{S}.lastMishap?.id, {GAG}?.anims.currentAnim?.key, Math.round({GAG}?.x - {hx}), {P}.papers.length]")
        b.shot(f"deck4-{label}")
        return got, x2 - x1
    got, step = paper_hit(True, "paper-behind")
    ok &= check(150 < step * 10 < 330, "a paper slides at a steady speed as it nears her (px/s)", round(step * 10))
    ok &= check(got[0] == "4b" and got[1] == "gag-paper-behind" and abs(got[2]) <= 4 and got[3] == 0,
                "at her heel as she stands: she sits, the paper over her head; the world's own gone", got)
    b.wait_for(f"{S}.mode === 'play'", timeout=8)
    ok &= check(not b.eval(f"!!{GAG}"), "back at her checkpoint, the gag's picture gone")
    got, _ = paper_hit(False, "paper-front")
    ok &= check(got[0] == "4a" and got[1] == "gag-paper-front" and abs(got[2]) <= 4 and got[3] == 0,
                "at her front as she stands: she slips too, on her belly, the paper on her back", got)
    b.wait_for(f"{S}.mode === 'play'", timeout=8)

    # One lying at its door, not yet taken in: walked onto, the same fall.
    b.eval(f"(p => {{ p.x = p.def.x0; p.dir = 1; p.next = 0; p.until = 0; }})({P})")
    door = b.eval(f"{P}.def.doors[1]")
    b.teleport(door + 150, D5)
    b.wait_for(f"{P}.papers.some(q => q.door === {door} && q.done)", timeout=15)
    b.teleport(door - 30, D5)
    s = hold_until(b, "right", lambda st: st["mode"] != "play", timeout=2)
    got = b.eval(f"[{S}.lastMishap?.id, {GAG}?.anims.currentAnim?.key]")
    ok &= check(s["mode"] == "scripted" and got == ["4a", "gag-paper-front"],
                "a paper lying at its door, not yet taken in: walked onto, on her belly", (s["mode"], got))
    b.wait_for(f"{S}.mode === 'play'", timeout=8)

    # The breakfast round: a plate taken in at a door, the trolley wheeled on; walked into, a fright.
    B = f"{W}.movers.find(m => m.def?.id === 'haz_breakfast_5')"
    # (Watching from past her second door, clear of the first paper round's end at 42 m.)
    b.teleport(b.eval(f"{B}.doors()[1]") + 120, D5)
    b.wait_for(f"{B}.state === 'serving'", timeout=30)
    served = b.eval(f"{B}.i")
    b.wait_for(f"{B}.state === 'push' && {B}.i !== {served}", timeout=30)
    ok &= check(True, "the breakfast round: a tray taken in, the trolley wheeled on to the next door")
    b.eval(f"{B}.until = {S}.time.now + 60000")
    # (From the side away from her trolley: ahead of her while she wheels it, behind her otherwise.)
    side = b.eval(f"{B}.state === 'push' ? -{B}.dir : {B}.dir")
    b.teleport(b.eval(f"{B}.x") + side * 60, D5)
    wait(0.3)
    s = hold_until(b, "left" if side > 0 else "right", lambda st: st["mode"] != "play", timeout=3)
    ok &= check(s["mode"] == "scripted", "walked into, the breakfast stewardess drops her tray: a fright", s)
    b.wait_for(f"{S}.mode === 'play'", timeout=8)
    b.eval(f"{B}.until = 0")

    # A tangerine thrown to the steward: caught, and eaten from his hand, bite by bite.
    b.eval(f"(k => {{ k.x = k.def.x1 - 20; k.dir = -1; k.until = 0; }})({P})")
    b.teleport(b.eval(f"{P}.x") - 45, D5)
    wait(0.4)
    b.eval(f"{S}.save.tangerines = 3; {S}.player.setFlipX(false)")
    b.tap("f")
    b.wait_for(f"{P}.eating", timeout=5)
    ok &= check(not b.eval(f"{S}.loose.all.length") and b.eval(f"{P}.p.sprite.anims.currentAnim?.key").endswith("bite"),
                "a tangerine thrown to the steward: he eats it", b.eval(f"{P}.p.sprite.anims.currentAnim?.key"))
    b.wait_for(f"!{P}.eating", timeout=8)
    return ok


def scenario_overboard(b):
    b.open("?reset&play")
    b.teleport((col(255) - 1) * TILE - 30, D6)  # deck 6's open aft terrace, just inside the railing
    b.key("right", True)
    wait(0.4)  # up against the railing first: the terrace is only a metre deep
    b.key("space", True)
    wait(0.5)
    b.key("space", False)
    wait(0.6)
    b.key("right", False)
    b.wait_for("window.__ship.mode === 'scripted'", timeout=4)  # a long drop: the hull stands two decks above the sea
    wait(0.6)
    b.shot("overboard")
    s = b.state()
    ok = check(s["mode"] == "scripted", "jumping the stern railing goes overboard", s)
    wait(2.5)
    s = b.state()
    ok &= check(s["mode"] == "play", "she comes back afterwards", s)
    return ok


# --- The progression (§6.1, docs/build-plan.md step 0) --------------------------------------------
# `golden` walks the intended route through every lock built so far; `sweep` tries every lock from
# the wrong side. Both grow with each step of the build.

def save_list(b, name):
    return b.eval(f"window.__ship.save.{name}.slice()")


def go(b, deck, m, route="inside"):
    """Teleport, but only within a region she has already opened: the golden path never skips a lock."""
    n = region_at(deck, m, route)
    assert n in save_list(b, "regions"), f"golden: deck {deck} at {m} m is region {n}, not open yet"
    b.teleport(x_of(m), floor_y(deck))


def alert(b):
    return b.eval("window.__ship.alert.visible && window.__ship.alert.text") or ""


def hints_shown(b):
    """The hints that came, in order, while the plate is skipped (`window.__skipHints`)."""
    return b.eval("window.__ship.world.hintLog || []")


def hint_up(b):
    """The hint on the plate now, or None."""
    return b.eval("window.__ship.world.hintShown || null")


# A way roped or chained off says nothing over her: she shrugs and its sign lights up (the user, 2026-11-24). What
# stopped her in the last 3 s: the sign's words (`lastBlocked` in the ship scene), else "".
def blocked(b):
    return b.eval("(() => { const s = window.__ship, l = s.lastBlocked; return l && s.time.now - l.at < 3000 ? l.text : ''; })()") or ""


def flight_feet(name):
    """A core flight's foot and top as (x, y): `stairs-<core>-<d>-<d+1>`."""
    _, core, d, _ = name.split("-")
    d = int(d)
    left, right = col(CORES[core][0]) * TILE + 4 * TILE, col(CORES[core][0]) * TILE + 15 * TILE
    x0, x1 = (left, right) if d % 2 == 0 else (right, left)
    return (x0, floor_y(d)), (x1, floor_y(d + 1))


def climb(b, name, seconds=2.6):
    (x0, y0), _ = flight_feet(name)
    b.teleport(x0, y0)
    b.hold("up", seconds)
    return b.state()


def door_open(b, name):
    return b.eval(f"window.__ship.bulkheads.find(d => d.id === '{name}').open")


def use_door(b, deck, m, side):
    """E at a door in a wall across the deck, from the bow side (-1) or the stern side (1)."""
    b.teleport(exact_x(m) + side * 16, floor_y(deck))
    b.tap("e")
    wait(0.15)
    return door_open(b, f"part-door-{deck}-{m:g}")


def take_card(b, card):
    deck, m, _ = CARD_SPOTS[card]
    go(b, deck, m)
    b.tap("e")
    wait(0.2)
    return card in save_list(b, "cards")


def flags(b):
    return save_list(b, "flags")


def route(b):
    return b.eval("window.__ship.route")


def wait_flag(b, flag, timeout=12):
    """A scene sets its flag when it is over."""
    end = now() + timeout
    while now() < end:
        if flag in flags(b) and b.state()["mode"] == "play":
            return True
        wait(0.2)
    return False


def room(b, name):
    return b.eval(f"(r => ({{ x0: r.def.x0, floor: r.floor, doors: r.doors }}))(window.__ship.world.rooms['{name}'])")


def hold_until(b, keys, cond, timeout=10):
    """Holds keys until `cond(state)`; the state it stopped at."""
    keys = [keys] if isinstance(keys, str) else keys
    for k in keys:
        b.key(k, True)
    end = now() + timeout
    s = b.state()
    while now() < end and not cond(s):
        wait(0.05)
        s = b.state()
    for k in keys:
        b.key(k, False)
    return s


def climb_post(b, m, side, deck_y):
    """The grip socks up a lone post (2026-12-03: the wall jump is gone): stood `side` of the post at `m` (-1 forward),
    facing it, ↑ and Space; the state once she is back in play (on what it holds up)."""
    b.teleport(exact_x(m) + side * 11, deck_y)
    b.eval(f"window.__ship.player.setFlipX({'true' if side > 0 else 'false'})")
    wait(0.3)
    b.key("up", True)
    b.key("space", True)
    wait(0.05)
    b.key("space", False)
    s = hold_until(b, [], lambda s: s["mode"] == "play" and s["y"] < deck_y - 60, 4)
    b.key("up", False)
    wait(0.3)
    return b.state()


# --- A walk as a player (docs/fill-method.md, step 1): real keys only, nothing set by hand ------------------------
HER = """(() => { const s = window.__ship, p = s.player, w = s.world, a = p.anims.currentAnim;
    return { x: p.x, y: p.y, m: Math.round((p.x - 480) / 4.8) / 10, mode: s.mode, vx: Math.round(p.body.velocity.x),
             down: !!(p.body.blocked.down || p.body.touching.down), carry: w.carry ? w.carry.kind : null,
             hit: s.lastMishap ? s.lastMishap.id : null, anim: a ? a.key : '', frame: p.frame ? String(p.frame.name) : '', route: s.route,
             door: (d => d ? d.id : null)(s.bulkheads.find(d => !d.open && Math.abs(p.y - d.floor) <= 4 && Math.abs(p.x - d.x) <= 24)),
             bubble: s.bubble && s.bubble.visible ? s.bubble.text : '', now: Math.round(s.time.now) }; })()"""


def her(b):
    """Where she is and what has just happened to her: for a walk played with real keys."""
    return b.eval(HER)


def walk_to(b, deck, m, hops=(), waits=(), excuse=(), limit=60, each=None, hop_s=0.3, live_hops=()):
    """She runs along this deck to `m` as a player would, with real keys: E at a shut door across the deck in her way;
    a jump at each take-off metre of `hops`, the way held through it; at each (metre, condition in JS, seconds) of
    `waits` she stops until the condition holds; "Excuse me!!!" (D) at anyone of `excuse` (people's ids) 90 px ahead of
    her and in her way; a jump at each thing of `live_hops` that moves, (its x in px as JS, how many px short of it). `each(b, state)` every twentieth of a second (a recording). Returns "" once she is there, else
    why not: "hit: <mishap>", "lost: <load>", "left the deck at <m>", "stalled at <m>", "waited at <m>", "time at <m>".
    (Metres are exact px here, `exact_x`: `x_of` is a tile's middle, 8 px on.)"""
    b.eval("window.__ship.lastMishap = null")
    s = her(b)
    d = 1 if exact_x(m) > s["x"] else -1
    key = "right" if d > 0 else "left"
    load, target, lane = s["carry"], exact_x(m), s["route"]
    hops, waits = sorted(hops, key=lambda v: v * d), sorted(waits, key=lambda v: v[0] * d)
    end, still, cried, jump_until, hopped = now() + limit, 0.0, 0.0, 0.0, 0.0
    b.key(key, True)
    try:
        while now() < end:
            wait(0.05)
            s = her(b)
            if each:
                each(b, s)
            if s["hit"]:
                return f"hit: {s['hit']} at {s['m']}"
            if load and s["carry"] != load:
                return f"lost: {load} at {s['m']}"
            # (Off the lane she set out on: down a hatch into a room, off a deck's end.)
            if s["route"] != lane or (s["mode"] == "play" and s["down"] and abs(s["y"] - floor_y(deck)) >= 60):
                return f"left the deck at {s['m']} ({s['route']}, {round(12 - (s['y'] - 416) / 144)})"
            # (On this deck: within half a deck of its floor. The theatre's stage is a step up.)
            if abs(s["y"] - floor_y(deck)) < 60 and (s["x"] - target) * d >= 0:
                return ""
            if jump_until and now() >= jump_until:
                b.key("space", False)
                jump_until = 0.0
            if hops and (s["x"] - exact_x(hops[0])) * d >= 0:
                hops.pop(0)
                b.key("space", True)
                jump_until = now() + hop_s
            for where, short in live_hops:
                gap = (b.eval(where) - s["x"]) * d
                if 0 < gap < short and s["down"] and now() - hopped > 0.8:
                    b.key("space", True)
                    jump_until, hopped = now() + hop_s, now()
            if waits and (s["x"] - exact_x(waits[0][0])) * d >= 0:
                at, cond, secs = waits.pop(0)
                b.key(key, False)
                if not wait_js(b, cond, secs):
                    return f"waited at {s['m']}: {cond}"
                b.key(key, True)
                still = 0.0
            if s["door"]:
                b.tap("e")
                still = 0.0
            for pid in excuse:
                who = b.eval(f"(p => p && p.on && !p.aside && !p.busy ? p.x : null)(window.__ship.world.people.byId['{pid}'])")
                if who is not None and 0 < (who - s["x"]) * d < 90 and now() - cried > 1.0:
                    b.tap("d")
                    cried = now()
            still = still + 0.05 if s["mode"] == "play" and abs(s["vx"]) < 5 else 0.0
            if still > 2.5:
                return f"stalled at {s['m']}"
        return f"time at {s['m']}"
    finally:
        b.key(key, False)
        b.key("space", False)


def stairs_to(b, deck, at=None, limit=8):
    """Up or down the flight she stands at the foot or the head of, to `deck`. `at` (px): that end of the flight; she
    steps to within its reach first (`PLAYER.stairsBoardReach`, 10 px), by short taps."""
    for _ in range(40):
        dx = (at - b.eval("window.__ship.player.x")) if at is not None else 0
        if abs(dx) < 6:
            break
        b.tap("right" if dx > 0 else "left", 0.03)
        wait(0.1)
    # (One flight at a time, the key let go on the frame she steps off it: held a moment longer she is on the next
    # flight, which starts where this one ends.)
    there = lambda s: s["y"] == floor_y(deck) and s["mode"] == "play"
    s = b.state()
    while not there(s):
        step = floor_y(round(12 - (s["y"] - 416) / 144) + (1 if floor_y(deck) < s["y"] else -1))
        key = "up" if step < s["y"] else "down"
        b.key(key, True)
        end = now() + limit
        while now() < end and not (s["y"] == step and s["mode"] == "play"):
            wait(FRAME)
            s = b.state()
        b.key(key, False)
        if not (s["y"] == step and s["mode"] == "play"):
            return False
    return True


def into_the_shaft(b, jump=True):
    """By the laundry cart parked at the shaft's mouth (the linen room): up onto its rim (`jump`), down on hands and
    knees and forward, into the shaft."""
    if jump:
        b.hold(["left", "space"], 0.4)
        wait(0.5)
    b.key("down", True)
    wait(0.2)
    b.key("left", True)
    ok = wait_js(b, "window.__ship.route === 'duct'", 3)
    b.key("left", False)
    b.key("down", False)
    return ok


def through_the_shaft(b, limit=90):
    """Forward along the shaft to its end and out through its last grille: her state once she stands on deck 8."""
    shaft_crawl(b, lambda q: q["route"] == "inside" and q["mode"] == "play" and q["y"] == D8, limit)
    wait(0.3)
    return b.state()


def shaft_crawl(b, done, limit=90):
    """Forward along the shaft as a player goes past its gusts and its spiders (src/world/shaftwind.js): stopped at a joint while it
    blows, stopped short of a spider that hangs, under it as the wind drops; until `done(q)`. Whether she got there."""
    W, left, end = "window.__ship.world.shaftWind", False, now() + limit
    ask = (f"(() => {{ const w = {W}, s = window.__ship, [p, t] = w.phase(); return {{ p, t, x: s.player.x, y: s.player.y, mode: s.mode,"
           f" route: s.route, joint: w.joint(), sp: w.spiders.map(k => [k.x, k.down]) }}; }})()")
    ok = False
    while now() < end:
        q = b.eval(ask)
        if done(q):
            ok = True
            break
        go = q["p"] == "calm" or (q["p"] == "tell" and q["joint"] is None)
        ahead = [s for s in q["sp"] if s[0] < q["x"] + 12]
        if ahead and q["p"] == "calm" and q["x"] - max(ahead)[0] <= 112:
            sx, down = max(ahead)
            free = 1.78 - q["t"] if down == 0 else 0
            go = (q["x"] - sx + 14) / 88 + 0.1 < free
        if go != left:
            b.key("left", go)
            left = go
        wait(1 / 30)
    b.key("left", False)
    return ok


def scenario_golden(b):
    """The whole route, the gangway to the catch, every lock opened the intended way (step 0 of
    docs/build-plan.md): teleports only within regions she has opened, the mechanics with real keys."""
    b.open("?reset&play")
    ok = check(save_list(b, "regions") == [1] and save_list(b, "cards") == [], "starts in region 1 with no cards",
               save_list(b, "regions"))
    # Region 1: the guest stairs up are roped off; the crew trunk wants the Deck card.
    s = climb(b, "stairs-forward-5-6", 0.6)
    ok &= check(s["y"] == D5 and person(b, "amb_search_5")["on"], "the forward stairs 5-6 are shut, the security officer on them", s)
    go(b, 4, 125)
    # (A lock's message is not shown again within 0.9 s, `lockedUntil`: the stairs' was just shown.)
    b.wait_for("window.__ship.time.now >= (window.__ship.lockedUntil || 0)", 2)
    b.tap("e")
    wait(0.15)
    ok &= check("Deck" in alert(b), "the midships crew trunk wants the Deck card", alert(b))
    # Near-catch 1 at the Seven Seas: the scream, and the dash is hers.
    t0 = b.state()["tangerines"]
    b.tap("d")
    ok &= check(not b.state()["lunging"] and b.state()["tangerines"] == t0 and not b.eval("window.__ship.bubble.visible"),
                "before she has seen him D does nothing", b.state())
    go(b, 5, 244)
    b.hold("right", 1.6)
    ok &= check(wait_flag(b, "bb1"), "near-catch 1 at the Seven Seas' pass", flags(b))
    ok &= check("dash" in save_list(b, "verbs"), "the lunge is learned there", save_list(b, "verbs"))
    ok &= check(lunch_for_the_officer(b), "his lunch carried to the gangway officer: the Deck card")
    # Region 2: up the crew trunk into Bliss.
    go(b, 4, 125)
    b.tap("e")
    b.hold("up", 5.0)
    b.hold("right", 0.6)
    ok &= check(2 in save_list(b, "regions"), "with it, up the trunk to deck 6: region 2 opens", b.state())
    # The Gdańsk winter swimmers' badge, by her first look through the promenade's binoculars: without it she does not
    # swim (the user, 2026-12-03), and deck 11's first pool is on her way to near-catch 5.
    assert region_at(6, 101.2, "promenade") in save_list(b, "regions"), "golden: the binoculars are not open yet"
    b.teleport(x_of(101.2), floor_y(6), "promenade")
    wait(0.4)
    b.tap("e")
    ok &= check(wait_flag(b, "morsow", 6), "the binoculars on the promenade: the winter swimmers' badge", flags(b))
    s = climb(b, "stairs-forward-5-6", 2.6)
    ok &= check(s["mode"] == "stairs", "and the forward stairs' rope is gone", s)
    # The Library's aft door stays shut until Bumbot bolts through it (near-catch 2).
    shut = not use_door(b, 6, 194, -1)
    ok &= check(shut and "QUIET" in blocked(b), "the Library's aft door is roped off", blocked(b))
    go(b, 6, 188.5)
    b.hold("right", 1.5)
    ok &= check(wait_flag(b, "bb2"), "near-catch 2 at the return trolley", flags(b))
    ok &= check(use_door(b, 6, 194, -1), "then the aft door opens")
    b.hold("right", 1.2)
    ok &= check(3 in save_list(b, "regions"), "region 3 beyond it", b.state())
    # Region 3: the stage, near-catch 3; the card; the trunk from Bliss up to deck 9.
    go(b, 6, 242.5)
    hold_until(b, "right", lambda s: s["mode"] == "scripted", 6)
    ok &= check(wait_flag(b, "bb3", 16), "near-catch 3 on the stage", flags(b))
    ok &= check(pills_for_the_stage_manager(b), "his pills from his cabin on deck 4: the Entertainment card")
    go(b, 6, 118)
    b.tap("e")
    b.hold("up", 7.5)
    s = b.state()
    ok &= check(s["mode"] == "trunk" and s["y"] == D9, "the red trunk from Bliss climbs to deck 9", s)
    b.hold("right", 0.6)
    ok &= check(4 in save_list(b, "regions"), "region 4: deck 9's corridor", b.state())
    # Region 4: the steward's trolley, heaped with pillows, fills the corridor; behind it through the family's cabins, crawling
    # through the children's fort (learned there); pushed forward past his three doors (2026-12-13; the corridor is region4's).
    b.teleport(exact_x(177.4), D9)
    b.hold("right", 1.6)
    s = b.state()
    ok &= check(s["x"] < exact_x(181.5), "the steward and his trolley fill the corridor", s)
    b.hold(["right", "space"], 0.7)
    ok &= check(b.state()["x"] < exact_x(181.5), "and can't be hopped", b.state())
    wait(0.5)
    linen = b.eval("window.__ship.rooms.find(r => r.route === 'linen').door")
    b.teleport(linen, D9)
    b.tap("e")
    wait(0.15)
    ok &= check("Housekeeping" in alert(b) and route(b) == "inside", "the linen room's crew door wants the Housekeeping card", alert(b))
    wait(0.5)
    ok &= check(through_the_family_fort(b) and "crawl" in save_list(b, "verbs"), "round him through the family's cabins: crawling is learned at the fort", b.state())
    ok &= check(push_the_round(b)[-1] == 2 and "cart_free" in flags(b), "pushed forward past his three doors, the trolley is empty", b.state())
    ok &= check("hk" in save_list(b, "cards"), "the steward's thanks: the Housekeeping card", save_list(b, "cards"))
    s = hold_until(b, "left", lambda s: s["x"] < exact_x(171), 3)
    ok &= check(s["x"] < exact_x(171), "and she goes on forward at once, past where he stood", s)
    b.teleport(linen, D9)
    b.tap("e")
    wait(0.8)
    ok &= check(route(b) == "linen", "with it, into the linen room")
    # The laundry cart in her way: pushed forward up to his shelf it wakes him (near-catch 4); the
    # cart on to the shaft's mouth, in from its rim, the shaft to its end, the drop into deck 8.
    b.hold("left", 0.9)
    b.tap("e")
    ok &= check(b.state()["mode"] == "push", "E at the laundry cart's end: she takes hold", b.state())
    b.key("left", True)
    ok &= check(wait_flag(b, "bb4"), "near-catch 4 on the bottle shelf: he is gone into the shaft", flags(b))
    ok &= check("crawl" in save_list(b, "verbs"), "crawling is hers")
    ok &= check(wait_flag(b, "cart_linen", 8), "the laundry cart pushed to the shaft's mouth", b.state())
    b.key("left", False)
    ok &= check(into_the_shaft(b), "from the cart's rim, on hands and knees, into the shaft", b.state())
    s = through_the_shaft(b)
    ok &= check(route(b) == "inside" and s["y"] == D8 and 5 in save_list(b, "regions"),
                "out of its last grille, down into deck 8 forward: region 5", s)
    # Region 5: the lobby door opens from inside; the forward stairs go on up to deck 11.
    ok &= check(use_door(b, 8, 74, -1), "deck 8's lobby door opens from the corridor")
    (x0, y0), _ = flight_feet("stairs-forward-8-9")
    b.teleport(x0, y0)
    b.hold("up", 9.5)
    s = b.state()
    ok &= check(s["y"] == D11 and 6 in save_list(b, "regions"), "up the forward stairs to deck 11: region 6", s)
    # Region 6: the socks; near-catch 5 drains the pool; the hatch into deck 10.
    go(b, 11, 89.19)
    b.tap("e")
    wait(0.2)
    ok &= check("socks" in save_list(b, "verbs"), "the grip socks, in the gym")
    go(b, 11, 126)
    wait(0.8)
    ok &= check(b.state()["mode"] == "swim", "the first pool: she swims", b.state())
    hold_until(b, "right", lambda s: s["mode"] == "scripted", 8)
    ok &= check(wait_flag(b, "bb5", 16), "near-catch 5, from the water at the pool's rim", flags(b))
    ok &= check("drain" in flags(b), "and the pool drains")
    s = hold_until(b, [], lambda s: s["mode"] == "play" and s["y"] == D11 + 32, 8)
    ok &= check(s["mode"] == "play" and s["y"] == D11 + 32, "she is left standing in the empty tank", s)
    b.teleport(js(b, "window.__ship.world.data.hatchPool.x"), D11 + 32)
    wait(0.3)
    b.tap("e")
    s = hold_until(b, [], lambda s: s["mode"] == "play" and s["y"] == D10, 8)
    ok &= check(s["y"] == D10, "the hatch in its floor: down its ladder, and out of deck 10's hallway's ceiling", s)
    # Region 8: with the socks, up the sun cover's post at the Great Outdoors (↑ and Space), along it to deck 12.
    s = climb_post(b, 233, 1, D11)
    ok &= check(s["y"] < D11 - 100, "↑ and Space at the sun cover's post: she climbs it onto the canvas", s)
    # (Up the cover to the rail's foot, however long that takes: a jump begun short of it meets the
    # rail's side. Then over the rail early in a lull of the terrace's gusts: a jump in one falls short.
    # The lull is waited for at 223 m, out of the end rail's gull's reach (2.6 m of 219.15): waited for at the rail's foot,
    # she lingered by it more than 2 s whenever the lull was far, and it dived and took her tangerine as she jumped (gag
    # 20), one run in three under six browsers once the binoculars' badge (main, 2026-12-03) moved her arrival's phase.)
    hold_until(b, "left", lambda s: s["x"] < exact_x(223), 6)
    wait_js(b, "(window.__ship.time.now / 1000) % window.__ship.world.data.topdeck.terrace.gust.every < 0.6", 9)
    hold_until(b, "left", lambda s: s["x"] < exact_x(220) + 9, 3)
    b.hold(["left", "space"], 0.8)
    b.hold("left", 0.5)
    s = b.state()
    ok &= check(s["y"] == D12 and 8 in save_list(b, "regions"), "along the cover and over the rail: deck 12, region 8", s)
    # The engineer's coffee; then the ladder to the roof, the funnel's stairway in the lulls of its
    # wind, the top, the horn.
    b.teleport(LADDER_X, D12)
    b.hold("up", 0.6)
    ok &= check(b.state()["mode"] == "play" and "CREW ONLY" in blocked(b), "the technical ladder is chained off: the engineer wants his coffee", blocked(b))
    wait(1.0)
    ok &= check(coffee_for_the_engineer(b), "a hot coffee carried up past Teppanyaki's flares: he drinks it and unhooks the ladder's chain", flags(b)[-3:])
    wait(0.4)
    b.teleport(LADDER_X, D12)
    b.hold("up", 3.0)
    # (Off the ladder's top to the stairway's foot: until she is there, not for a time.)
    foot = b.eval("window.__ship.world.data.funnel.foot[0]")
    hold_until(b, "right" if b.state()["x"] < foot else "left", lambda s: abs(s["x"] - foot) < 6, 3)
    top = b.eval("window.__ship.world.data.funnel.y")
    gust = "window.__ship.world.story.funnelGusts.phase(window.__ship.time.now)"
    b.eval("(w => { w.def.swoop = 1000; w.nextAt = Infinity; })(window.__ship.world.story.funnelWind)")     # (the gulls are region8's own test)
    end = now() + 60
    # (Until she has stepped off its top, not only reached its height: on the clock stepped the look
    # comes the very frame she is level with it, still on the last step.)
    while now() < end and not ((s := b.state())["y"] <= top and s["mode"] == "play"):
        b.key("up", b.eval(gust) == "calm")
        wait(0.05)
    b.key("up", False)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["y"] == top, "up the funnel's stairway to its top", s)
    b.teleport(b.eval("window.__ship.world.data.topdeck.funnel.hornX") - 4, top)
    wait(0.3)
    b.tap("e")
    ok &= check(wait_flag(b, "horn", 20), "the horn, and what it sets off", flags(b))
    ok &= check(take_card(b, "off"), "the Officer's card, dropped on the sun deck")
    lady = b.eval("window.__ship.world.data.topdeck.lady.x")
    b.teleport(lady + 100, D12)
    hold_until(b, "left", lambda s: s["x"] < lady + 40, 3)
    b.tap("e")
    wait(0.2)
    ok &= check("parasol" in save_list(b, "verbs"), "and the parasol, at the empty sunbed")
    b.eval("window.__ship.lockedUntil = 0")
    # Region 9: the cake clears the forward lobby; down the bow with the gold card to the bridge.
    ok &= check(not use_door(b, 12, 82, 1), "Champs' door to the forward lobby is still shut: the wedding", alert(b))
    ok &= check(cake_for_the_planner(b), "the wedding cake from Cagney's to the planner: the party goes into the chapel", flags(b)[-3:])
    ok &= check(use_door(b, 12, 82, 1), "and Champs' door opens")
    b.hold("left", 1.0)
    ok &= check(9 in save_list(b, "regions"), "region 9: deck 12's forward lobby", b.state())
    _, (x1, y1) = flight_feet("stairs-forward-11-12")
    b.teleport(x1, y1)
    b.hold("down", 1.0)
    ok &= check(b.state()["mode"] == "stairs", "the forward stairs down from deck 12 are clear of the party", b.state())
    go(b, 10, 78)
    ok &= check(use_door(b, 10, 74, 1), "the gold card opens the officers' corridor")
    b.hold("left", 0.8)
    b.teleport(exact_x(40) + 16, D10)
    b.tap("e")
    wait(0.2)
    ok &= check(door_open(b, "bridge-door"), "and the bridge's door")
    hold_until(b, "left", lambda s: s["mode"] == "scripted", 8)
    b.key("left", False)
    ok &= check(wait_flag(b, "bb6", 20), "near-catch 6 on the bridge", flags(b))
    ok &= check("alarm" in flags(b), "the alarm")
    # Region 10 and the end: the hatch, the sunset, the glide down to the bow, the catch, home.
    ok &= check(out_of_the_hatch(b) and 10 in save_list(b, "regions"), "up the hatch's ladder to the balcony forward of the spa: the sunset", b.state())
    s = glide_to_the_bow(b)
    ok &= check(s["mode"] == "play" and s["y"] == D7 and s["x"] < x_of(21), "the parasol carries her down to the mooring deck", s)
    b.shot("golden-bow")
    ok &= check(catch_him(b), "at the tip of the bow, standing still: the catch", (b.state(), flags(b)))
    wait(1.8)
    b.eval("window.__ship.lockedUntil = 0")
    s = hold_until(b, "right", lambda s: s["x"] > exact_x(27), 16)
    ok &= check(s["x"] > exact_x(27), "the mooring deck's door is open: into deck 7 with Bumbot in her arms", s)
    ok &= check(home_with_him(b), "cabin 8206: home, the win screen, and the game goes on", flags(b))
    b.shot("golden-end")
    return ok


def carrying(b):
    return b.eval("window.__ship.world.carry && window.__ship.world.carry.kind")


def person(b, pid):
    return b.eval(f"(p => p && ({{ x: Math.round(p.x), on: p.on, state: p.state, aside: !!p.aside }}))(window.__ship.world.people.byId['{pid}'])")


def take_lunch(b):
    """A tray of lunch from the Seven Seas' pass."""
    b.teleport(exact_x(249.3542) - 12, D5)
    b.tap("e")
    wait(0.2)
    return carrying(b) == "lunch"


def scenario_region1(b):
    """Region 1 (docs/build-plan.md, step 1): the officer's lunch past the waiter, his card, the
    porter, the luggage, the rival at his rope."""
    b.open("?reset&play")
    ok = check(person(b, "npc_officer")["on"] and b.eval("window.__ship.world.people.byId.npc_officer.bubbleItems[0].visible"),
               "the gangway officer shows what he wants: a tray")
    # The Seven Seas' pass: the lunch stands on its counter from the start, hers to take only once Bumbot has been at it.
    lunch = "window.__ship.world.things.find(t => t.id === 'src_lunch')"
    ok &= check(b.eval(f"{lunch}.items.every(i => i.visible) && !{lunch}.interact()"), "the lunch on the pass to see, not hers before the beat")
    go(b, 5, 244)
    b.hold("right", 1.6)
    ok &= check(wait_flag(b, "bb1"), "near-catch 1: he bolts from the pass")
    ok &= check(b.eval("window.__ship.tangerines.filter(t => t.id.startsWith('tan_5_bowl') && t.sprite.active).length") == 3,
                "three tangerines from the fruit bowl he knocked over")
    b.shot("region1-pass")
    ok &= check(take_lunch(b), "a tray of lunch from the pass")
    # Tray rules: a low hop, no trunk, no dash; the waiter spills it.
    b.hold("space", 0.5)
    top = b.eval("window.__ship.player.y")
    b.teleport(exact_x(240), D5)
    y0 = b.state()["y"]
    b.key("space", True)
    wait(0.22)
    lifted = y0 - b.state()["y"]
    b.key("space", False)
    wait(0.5)
    ok &= check(0 < lifted < 40 and carrying(b) == "lunch", "with a tray a jump is a low hop", lifted)
    b.eval("window.__ship.save.tangerines = 2")
    b.tap("d")
    ok &= check(not b.state()["lunging"] and b.eval("window.__ship.bubble.text") == "Excuse me!!!",
                "and there is no lunge: \"Excuse me!!!\"", b.eval("window.__ship.bubble.text"))
    waiter = person(b, "haz_waiter")
    b.eval("(p => { p.pausedUntil = 0; p.aside = false; })(window.__ship.world.people.byId.haz_waiter)")
    b.teleport(person(b, "haz_waiter")["x"] + 60, D5)
    b.hold("left", 0.8)
    wait(0.4)
    ok &= check(carrying(b) is None and b.state()["mode"] == "play", "the waiter bumps the tray out of her hands: a spill, no scare", b.state())
    b.shot("region1-spill")
    # At a table, serving its diner, he is out of the aisle: she slips past in front of him (2026-11-28).
    ok &= check(take_lunch(b), "the pass has another")
    b.teleport(person(b, "haz_waiter")["x"] + 300, D5)       # (people only move near her)
    WT = "window.__ship.world.people.byId.haz_waiter"
    b.eval(f"(p => {{ p.x = p.tables[0].x + 4; p.dir = -1; p.pausedUntil = 0; }})({WT})")
    ok &= check(wait_js(b, f"!!{WT}.serving && {WT}.busy && {WT}.serveSprite.visible && !{WT}.sprite.visible", 2),
                "the waiter serves a table's diner", person(b, "haz_waiter"))
    b.teleport(person(b, "haz_waiter")["x"] + 50, D5)
    b.hold("left", 0.9)
    ok &= check(carrying(b) == "lunch", "and she passes him with the tray")
    # The glimpse at the forward stairs, past the rival on them. From aft not through the lobby's door:
    # once she is through it (the user's A, 2026-12-11).
    go(b, 5, 84)
    hold_until(b, "left", lambda s: s["x"] <= 4432, timeout=3)
    ok &= check("glimpse1" not in flags(b), "from aft, not through the lobby's shut door", (b.state()["x"], flags(b)))
    b.tap("e")
    wait(0.6)
    hold_until(b, "left", lambda s: "glimpse1" in flags(b) or s["x"] < 4380, timeout=3)
    ok &= check("glimpse1" in flags(b), "a glimpse: his tail up the forward stairs, once she is through the door", flags(b))
    s = climb(b, "stairs-forward-5-6", 0.5)
    ok &= check(s["y"] == D5 and person(b, "amb_search_5")["state"] == "idle" and b.eval("window.__ship.lastBlocked?.text") == "",
                "no way past the security officer on them, the tray in her hands: he does not stir", person(b, "amb_search_5"))
    # Down the stairs with the tray, and to the officer.
    (x0, y0), _ = flight_feet("stairs-forward-4-5")
    _, (x1, y1) = flight_feet("stairs-forward-4-5")
    b.teleport(x1, y1)
    s = hold_until(b, "down", lambda s: s["y"] == D4 and s["mode"] == "play", 6)
    ok &= check(s["y"] == D4 and carrying(b) == "lunch", "stairs are fine with a tray", s)
    b.eval("(p => { p.x = p.walk.a; p.dir = -1; p.pausedUntil = window.__ship.time.now + 60000; })(window.__ship.world.people.byId.haz_porter)")
    b.teleport(exact_x(65.6) + 30, D4)
    b.tap("e")
    end = now() + 12
    while now() < end and "deck" not in save_list(b, "cards"):
        wait(0.2)
    ok &= check("deck" in save_list(b, "cards") and carrying(b) is None, "he eats, and hands her the Deck card", save_list(b, "cards"))
    wait(0.6)
    ok &= check(not b.eval("window.__ship.world.people.byId.npc_officer.bubbleItems[0].visible"), "his bubble is gone")
    b.shot("region1-card")
    # The porter's cart is a bump without a tray; hopped, it is nothing.
    b.eval("(p => { p.pausedUntil = 0; p.dir = 1; })(window.__ship.world.people.byId.haz_porter)")
    b.teleport(person(b, "haz_porter")["x"] + 90, D4)
    b.hold("left", 0.9)
    wait(0.2)
    ok &= check(b.state()["mode"] == "scripted" and "Oops" in alert(b), "the porter's cart: bumped", alert(b))
    wait(2.5)
    s = b.state()
    # (Her one checkpoint, the user, 2026-11-30: she passed the gangway's lamp with the lunch in her hands, so it is
    # still the galley's, where she took it.)
    gx = b.eval("window.__ship.checkpoints.find(c => c.id === 'cp_galley').x")
    ok &= check(s["mode"] == "play" and abs(s["x"] - gx) < 30 and s["y"] == D5, "and she is back at the galley's door, the lamp she lit before the lunch", s)
    # The luggage stack: hopped, or broken by the dash.
    b.teleport(exact_x(30) + 60, D4)
    b.hold("left", 0.8)
    ok &= check(b.state()["x"] > exact_x(30), "the luggage stack is in the way", b.state())
    b.eval("window.__ship.save.tangerines = 1")
    b.tap("d")
    b.hold("left", 0.6)
    ok &= check("haz_luggage_4" in save_list(b, "broken"), "the dash goes through it", save_list(b, "broken"))
    # A standing cart is hopped.
    b.teleport(exact_x(90) + 50, D4)
    b.hold("left", 0.5)
    ok &= check(b.state()["x"] > exact_x(90), "a room-service cart stands in the way", b.state())
    b.hold(["left", "space"], 0.7)
    ok &= check(b.state()["x"] < exact_x(90), "and is hopped", b.state())
    # The way on: the crew trunk opens with his card; the guest stairs stay roped.
    s = climb(b, "stairs-midship-5-6", 0.5)
    # (The cleaner stands on them since 2026-12-18: at their foot the shrug alone, no words, as in `region1.fill`.)
    last = b.eval("window.__ship.lastBlocked")
    ok &= check(s["y"] == D5 and bool(last) and last["shrug"] and not last["text"], "the midship stairs, the cleaner on them: no way up, a shrug", (s, last))
    go(b, 4, 125)
    b.tap("e")
    b.hold("up", 5.0)
    b.hold("right", 0.6)
    ok &= check(2 in save_list(b, "regions"), "up the crew trunk with the Deck card: region 2", b.state())
    return ok


def lunch_for_the_officer(b):
    """The first errand, start to end (the golden path's): a tray from the pass, to the gangway, his card."""
    if not take_lunch(b):
        return False
    b.eval("(p => { p.x = p.walk.a; p.dir = -1; p.pausedUntil = window.__ship.time.now + 60000; })(window.__ship.world.people.byId.haz_porter)")
    b.teleport(exact_x(65.6) + 30, D4)
    b.tap("e")
    end = now() + 12
    while now() < end and "deck" not in save_list(b, "cards"):
        wait(0.2)
    wait(0.8)
    return "deck" in save_list(b, "cards")


def enter_region2(b):
    """A save at region 2's door: near-catch 1 done, the Deck card, region 2 opened (as the golden
    path leaves it), so a region's own playtest need not replay the one before."""
    b.open("?reset&play")
    b.eval("(P => { P.setFlag('bb1'); P.setFlag('lunch'); P.open('cards', 'deck'); P.open('regions', 2); })(window.__ship.progress)")
    b.eval("window.__ship.cats.filter(c => c.flag === 'bb1').forEach(c => { c.gone = true; c.away = true; c.sprite.setVisible(false); })")
    wait(0.2)


def js(b, text):
    return b.eval(text)


def scenario_region1__seasons(b):
    """The Four Seasons redecorated (the user, 2026-12-15): its back one picture over the live sea, a window at every table; the
    tables on their old places with the grey velvet armchairs; the two cabinets at 12%; each diner between their armchair and
    its near arm, their table over both; the waiter's serve with none of its set's green left but the salad's."""
    S = "window.__ship"
    b.open("?reset&play&at=seasons", start=None)
    wait(0.5)
    x0 = exact_x(168)
    ok = check(js(b, f"(k => k && [k.x, k.y, k.width, k.height])({S}.worldLayer.list.find(o => o.texture?.key === 'seasons-room'))") == [x0, D5 - 128, 1248, 128], "the room is one picture")
    glass = js(b, "(() => { const c = document.createElement('canvas'), i = window.__ship.textures.get('seasons-room').getSourceImage(); c.width = i.width; c.height = i.height;"
                  " const g = c.getContext('2d'); g.drawImage(i, 0, 0); const d = g.getImageData(0, 0, i.width, i.height).data, P = window.__ship.cache.json.get('seasons').panes;"
                  " const n = P.map(() => 0); let out = 0; for (let y = 0; y < i.height; y++) for (let x = 0; x < i.width; x++) if (!d[(y * i.width + x) * 4 + 3]) {"
                  " const k = P.findIndex(([a, t, w, h]) => x >= a && x < a + w && y >= t && y < t + h); k < 0 ? out++ : n[k]++; } return [n, out]; })()")
    ok &= check(len(glass[0]) == 5 and min(glass[0]) > 5000 and glass[1] == 0, "its five windows are open to the sea, and nothing else of it", glass)
    put = js(b, f"{S}.worldLayer.list.filter(o => o.texture?.key === 'shipart' && Math.abs(o.depth - {S}.DEPTH.decor - 0.1) < 0.001 && o.x > {x0} && o.x < {x0 + 1248} && Math.abs(o.y - {D5}) < 4).map(o => [o.frame.name, Math.round(o.x - {x0}), o.flipX])")
    tables = sorted(x for f, x, _ in put if f.startswith("seas-table"))
    ok &= check(tables == [144, 355, 566, 778, 989], "the five tables on their old places", tables)
    chairs = sorted((x, flip) for f, x, flip in put if f == "velvet-chair")
    ok &= check(len(chairs) == 10 and all(flip == bool(i % 2) for i, (_, flip) in enumerate(chairs)), "a velvet armchair at each side of them, facing it", chairs)
    ok &= check({f for f, _, _ in put if f.startswith(("sideboard", "service-station"))} == {"sideboard-lt", "service-station-lt"}, "the two cabinets at 12%", put)
    for who in ("amb_7s_green", "amb_7s_burgundy"):
        layers = js(b, f"(p => [p.sprite.depth, p.coverPics.map(c => [c.frame.name, c.depth])])({S}.world.people.byId.{who})")
        ok &= check([c[0] for c in layers[1]] == ["velvet-chair-arm", "seas-table-flowers-w20"] and all(c[1] > layers[0] for c in layers[1]), f"{who}: the chair's near arm, then the table, in front", layers)
    green = js(b, "(() => { const c = document.createElement('canvas'), i = window.__ship.textures.get('waiter-serve').getSourceImage(); c.width = i.width; c.height = i.height;"
                  " const g = c.getContext('2d'); g.drawImage(i, 0, 0); const d = g.getImageData(0, 0, i.width, i.height).data; let n = 0;"
                  " for (let k = 0; k < d.length; k += 4) { const x = (k / 4) % i.width % 128, y = Math.floor(k / 4 / i.width) % 96;"
                  " if (d[k + 3] && d[k + 1] > d[k] + 20 && d[k + 1] > d[k + 2] + 20 && !(x >= 48 && x <= 66 && y >= 44 && y <= 67)) n++; } return n; })()")
    ok &= check(green == 0, "no green of its set left on the waiter", green)
    b.shot("region1-seasons")
    return ok


def scenario_region1__sevenseas(b):
    """The Seven Seas redecorated (the user, 2026-12-15): its back one picture over the live sea, a window at each of the six
    tables; every prop of the room at 12%, its two seated diners too and no more (they were washed twice at first, "too
    pale"); the host, in her way, in his own colours; the room's name over its wall."""
    S = "window.__ship"
    b.open("?reset&play&at=seas5", start=None)
    wait(0.5)
    x0 = exact_x(202)
    ok = check(js(b, f"(k => k && [k.x, k.y, k.width, k.height])({S}.worldLayer.list.find(o => o.texture?.key === 'sevenseas-room'))") == [x0, D5 - 128, 2336, 128], "the room is one picture")
    glass = js(b, "(() => { const c = document.createElement('canvas'), i = window.__ship.textures.get('sevenseas-room').getSourceImage(); c.width = i.width; c.height = i.height;"
                  " const g = c.getContext('2d'); g.drawImage(i, 0, 0); const d = g.getImageData(0, 0, i.width, i.height).data, P = window.__ship.cache.json.get('sevenseas').panes;"
                  " const n = P.map(() => 0); let out = 0; for (let y = 0; y < i.height; y++) for (let x = 0; x < i.width; x++) if (!d[(y * i.width + x) * 4 + 3]) {"
                  " const k = P.findIndex(([a, t, w, h]) => x >= a && x < a + w && y >= t && y < t + h); k < 0 ? out++ : n[k]++; } return [n, out]; })()")
    ok &= check(len(glass[0]) == 6 and min(glass[0]) > 3800 and glass[1] == 0, "its six windows are open to the sea, and nothing else of it", glass)
    put = js(b, f"{S}.worldLayer.list.filter(o => o.texture?.key === 'shipart' && Math.abs(o.depth - {S}.DEPTH.decor - 0.1) < 0.001 && o.x > {x0} && o.x < {x0 + 2336} && Math.abs(o.y - {D5}) < 4).map(o => [o.frame.name, Math.round(o.x - {x0})])")
    tables = sorted(x for f, x in put if f.startswith("seas-table"))
    ok &= check(len(tables) == 6 and all(abs(t - w) <= 1 for t, w in zip(tables, (318, 528, 740, 950, 1739, 1949))), "the six tables on their old places, a window behind each", tables)
    ok &= check(len(put) >= 22 and all(f.endswith("-lt") for f, _ in put), "every prop at 12%", put)
    people = js(b, f"(() => {{ const H = {S}.highlight, P = {S}.world.people.byId; return ['amb_7s_her', 'amb_7s_him'].map(k => H.figureLevel(P[k]).k); }})()")
    raw = js(b, "(() => ['seas_navy', 'seas_white'].map(w => { const s = window.__ship, p = s.world.people.byId[w === 'seas_navy' ? 'amb_7s_her' : 'amb_7s_him'].sprite, f = p.frame, c = document.createElement('canvas'); c.width = f.cutWidth; c.height = f.cutHeight;"
                " const g = c.getContext('2d'); g.drawImage(f.source.image, f.cutX, f.cutY, f.cutWidth, f.cutHeight, 0, 0, f.cutWidth, f.cutHeight); const d = g.getImageData(0, 0, c.width, c.height).data; let n = 0;"
                " for (let i = 0; i < d.length; i += 4) if (d[i + 3] && d[i] === 46 && d[i + 1] === 34 && d[i + 2] === 47) n++; return n; }))()")
    ok &= check(all(abs(k - 0.12) < 0.001 for k in people) and min(raw) > 20, "the two diners at 12%, once: the sheet's own colours under it", (people, raw))
    name = js(b, f"(o => o && o.depth)({S}.worldLayer.list.find(o => o.text === 'Seven Seas'))")
    back = js(b, f"{S}.worldLayer.list.find(o => o.texture?.key === 'sevenseas-room').depth")
    ok &= check(name and name > back, "the room's name over its wall", (name, back))
    b.shot("region1-sevenseas")
    return ok


def scenario_region1__excursion(b):
    """The Excursion Hall redecorated (the user, 2026-12-15): its back one picture over the live sea, three windows either side of
    Restaurant Reservations; the four posters each in the middle of their gilded frame; the flags, hers among them, on the
    padded counter's top; the small props at deck 5's 20%; the lit sign; what stood there before gone."""
    S = "window.__ship"
    b.open("?reset&play&at=hall5", start=None)
    wait(0.5)
    x0 = exact_x(110)
    ok = check(js(b, f"(k => k && [k.x, k.y, k.width, k.height])({S}.worldLayer.list.find(o => o.texture?.key === 'excursion-room'))") == [x0, D5 - 128, 1920, 128], "the hall is one picture")
    js(b, "(() => { const c = document.createElement('canvas'), i = window.__ship.textures.get('excursion-room').getSourceImage(); c.width = i.width; c.height = i.height;"
          " const g = c.getContext('2d'); g.drawImage(i, 0, 0); window.__hall = g.getImageData(0, 0, i.width, i.height); return 1; })()")
    glass = js(b, "(() => { const { data: d, width: W, height: H } = window.__hall, P = window.__ship.cache.json.get('excursion').panes;"
                  " const n = P.map(() => 0); let out = 0; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (!d[(y * W + x) * 4 + 3]) {"
                  " const k = P.findIndex(([a, t, w, h]) => x >= a && x < a + w && y >= t && y < t + h); k < 0 ? out++ : n[k]++; } return [n, out, P]; })()")
    ok &= check(len(glass[0]) == 9 and all(n == w * h for n, (_, _, w, h) in zip(glass[0], glass[2])) and glass[1] == 0, "its windows' nine panes are open to the sea, and nothing else of it", glass[:2])
    # A frame's bare mount round each poster: as wide on its left as on its right, within a px.
    posters = js(b, f"{S}.worldLayer.list.filter(o => o.texture?.key === 'shipart' && /^poster-/.test(o.frame.name) && o.x > {x0} && o.x < {x0 + 1920}).map(o => {{ const q = o.getBounds(); return [o.frame.name, q.x - {x0}, q.right - {x0}, q.bottom - {D5 - 128}]; }})")
    mount = js(b, "(P => P.map(([n, a, z, y]) => { const { data: d, width: W } = window.__hall, at = (x, r) => d.slice((r * W + x) * 4, (r * W + x) * 4 + 3), r = Math.round(y) - 10, A = Math.round(a), Z = Math.round(z);"
                  " const pale = x => { const c = at(x, r); return c[0] > 225 && c[2] > 195; }; let l = 0, k = 0; while (pale(A - 1 - l)) l++; while (pale(Z + k)) k++; return [n, l, k]; }))(" + json.dumps(posters) + ")")
    ok &= check(len(mount) == 4 and all(n.endswith("-w20") and 1 <= l <= 4 and abs(l - k) <= 1 for n, l, k in mount), "the four posters each in the middle of their frame", mount)
    flags = js(b, f"{S}.worldLayer.list.filter(o => /^flag-/.test(o.frame?.name || '') && o.x > {x0} && o.x < {x0 + 1920}).map(o => {{ const {{ data: d, width: W }} = window.__hall, x = Math.round(o.x - {x0}), y = Math.round(o.y - {D5 - 128}),"
                  " row = r => { const i = (r * W + x) * 4; return d[i] + d[i + 1] + d[i + 2]; }; return [o.frame.name, y, row(y - 2) < 260, row(y - 6) > 200]; })")
    ok &= check(len(flags) == 5 and any(f[0] == "flag-ua" for f in flags) and all(f[2] and f[3] for f in flags), "the five flags stand on the padded counter's dark top, hers among them", flags)
    put = js(b, f"{S}.worldLayer.list.filter(o => o.texture?.key === 'shipart' && Math.abs(o.depth - {S}.DEPTH.decor - 0.1) < 0.001 && o.x > {x0} && o.x < {x0 + 1920} && o.y > {D5 - 120} && o.y < {D5 + 4}).map(o => o.frame.name)")
    ok &= check(len(put) >= 9 and all(f.endswith("-w20") for f in put) and not [f for f in put if f.startswith(("desk-screen", "world-map"))], "the small props at 20%, the old desks and the map gone", put)
    sign = js(b, f"(o => o && [Math.round(o.x - {x0}), o.depth > {S}.worldLayer.list.find(k => k.texture?.key === 'excursion-room').depth])({S}.worldLayer.list.find(o => o.signText === 'SHORE EXCURSIONS'))")
    ok &= check(sign == [992, True], "the lit sign over Shore Excursions' counter", sign)
    b.teleport(exact_x(142.2), D5)
    wait(1)
    b.shot("region1-excursion")
    return ok


def cam_level(b):
    """How high the camera's middle is over her feet, px: 41.5 whenever she is on the ground (`CAMERA`, `keepLevel`)."""
    return round(b.eval("(s => s.player.y - s.cameras.main.scrollY - s.cameras.main.height / 2)(window.__ship)"), 1)


def scenario_deckshift(b):
    """From deck to deck on the stairs and in the lifts by the dim alone (the user, 2026-12-17, "without switching to the
    outside"; `updateDeckShift`): in every frame one deck is lit and the ship's side is nowhere brighter than at rest; on the
    stairs the camera stays on her deck till the light goes over; a core lift passes the decks between in the dark, a glass
    one lights each; the escape trunks door to door (the user, the same day); the camera over her as before at the end, let go on the stairs or the outside view opened there too."""
    S = "window.__ship"
    dim = float(re.search(r"const ROOM_DIM = ([\d.]+)", (ROOT / "src/scenes/ShipScene.js").read_text(encoding="utf8")).group(1))
    look = (f"(() => {{ const s = {S}, d = s.deckDim, p = s.player, c = s.cameras.main; const side = Math.max(...d.pieces.filter(q => q.x0 < p.x + 240 && q.x1 > p.x - 240)"
            f".map(q => Math.min(...q.keys.map(k => s.shellAlpha[k])) * (1 - {dim} * d.shown * q.dim)));"
            f" return [side, c.scrollY + c.height / 2, p.y, s.mode, [...new Set(Object.keys(s.shellAlpha).filter(k => s.shellAlpha[k] === 0).map(k => parseInt(k, 10)))], !!s.deckShift, c.followOffset.y]; }})()")

    def film(done, limit):
        out, end = [], now() + limit
        while now() < end:
            wait(1 / 60)
            out.append(js(b, look))
            if done(out[-1]):
                break
        return out

    b.open("?reset&play&at=scooter9", start=None)
    js(b, f"{S}.scareContact = () => false, 1")
    wait(0.8)
    rest = js(b, look)
    ok = check(rest[0] <= 1 - dim + 0.005, "at rest the ship's side round her is dark", rest)
    foot = js(b, f"{S}.flights.find(f => f.name === 'stairs-forward-9-10').bottom.x")
    for way, goal in (("up", 10), ("down", 9)):
        x = foot if way == "up" else js(b, f"{S}.flights.find(f => f.name === 'stairs-forward-9-10').top.x")
        b.teleport(x, floor_y(19 - goal))
        wait(0.6)
        b.key(way, True)
        f = film(lambda v: v[3] == "play" and abs(v[2] - floor_y(goal)) < 2, 4)
        b.key(way, False)
        ok &= check(f[-1][3] == "play" and max(v[0] for v in f) <= rest[0] + 0.005, f"{way} the stairs to deck {goal}: the ship's side never brighter than at rest", max(v[0] for v in f))
        still = [v for v in f if (v[2] > floor_y(10) + 60 if way == "up" else v[2] < floor_y(10) + 50)]
        ok &= check(len(still) > 20 and max(v[1] for v in still) - min(v[1] for v in still) < 14, "the camera on the deck she leaves until she is through its ceiling or its floor",
                    (len(still), max(v[1] for v in still) - min(v[1] for v in still)))
        ok &= check(all(len(v[4]) <= 1 for v in f) and f[0][4] == [19 - goal] and f[-1][4] == [goal] and not f[-1][5], "one deck lit at a time", [f[0][4], f[-1][4], f[-1][5]])
        ok &= check(f[-1][6] == rest[6], "and the camera over her as before", (f[-1][6], rest[6]))
        wait(0.4)
    # (The camera's level over the floor, one everywhere; the user, 2026-12-17: it came to rest 12 px low after every way up and
    # 12 px high after every way down.)
    b.teleport(foot, floor_y(9))
    wait(0.6)
    levels = [cam_level(b)]
    b.tap("space")
    wait(1.3)
    levels.append(cam_level(b))
    for way, goal in (("up", 10), ("down", 9)):
        b.key(way, True)
        film(lambda v: v[3] == "play" and abs(v[2] - floor_y(goal)) < 2, 4)
        b.key(way, False)
        wait(1.2)
        levels.append(cam_level(b))
    ok &= check(set(levels) == {41.5}, "the camera at one level over the floor: set down, after a jump, up and down again", levels)
    # Let go as the light goes over, turned back; the outside view from the stairs.
    b.teleport(foot, floor_y(9))
    wait(0.6)
    hold_until(b, "up", lambda s: s["y"] < floor_y(10) + 50, 3)
    f = film(lambda v: False, 0.7)
    ok &= check(f[-1][3] == "stairs" and f[-1][4] == [10] and abs(f[-1][1] - (floor_y(10) - rest[6])) < 14, "let go there she stands half out of deck 10's floor, the view on deck 10", f[-1])
    b.tap("o")
    wait(0.4)
    b.tap("o")
    wait(0.8)
    v = js(b, look)
    ok &= check(v[4] == [10] and v[0] <= rest[0] + 0.005, "back from the outside view the same", v)
    b.shot("deckshift-half")
    b.key("down", True)
    f = film(lambda v: v[3] == "play", 4)
    b.key("down", False)
    ok &= check(f[-1][3] == "play" and abs(f[-1][2] - floor_y(9)) < 2 and max(v[0] for v in f) <= rest[0] + 0.005 and f[-1][6] == rest[6], "turned back, down to deck 9 again", f[-1])
    # (The forward glass one is Bumbot's until his glimpse in it: src/world/story.js.)
    for name, between in (("lift-midship", []), ("lift-atrium-aft", [9])):
        x = js(b, f"{S}.lifts.find(l => l.id === '{name}').x")
        b.teleport(x, floor_y(8))
        wait(0.6)
        b.tap("e")
        b.wait_for(f"{S}.liftRun && {S}.liftRun.choosing", timeout=12)
        for _ in range(2):
            b.tap("up")
            wait(0.1)
        b.tap("e")
        f = film(lambda v: v[3] == "play", 6)
        lit = sorted({d for v in f for d in v[4]})
        ok &= check(f[-1][3] == "play" and lit == sorted([8, *between, 10]), f"{name}, deck 8 to 10: lit on the way", lit)
        ok &= check(max(v[0] for v in f) <= rest[0] + 0.005 and f[-1][6] == rest[6], "the ship's side never brighter than at rest", max(v[0] for v in f))
    # The escape trunks, every card hers: door to door, a deck with no door dark, the camera going on past it.
    b.open("?reset&play&cards=all&at=fill6", start=None)
    js(b, f"{S}.scareContact = () => false, 1")
    for name, a, z, lights in (("trunk-midships", 6, 4, [4, 5, 6]), ("trunk-magnums", 7, 9, [7, 9])):
        b.teleport(js(b, f"{S}.trunks.find(t => t.id === '{name}').x"), floor_y(a))
        wait(0.6)
        b.tap("e")
        wait(0.4)
        way = "up" if z > a else "down"
        b.key(way, True)
        f = film(lambda v: abs(v[2] - floor_y(z)) < 1, 6)
        b.key(way, False)
        lit = sorted({d for v in f for d in v[4]})
        ok &= check(abs(f[-1][2] - floor_y(z)) < 1 and lit == lights and max(v[0] for v in f) <= rest[0] + 0.005, f"{name}, deck {a} to {z}: lit on the way, the ship's side dark", (lit, max(v[0] for v in f)))
        dark = [v[1] for v in f if not v[4]]
        still = max((sum(1 for _ in g) for k, g in itertools.groupby(round(y) for y in dark)), default=0)
        ok &= check(still < 12, "the camera never stands still in the dark", still)
        wait(0.3)
        b.hold("right", 0.4)
        wait(0.6)
        v = js(b, look)
        ok &= check(v[3] == "play" and v[4] == [z] and not v[5] and v[6] == rest[6], "out of its door there as ever", v)
    # Taken back to her checkpoint out of a trunk and off the stairs.
    for x, e in ((js(b, f"{S}.trunks.find(t => t.id === 'trunk-midships').x"), True), (js(b, f"{S}.flights.find(f => f.name === 'stairs-midship-4-5').bottom.x"), False)):
        b.teleport(x, floor_y(5 if e else 4))
        wait(0.6)
        if e:
            b.tap("e")
            wait(0.4)
        b.hold("up", 0.9)
        was = b.state()["mode"]
        js(b, f"{S}.respawn(), 1")
        wait(1.5)
        v = js(b, look)
        ok &= check(was == ("trunk" if e else "stairs") and v[3] == "play" and len(v[4]) == 1 and not v[5] and v[6] == rest[6], f"back at her checkpoint from the {was}, the view hers", v)
    return ok & check(not b.errors, "no JavaScript errors", b.errors[:3])


def scenario_halls(b):
    """The stair and lift halls redecorated (the user, 2026-12-17): the same back in all twenty-seven, no picture twice in a
    staircase, each clear of the doors, boards and readers; a flight's pictures on the line she climbs, its rail in front of
    her and its steps behind; the lift's frame, doors and number; the discs' figures; a climb and a lift's doors in play."""
    S = "window.__ship"
    cores = {"forward": 74, "midship": 102, "aft": 194}
    b.open("?reset&play&at=golfer9", start=None)
    wait(0.8)
    L = f"{S}.worldLayer.list"
    rooms = js(b, f"{L}.filter(o => o.texture?.key === 'halls-room').map(o => [o.x, o.y + o.height])")
    ok = check(sorted(rooms) == sorted([exact_x(m), floor_y(d)] for m in cores.values() for d in range(4, 13)), "one back in each of the 27 halls", len(rooms))
    art = js(b, f"{L}.filter(o => o.texture?.key === 'halls-art').map(o => {{ const q = o.getBounds(); return [o.frame.name, q.x, q.y, q.right, q.bottom]; }})")
    ok &= check(len(art) > 100 and len({a[0] for a in art}) == len(art), "no picture hangs twice", len(art))
    boards = js(b, f"{S}.map.getObjectLayer('objects').objects.filter(o => /^directory-/.test(o.name)).map(o => [o.x, o.y - 90, o.x + o.width, o.y - 48])")
    hung = js(b, f"{L}.filter(o => o.texture?.key === 'reader' || /^exit-sign/.test(o.frame?.name || '')).map(o => {{ const q = o.getBounds(); return [q.x, q.y, q.right, q.bottom]; }})")
    apart = lambda p, q: p[2] <= q[0] or q[2] <= p[0] or p[3] <= q[1] or q[3] <= p[1]
    meet = [(a[0], q) for a in art for q in boards + hung if not apart(a[1:], q)] + [(p, q) for p in boards for q in hung if not apart(p, q)]
    ok &= check(len(boards) == 9 and not meet, "the pictures and the directory boards clear of each other, the card readers and the exit signs", meet[:3])
    fl = js(b, f"{S}.flights.filter(f => !f.horseshoe && !f.outside).map(f => [f.name, f.bottom.x, f.bottom.y, f.top.x, f.top.y])")
    pics = js(b, f"{L}.filter(o => /^flight-/.test(o.texture?.key || '')).map(o => [o.texture.key, o.x, o.y, o.depth])")
    D = js(b, f"(D => [D.stairs, D.playerBehind, D.balustrade])({S}.DEPTH)")
    right = [n for n, x0, y0, x1, y1 in fl for part, z in (("back", D[0]), ("front", D[2]))
             if [f"flight-{'up' if x1 > x0 else 'down'}-{part}{'-top' if part == 'front' and n.endswith('-12') else ''}", min(x0, x1) - 48, y0 - 172, z] not in pics]
    ok &= check(len(fl) == 24 and len(pics) == 48 and not right and D[0] < D[1] < D[2], "every flight's steps behind her and its rail before her, on its own line", right[:3])
    # Her foot's line against the steps as drawn: their first px under it, at points along each of the two pictures.
    js(b, "(() => { window.__steps = {}; for (const w of ['up', 'down']) { const c = document.createElement('canvas'), i = window.__ship.textures.get(`flight-${w}-back`).getSourceImage();"
          " c.width = i.width; c.height = i.height; const g = c.getContext('2d'); g.drawImage(i, 0, 0); window.__steps[w] = g.getImageData(0, 0, i.width, i.height); } return 1; })()")
    gaps = js(b, "['up', 'down'].map(w => { const { data: d, width: W, height: H } = window.__steps[w], out = []; for (let x = 60; x < 212; x += 4) { const k = (x - 48) / 176, line = 172 - 144 * (w === 'up' ? k : 1 - k);"
                 " let y = 0; while (y < H && d[(y * W + x) * 4 + 3] < 255) y++; out.push(Math.round(y - line)); } return [Math.min(...out), Math.max(...out)]; })")
    ok &= check(all(-11 <= lo and hi <= 5 for lo, hi in gaps), "the steps under the line she climbs, within a step", gaps)
    # (The user, 2026-12-17: the steps "garbled", no two alike, and the rail of the flight below across the next one's first steps.)
    from PIL import Image
    art = {w: {k: Image.open(ROOT / f"assets/ship/halls/flight-{w}-{k}.png").convert("RGBA") for k in ("back", "front", "front-top")} for w in ("up", "down")}
    one = lambda w, i: art[w]["back"].crop((x := 48 + 11 * i - 7 if w == "up" else 224 - 11 * i - 6, 172 - 9 * i, x + 14, 176 - 9 * i)).tobytes()
    ok &= check(all(len({one(w, i) for i in range(1, 16)}) == 1 for w in art), "its fifteen steps all the same picture")
    over = {k: sum(art[w][k].crop((0, 0, 240, 28)).getchannel("A").getbbox() is not None for w in art) for k in ("front", "front-top")}
    ok &= check(over == {"front": 0, "front-top": 2}, "no rail up over the floor but on deck 12, the last", over)
    lift = js(b, f"(x => {L}.filter(o => Math.abs((o.getBounds?.().centerX ?? 0) - x) < 24 && Math.abs(o.y - {floor_y(9)}) < 100 && (/^lift-/.test(o.texture?.key || '') || o.text === '9')).map(o => [o.text || o.texture.key, o.depth]))({exact_x(102) + 288})")
    z = dict(lift)
    ok &= check(z.get("9", 0) > z.get("lift-frame", 99) > z.get("lift-leaf-l", 99) == z.get("lift-leaf-r", 0), "the lift's number over its frame, its doors behind it", lift)
    discs = js(b, f"[...new Set({L}.map(o => o.texture?.key || '').filter(k => k.startsWith('lift-disc:')))].length")
    ok &= check(discs == 9, "a disc with its number for each deck", discs)
    # In play: up from deck 9 to 10, then the lift's doors open on its car.
    x0 = exact_x(102)
    hold_until(b, "left", lambda s: s["x"] < x0 + 244, 3)
    s = hold_until(b, "up", lambda s: s["mode"] == "play" and s["y"] == floor_y(10), 6)
    ok &= check(s["y"] == floor_y(10) and abs(s["x"] - x0 - 64) < 4, "she climbs from deck 9 to deck 10", s)
    b.shot("halls-top")
    b.teleport(x0 + 288, floor_y(10))
    wait(0.6)
    b.tap("e")
    ok &= check(b.wait_for(f"{S}.lifts.find(l => l.id === 'lift-midship').floors.find(f => f.deck === 10).leaves.open === 1", timeout=20) is not False, "the lift's doors slide open")
    b.shot("halls-lift")
    return ok


def scenario_region1__pass(b):
    """Near-catch 1 at the Seven Seas' pass, as remade (docs/near-catch-1-remake-log.md): the counter and what stands
    on it, the cry and the dash at once, his way along the counter into the bowl, the bowl's fall and its three
    tangerines, how long she is held, the hint, the lunch; arriving in a jump; a reload after."""
    S = "window.__ship"
    cat = f"{S}.cats.find(c => c.name === 'bb1')"
    q = f"{S}.world.story.pass"
    b.open("?reset&play&at=pass5")
    cx, cf, top = b.eval(f"[{cat}.sprite.x, {cat}.floor, {cat}.sprite.y]")
    ok = check(cf - top == 33 and b.eval(f"{q}.counter.height") == 33, "he is on the pass's counter, 33 px over the floor", (cf - top))
    ok &= check(b.eval(f"{cat}.sprite.anims.currentAnim.key") == "bumbot-eat" and b.eval(f"Math.abs({q}.plate.x - ({cat}.sprite.x + 22)) < 1"),
                "eating, the plate under his mouth")
    ok &= check(b.eval(f"{q}.bowl.img.visible && {q}.bowl.img.x < {cat}.sprite.x - 40 && !{q}.fall.visible"), "the fruit bowl stands on the counter's forward end")
    ok &= check(b.eval(f"{S}.tangerines.filter(t => t.id.startsWith('tan_5_bowl')).length") == 0, "none of its tangerines out yet")
    ok &= check(b.eval(f"{S}.alert.visible") is not True or "dash" not in alert(b), "no hint yet")
    # Walking in: the scene starts 110 px out, he well in the picture: she stops and cries, and after a little pause
    # dashes (the user).
    hold_until(b, "right", lambda st: b.eval(f"{cat}.gone"), timeout=8)
    t0 = b.eval(f"{S}.time.now")
    x0 = b.state()["x"]
    ok &= check(100 <= cx - x0 <= 112, "the scene begins as she comes within 110 px of him", cx - x0)
    view = b.eval(f"(v => [v.x, v.right])({S}.cameras.main.worldView)")
    ok &= check(view[1] - (cx + 20) >= 60, "he is well inside the picture then, 60 px or more from its edge", view[1] - (cx + 20))
    ok &= check(b.eval(f"{S}.mode") == "scripted" and b.eval(f"{S}.bubbleUntil > {S}.time.now"), "her cry at once")
    b.wait(0.3)
    ok &= check(abs(b.state()["x"] - x0) < 1, "a little pause: 0.3 s after the cry she has not moved", b.state()["x"] - x0)
    ok &= check(b.eval(f"{cat}.sprite.anims.currentAnim.key") == "bumbot-look-back", "he looks back over his shoulder")
    b.wait(0.3)
    ok &= check(b.state()["x"] - x0 > 30, "then her dash", b.state()["x"] - x0)
    b.wait_for(f"{cat}.sprite.anims.currentAnim.key === 'bumbot-run'", timeout=3)
    ok &= check(b.eval(f"{cat}.sprite.flipX && {cat}.sprite.y === {top}"), "he bolts forward along the counter's top")
    ok &= check(b.eval(f"{cat}.sprite.depth < {S}.player.depth"), "behind her dash")
    b.wait_for(f"{q}.fall.visible", timeout=3)
    b.shot("pass-bowl")
    ok &= check(b.eval(f"!{q}.bowl.img.visible && {cat}.sprite.x < {q}.bowl.x + 40"), "the bowl goes off the end as he reaches it",
                b.eval(f"[{cat}.sprite.x, {q}.bowl.x]"))
    ok &= check(b.eval(f"{S}.tangerines.filter(t => t.id.startsWith('tan_5_bowl') && t.sprite.visible).length") == 3, "three tangerines out of it")
    ok &= check(abs(b.state()["x"] - (cx - 6)) < 2, "she is where he was", b.state()["x"] - cx)
    b.wait_for(f"{S}.mode === 'play'", timeout=6)
    early = hints_shown(b)
    held = (b.eval(f"{S}.time.now") - t0) / 1000
    ok &= check(held < 3.3, "she is held under 3.3 s (it was 8.3)", round(held, 2))
    b.shot("pass-after")
    ok &= check(b.eval(f"{cat}.away && !{cat}.sprite.visible"), "he is away, off the screen")
    ok &= check("bb1" in flags(b) and "dash" in save_list(b, "verbs"), "the beat is set, the dash is hers", flags(b))
    # (Two lines since 2026-12-17, the key and what it takes: the user's words.)
    ok &= check(not any("D to dash" in h for h in early)
                and wait_js(b, f"({S}.world.hintLog || []).includes('D to dash\\nCosts a tangerine')", 2),
                "once the scene has ended, a beat later, its hint: D to dash, costs a tangerine", (early, hints_shown(b)))
    st = b.state()
    ok &= check(abs(st["y"] - cf) < 1 and b.eval(f"{S}.player.body.enable"), "she stands on the floor, hers again", st["y"] - cf)
    rest = b.eval(f"{S}.tangerines.filter(t => t.id.startsWith('tan_5_bowl')).map(t => [Math.round(t.sprite.x - {q}.x0), Math.round(t.sprite.y - {cf})])")
    ok &= check(len(rest) == 3 and all(y == 0 and x < -64 for x, y in rest), "the three tangerines at rest on the floor, forward of the spilled fruit", rest)
    ok &= check(b.eval(f"{q}.fall.visible && {q}.fall.frame.name === {q}.L.fall.frames - 1"), "the bowl lies on the floor, its fruit spilled")
    # (The lunch pulses where E would take it, by its own pictures: its pulse was the old cabinet's.)
    b.teleport(exact_x(249.3542) - 12, D5)
    b.wait(0.5)
    hl = b.eval(f"{S}.highlight.state().filter(e => e.key === 'thing:src_lunch').map(e => e.parts.length)")
    ok &= check(hl == [2], "at the lunch, its tray and its cloche pulse", b.eval(f"JSON.stringify({S}.highlight.state())"))
    ok &= check(take_lunch(b), "the lunch on the counter is hers now")
    lunch = f"{S}.world.things.find(t => t.id === 'src_lunch')"
    ok &= check(b.eval(f"{lunch}.items.every(i => !i.visible)"), "and is off the counter while she carries it")
    b.eval(f"{S}.world.carryBox.give(); {S}.world.refresh()")
    ok &= check(b.eval(f"{lunch}.items.every(i => i.visible)"), "a fresh one stands there if she is left without it")
    b.eval(f"{S}.progress.setFlag('lunch')")
    ok &= check(b.eval(f"{lunch}.items.every(i => !i.visible)"), "and none once the officer has had his")

    # Arriving in a jump across his line of sight: she comes straight down where she crossed it, and the scene begins
    # as she lands; he is never jumped over.
    b.open("?reset&play&at=pass5")
    hold_until(b, "right", lambda st: cx - st["x"] < 160, timeout=8)
    b.key("right", True)
    b.key("space", True)
    b.wait_for(f"{cat}.gone", timeout=4)
    b.key("space", False)
    b.key("right", False)
    st = b.state()
    ok &= check(cf - st["y"] > 4 and 100 <= cx - st["x"] <= 112, "in a jump, she is taken as she crosses his line of sight, in the air", (cx - st["x"], cf - st["y"]))
    b.wait_for(f"{S}.bubbleUntil > {S}.time.now", timeout=3)
    st2 = b.state()
    ok &= check(abs(st2["y"] - cf) < 1 and abs(st2["x"] - st["x"]) < 2, "comes straight down, and cries as she lands, short of him", (st2["x"] - st["x"], st2["y"] - cf))
    b.wait_for(f"{S}.mode === 'play'", timeout=6)
    ok &= check(abs(b.state()["y"] - cf) < 1 and "bb1" in flags(b), "and ends with her on the floor", b.state()["y"] - cf)

    # A reload after it: he is gone, the bowl on the floor, its tangerines where they came to rest.
    b.open("?play&at=pass5")
    ok &= check(b.eval(f"{cat}.away && !{cat}.sprite.visible && {q}.fall.visible && !{q}.bowl.img.visible"), "after a reload: he is gone, the bowl lies fallen")
    ok &= check(b.eval(f"{S}.tangerines.filter(t => t.id.startsWith('tan_5_bowl') && t.sprite.visible).length") == 3, "and its three tangerines lie there")
    hold_until(b, "right", lambda st: st["x"] > cx - 40, timeout=8)
    ok &= check(b.eval(f"{S}.mode") == "play", "and nothing starts when she walks up")
    return ok


def scenario_region2__fill(b):
    """Deck 6's fill (part 11's third round, step 5; the preview approved 2026-12-02), each new thing met through its own
    code: the lamp over the midships trunk's door (L3); the basket and the returned books (solids to hop); the photographer
    and the model ship's guest, the gallery's three, the library assistant, the usher, the two power walkers (each bounces
    her, 10f); the Library's cleaner's dust (her coughing fit, 32); the step stool and the cup (25a/25b); the second popcorn
    guest's popcorn (1); the deckhand's water (1) and the reader's sheet (4a/4b) on the promenade; E at the binoculars (its
    view close, then hers again). (A tangerine to each of them: `scenario_eaters`.)
    (docs/part-11-round-3/deck6_fill_hits.py has the same cases with a recording of her coughing fit.)"""
    S, W = MS, f"{MS}.world"
    mv = lambda mid: f"{W}.movers.find(m => m.def && m.def.id === '{mid}')"
    b.open("?reset&play&did=bb1,lunch,bb_lift")
    wait(0.5)
    # (The jogger held at the far end of his loop: the promenade's cases are the deckhand's and the reader's.)
    b.eval(f"(j => {{ if (j) j.pausedUntil = 1e12; }})({W}.people.list.find(p => p.who === 'jogger'))")

    def at(m, route="inside", y=D6):
        b.eval(f"{S}.lastMishap = null")
        b.teleport(exact_x(m), y, route)
        if abs(her(b)["x"] - exact_x(m)) > 4:          # (once more if a respawn's last moment took her back)
            wait(1.0)
            b.teleport(exact_x(m), y, route)
        # (Not cleared after the move: the stool can meet her in the first moments.)
        b.wait_for(f"{S}.mode === 'play' || {S}.lastMishap", timeout=30)

    def back():
        # (Her gag, her checkpoint and its blink over before the next case moves her.)
        b.eval("window.__d6back = window.__ship.time.now")
        b.wait_for(f"{S}.mode === 'play' && !{S}.scareFrom && {S}.time.now > window.__d6back + 4500", timeout=30)
        wait(1.0)

    def run(to_m, limit=10.0):
        key = "right" if exact_x(to_m) > her(b)["x"] else "left"
        b.key(key, True)
        try:
            end = now() + limit
            while now() < end:
                h = her(b)
                if h["hit"] or (h["x"] - exact_x(to_m)) * (1 if key == "right" else -1) > 0:
                    break
                wait(1 / 30)
        finally:
            b.key(key, False)
        return her(b)["hit"]

    def stand(limit):
        end = now() + limit
        while now() < end and not her(b)["hit"]:
            wait(0.05)
        return her(b)["hit"]

    # L3: the lamp over the midships trunk's door, lit by walking past it.
    at(124.2)
    b.hold("right", 0.8)
    ok = check("cp_6_trunk" in b.state()["activated"], "the lamp over deck 6's midships trunk's door lights as she passes", b.state()["activated"])
    # 28, 29: the basket and the books, things to hop.
    sol = b.eval(f"{W}.solids.filter(t => /^haz_(basket|books)_6$/.test(t.id)).map(t => [t.id, Math.round(t.zone.x), t.zone.height])")
    ok &= check(len(sol) == 2 and all(h <= 25 for *_, h in sol), "the towel basket and the returned books stand as things to hop", sol)
    # D8: the gift shop's dress rack waded at half her speed (as deck 4's racks), the photographer 12 px past its end.
    at(129.75)
    hold_until(b, "right", lambda st: b.eval(f"{S}.wading") is True, 2)
    b.key("right", True); wait(0.15); vx = b.eval(f"Math.abs({S}.player.body.velocity.x)"); b.key("right", False)
    ok &= check(b.eval(f"{S}.wading") is True and 40 < vx < 100, "the gift shop's dress rack: she wades through at half her speed", vx)
    back()
    # The people in her way: each bounces her (10f). (The photographer from aft since the user's D8: he stands where they
    # stood, facing his studio; forward of him the dress rack.)
    # (The assistant met as she walks: at her bookcase, her back turned, she lets her by.)
    walking = f"(p => p.blocking && !p.lookUntil)({mv('haz_assistant_6')}.people[0])"
    for name, start, to, route in (("the photographer", 132.35, 129.0, "inside"), ("the model ship's guest", 146.9, 150.0, "inside"),
                                   ("the library assistant", 181.0, 175.9, "inside"), ("the two power walkers", 192.5, 205.0, "promenade")):
        at(start, route)
        if "assistant" in name:
            b.wait_for(walking, timeout=20)
        hit = run(to, 14)
        ok &= check(hit == "10f", f"{name}, run into: bounced off (10f)", (hit, her(b)))
        back()
    # The gallery's three: out of step, at least one walking (in her way) from the first moment.
    G = b.eval(f"{W}.people.list.filter(p => p.id.startsWith('haz_gallery')).map(p => [p.who, Math.round(p.x), p.blocking])")
    ok &= check(len(G) == 3 and any(bl for *_, bl in G), "the gallery's three: one at a photo, the others walking", G)
    # 60: the cleaner's dust, standing in its way: her coughing fit (32).
    at(163.4)
    hit = stand(9)
    ok &= check(hit == "32", "the Library's cleaner's dust: a fit of coughing (32)", (hit, her(b)))
    back()
    # 22, 61: the stool and the cup roll into her standing in their lanes (25a/25b).
    # (And the same cup on the Stardust balcony, deck 7, 234.5 to 238 m: the user, 2026-12-05.)
    for name, m, y in (("the step stool", 171.0, D6), ("the cup", 222.75, D6), ("the balcony's cup", 236.25, D7)):
        at(m, y=y)
        hit = stand(7)
        ok &= check(hit in ("25a", "25b"), f"{name} rolls into her: 25a/25b", (hit, her(b)))
        back()
    # 12: the second popcorn guest's popcorn, run through once it lies (1).
    at(231.6)
    b.wait_for(f"['pour', 'spilled'].includes({mv('haz_popcorn2')}.state)", timeout=40)
    hit = run(237.5)
    ok &= check(hit == "1", "the second popcorn guest's popcorn: a slip (1)", (hit, her(b)))
    back()
    # 75: the deckhand's water, run onto (1).
    at(154.6, "promenade")
    hit = run(147.5)
    ok &= check(hit == "1", "the deckhand's water on the promenade, run onto: a slip (1)", (hit, her(b)))
    back()
    # 76: the reader's sheet slides aft under her (4a/4b).
    at(175.0, "promenade")
    hit = stand(14)
    ok &= check(hit in ("4a", "4b"), "the reader's sheet slides under her: the paper's slip (4a/4b)", (hit, her(b)))
    back()
    # 13: E at the binoculars: the view (the Gdańsk winter swimmers, src/world/binoculars.js; the user's D5), the arrows
    # turn it, Space puts them down; the first time the club's badge, its close-up, then at the HUD's top right; a
    # second look, no badge again.
    at(101.2, "promenade")
    b.eval("window.__skipCloseups = false")
    b.tap("e")
    seen = wait_js(b, f"{S}.viewing === true", 4)
    wait(0.8)           # (the view takes no key for its first moment)
    b.tap("space")
    badge = wait_js(b, f"{S}.progress.has('morsow') && {S}.viewing === true", 4)
    wait(0.8)
    b.tap("space")
    freed = wait_js(b, f"!{S}.viewing && {S}.mode === 'play'", 6)
    tools = b.eval(f"{S}.hud.state().tools")
    ok &= check(seen and badge and freed and "badge" in tools,
                "the binoculars on the sill: E shows the swimmers, a key puts them down, the club's badge seen close, then at the HUD's top right",
                (seen, badge, freed, tools, her(b)))
    b.tap("e")
    again = wait_js(b, f"{S}.viewing === true", 4)
    wait(0.8)
    b.tap("space")
    freed = wait_js(b, f"!{S}.viewing && {S}.mode === 'play'", 6)
    b.eval("window.__skipCloseups = true")
    ok &= check(again and freed, "a second look: the view, put down, and no second badge", (again, freed, her(b)))
    return ok


def scenario_region2__aftladder(b):
    """The promenade's aft end (part 11's P1, plan-the-rest §7f): the ladder up to the walkway past the drill, folded up
    out of her reach (↑ under it: a shrug, no climb) until she comes down it from the walkway (its lower part slides to
    the deck, the flag `ladder_aft`), then both ways; the rope across the promenade short of its enclosed end (she stops
    clear of its post, shrugs, its card lights up); the jogger turns short of it. No lock open (`?cards=all` would show
    the ladder down)."""
    S = "window.__ship"
    b.open("?reset&play&at=promaft")
    L = b.eval(f"(L => ({{x: L.x, y0: L.y0, y1: L.y1, down: L.down}}))({S}.world.ladders.find(L => L.id === 'aft'))")
    ok = check(L["down"] == 0, "the aft ladder starts folded up", L)
    # Under it: ↑ is a shrug, and she stays on the promenade.
    b.teleport(L["x"], L["y0"], "promenade")
    b.key("up", True); wait(0.6)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["y"] == L["y0"] and b.eval(f"{S}.idle") == "shrug",
                "↑ under it: she shrugs and stays on the promenade", (s, b.eval(f"{S}.idle")))
    b.key("up", False); wait(2.6)
    # From the walkway: ↓ at its top lets it down and takes her down it.
    b.teleport(L["x"], L["y1"], "promenade")
    s = hold_until(b, "down", lambda s: s["y"] >= L["y0"] and s["mode"] == "play", 6)
    down = b.eval(f"{S}.world.ladders.find(L => L.id === 'aft').down")
    ok &= check(s["y"] == L["y0"] and down == 1 and b.eval(f"{S}.progress.has('ladder_aft')"),
                "from the walkway, ↓: it is let down, the flag set, and she is down it on the promenade", (s, down))
    # Then up it from the promenade.
    s = hold_until(b, "up", lambda s: s["y"] <= L["y1"] and s["mode"] == "play", 6)
    ok &= check(s["y"] == L["y1"] and route(b) == "promenade", "then up it from the promenade to the walkway", s)
    # The rope: run aft into it.
    R = b.eval(f"(R => ({{x: R.x, y: R.y}}))({S}.world.ropes[0])")
    b.teleport(R["x"] - 140, R["y"], "promenade")
    b.key("right", True); wait(2.0)
    s = b.state()
    blocked = b.eval(f"{S}.lastBlocked")
    b.key("right", False)
    ok &= check(s["y"] == R["y"] and R["x"] - 40 < s["x"] < R["x"] - 25 and (blocked or {}).get("text") == "MAINTENANCE",
                "run aft into the rope: she stops short of its post, and its card is what stops her", (s, R, blocked))
    # Nor over it: a jump against it lands her back on her side.
    b.key("right", True); b.tap("space", 0.2); wait(1.2); b.key("right", False)
    s = b.state()
    ok &= check(s["x"] < R["x"] - 15, "nor does a jump take her over it", s)
    # The jogger turns short of it (his loop's aft end).
    jx = b.eval(f"{S}.world.people.byId.haz_jogger.walk.b")
    ok &= check(jx < R["x"] - 30, "the jogger turns short of the rope", (jx, R["x"]))
    return ok


def scenario_region2__quiet(b):
    """Near-catch 2 at the Library's aft end, as remade (docs/near-catch-2-remake-log.md): he asleep on the return
    trolley, the scene 64 px from him, the librarian's shush, her tiptoe and her reach at his height, his leap and his
    way through the rope stand, the stand's fall into the door, the door open for good, how long she is held; arriving
    in a jump; a reload after; every lock open."""
    S = "window.__ship"
    cat = f"{S}.cats.find(c => c.name === 'bb2')"
    q = f"{S}.world.story.quiet"
    lib = f"{S}.world.people.byId['npc_librarian']"
    her = f"{S}.player.anims.currentAnim?.key"
    b.open("?reset&play&at=library")
    cx, cf, top = b.eval(f"[{cat}.sprite.x, {cat}.floor, {cat}.sprite.y]")
    trolley = b.eval(f"(t => [t.x, t.items[0].height])({S}.world.things.find(t => t.id === 'src_trolley'))")
    ok = check(cx == trolley[0] and cf - top == trolley[1] == 34, "he is on top of the return trolley, 34 px over the floor", (cx, cf - top, trolley))
    ok &= check(b.eval(f"{cat}.sprite.anims.currentAnim.key") == "bumbot-asleep", "asleep")
    door = b.eval(f"{q}.door.x")
    ok &= check(b.eval(f"{q}.stand.visible && {q}.card.visible && !{q}.fall.visible && !{q}.door.open"), "the rope stands before the shut aft door")
    ok &= check(0 < b.eval(f"{q}.stand.x") - cx < 130 and 0 < door - cx < 160, "the rope and the door within 160 px of him", (b.eval(f"{q}.stand.x") - cx, door - cx))
    # Walking in: taken 64 px from him; the librarian's finger at her lips; on tiptoe to arm's length.
    b.teleport(cx - 190, cf)
    hold_until(b, "right", lambda st: b.eval(f"{cat}.gone"), timeout=8)
    t0 = b.eval(f"{S}.time.now")
    x0 = b.state()["x"]
    ok &= check(58 <= cx - x0 <= 66, "the scene begins as she comes within 64 px of him", cx - x0)
    view = b.eval(f"(v => [v.x, v.right])({S}.cameras.main.worldView)")
    ok &= check(view[1] - (cx + 17) >= 100, "he is well inside the picture then", view[1] - (cx + 17))
    b.wait(0.1)
    ok &= check(b.eval(f"{S}.mode") == "scripted" and b.eval(her) == "her-creep-tiptoe", "she goes on tiptoe", b.eval(her))
    ok &= check(b.eval(f"{lib}.state") == "acting" and "shush" in b.eval(f"{lib}.sprite.anims.currentAnim.key"), "the librarian's finger is at her lips")
    b.wait(0.3)
    crept = b.state()["x"] - x0
    ok &= check(5 < crept < 16, "slowly: some 12 px in 0.4 s", crept)
    ok &= check(b.eval(f"{cat}.sprite.anims.currentAnim.key") == "bumbot-asleep", "he sleeps on")
    b.wait_for(f"{her} === 'her-creep-reach'", timeout=3)
    ok &= check(abs(cx - b.state()["x"] - 39) < 1, "she stops at arm's length, 39 px from him", cx - b.state()["x"])
    b.wait_for(f"{cat}.sprite.anims.currentAnim.key === 'bumbot-wake'", timeout=2)
    ok &= check(b.eval(f"{S}.player.anims.currentFrame.index") <= 3, "he wakes as she reaches", b.eval(f"{S}.player.anims.currentFrame.index"))
    b.wait_for(f"{cat}.sprite.anims.currentAnim.key === 'bumbot-leap'", timeout=2)
    ok &= check(b.eval(f"{S}.player.anims.currentFrame.index") >= 4, "and leaps as her hands arrive", b.eval(f"{S}.player.anims.currentFrame.index"))
    b.wait_for(f"{cat}.sprite.anims.currentAnim.key === 'bumbot-run'", timeout=2)
    ok &= check(b.eval(f"{cat}.sprite.y === {cf} && {cat}.sprite.x > {cx} + 40 && !{cat}.sprite.flipX"), "he lands aft of the trolley and bolts aft")
    ok &= check(b.eval(f"{cat}.sprite.depth > {q}.card.depth && {cat}.sprite.depth < {S}.player.depth"), "on our side of the stand")
    b.wait_for(f"{q}.fall.visible", timeout=2)
    ok &= check(b.eval(f"!{q}.stand.visible && !{q}.card.visible && {q}.drop.visible"), "his nose at the stand: it goes over, its card with it")
    ok &= check(not b.eval(f"{q}.door.open"), "the door still shut")
    b.wait_for(f"{q}.door.open", timeout=2)
    b.shot("quiet-crash")
    at = b.eval(f"[{cat}.sprite.x, {q}.fall.frame.name, {q}.L.door]")
    ok &= check(at[1] >= at[2] and at[0] + 18 <= door + 4, "the door opens as the stand's aft post is into it, and before his nose is there", at)
    view = b.eval(f"(v => [v.x, v.right])({S}.cameras.main.worldView)")
    ok &= check(view[1] - (door + 34) >= 30, "the open door well inside the picture, 30 px or more from its edge", view[1] - (door + 34))
    b.wait_for(f"({lib}.sprite.anims.currentAnim?.key || '').includes('flinch')", timeout=2)
    ok &= check(True, "the librarian starts at the crash")
    b.wait_for(f"{S}.mode === 'play'", timeout=6)
    held = (b.eval(f"{S}.time.now") - t0) / 1000
    ok &= check(held < 3.0, "she is held under 3 s (it was 3.5, and nothing of it was seen)", round(held, 2))
    b.shot("quiet-after")
    ok &= check(b.eval(f"{cat}.away && !{cat}.sprite.visible") and "bb2" in flags(b), "he is away, the beat is set", flags(b))
    ok &= check(b.eval(f"{q}.fall.visible && {q}.fall.frame.name === {q}.L.frames - 1 && {q}.flat.visible && !{q}.drop.visible && !{q}.stand.visible && !{q}.card.visible"),
                "the stand lies in the doorway, its card flat on the floor")
    ok &= check(b.eval(f"{q}.door.open && {q}.door.ajar"), "the door open for good")
    st = b.state()
    ok &= check(abs(st["y"] - cf) < 1 and b.eval(f"{S}.player.body.enable && !{S}.player.flipX && {S}.cameras.main.followOffset.x === 0"),
                "she stands on the floor, hers again, facing the way he went", st["y"] - cf)
    b.wait(2.5)
    ok &= check(b.eval(f"{q}.door.open") and b.eval(f"{lib}.dir") == -1, "the door stays open; the librarian is back at her desk's work")
    hold_until(b, "right", lambda st: st["x"] > door + 60, timeout=6)
    ok &= check(b.state()["x"] > door + 60 and 3 in save_list(b, "regions"), "she walks over the stand and through: region 3", b.state()["x"] - door)

    # Arriving in a jump across his line of sight: she comes straight down where she crossed it, and the scene begins
    # as she lands.
    b.open("?reset&play&at=library")
    b.teleport(cx - 190, cf)
    hold_until(b, "right", lambda st: cx - st["x"] < 105, timeout=8)
    b.key("right", True)
    b.key("space", True)
    b.wait_for(f"{cat}.gone", timeout=4)
    b.key("space", False)
    b.key("right", False)
    st = b.state()
    ok &= check(cf - st["y"] > 4 and 56 <= cx - st["x"] <= 66, "in a jump, she is taken as she crosses his line of sight, in the air", (cx - st["x"], cf - st["y"]))
    b.wait_for(f"{her} === 'her-creep-tiptoe' || {her} === 'her-creep-reach'", timeout=3)
    st2 = b.state()
    ok &= check(abs(st2["y"] - cf) < 1 and abs(st2["x"] - st["x"]) < 3, "comes straight down, and creeps on from there", (st2["x"] - st["x"], st2["y"] - cf))
    b.wait_for(f"{S}.mode === 'play'", timeout=6)
    ok &= check(abs(b.state()["y"] - cf) < 1 and "bb2" in flags(b), "and ends with her on the floor", b.state()["y"] - cf)

    # A reload after it: he is gone, the stand lies in the open door.
    b.open("?play&at=library")
    ok &= check(b.eval(f"{cat}.away && !{cat}.sprite.visible && {q}.fall.visible && {q}.flat.visible && !{q}.stand.visible && {q}.door.open"),
                "after a reload: he is gone, the stand lies fallen, the door is open")
    b.teleport(cx - 100, cf)
    hold_until(b, "right", lambda st: st["x"] > cx - 20, timeout=8)
    ok &= check(b.eval(f"{S}.mode") == "play", "and nothing starts when she walks up")

    # Every lock open (no rope was ever there): he bolts through the door all the same.
    b.open("?reset&play&at=library&cards=all")
    b.teleport(cx - 100, cf)
    hold_until(b, "right", lambda st: b.eval(f"{cat}.gone"), timeout=8)
    b.wait_for(f"{S}.mode === 'play'", timeout=6)
    ok &= check("bb2" in flags(b) and b.eval(f"{cat}.away && !{q}.fall.visible && !{q}.flat.visible && {q}.door.open"),
                "with every lock open: no stand to fall, the door open after him", flags(b))
    return ok


def scenario_region2(b):
    """Region 2 (docs/build-plan.md, step 2): deck 6 from the bow to the Library, the promenade and
    the boat walkway's foothold, deck 7's lobbies: the robot, the flash, the jogger, the gulls, the
    glimpses, the lifeboat's book and photo, the books returned and read, near-catch 2 and the door
    it leaves ajar, the blocks on the ways up."""
    enter_region2(b)
    ok = True
    # The glass elevator: Bumbot rides up in it as she comes near, and it comes back empty.
    busy = "window.__ship.lifts.find(l => l.glass).busy"
    ok &= check(js(b, busy) is True, "the glass elevator waits at deck 6, taken")
    # (The forward one of the two glass lifts, 38 px forward of the atrium's middle since 2026-12-11: from 4 m aft of it.)
    b.teleport(GLASS_X + 4 * 48 + 20, D6)
    b.hold("left", 0.6)
    ok &= check(wait_flag(b, "bb_lift", 10) and js(b, busy) is False, "he rides up in it as she comes near; it comes back hers", flags(b))
    # The delivery robot: it waits while she is in its way, and carries her on its top.
    robot = "window.__ship.world.robots[0]"
    b.teleport(exact_x(34), D6)
    js(b, f"(r => {{ r.x = {exact_x(32)}; r.dir = 1; r.pausedUntil = 0; }})({robot})")
    wait(0.5)
    x0 = js(b, f"{robot}.x")
    wait(0.6)
    ok &= check(abs(js(b, f"{robot}.x") - x0) < 1 and js(b, f"{robot}.beep.visible") is not None, "the robot stops while she stands in its way", x0)
    b.shot("region2-robot")
    b.teleport(exact_x(31), D6)
    wait(0.5)
    x1 = js(b, f"{robot}.x")
    ok &= check(x1 > x0 + 4, "and trundles on when she is behind it", (x0, x1))
    hold_until(b, "right", lambda s: s["mode"] != "play", 3)
    # (Run into, it bounces her as a passenger does, and her checkpoint: the user, 2026-12-02.)
    v = js(b, "(m => m && [m.what, m.id])(window.__ship.lastMishap)")
    ok &= check(b.state()["x"] < js(b, f"{robot}.x") and v == ["robot", "10f"], "run into, it bounces her (10f)", (b.state(), v, js(b, f"[{robot}.x, {robot}.w, {robot}.vx]")))
    ok &= check(wait_js(b, "window.__ship.mode === 'play'", 8), "and she is back at her checkpoint")
    # Onto its top with a hop, and along with it to the tangerine on the hose cabinet.
    js(b, f"(r => {{ r.x = {exact_x(29.5)}; r.dir = -1; r.pausedUntil = 0; }})({robot})")
    top = js(b, f"{robot}.def.y - {robot}.h")
    b.teleport(js(b, f"{robot}.x"), top)
    # (Set on its top from her checkpoint, out of its corridor: it turned toward her as she came in; forward again.)
    js(b, f"(r => {{ r.dir = -1; r.pausedUntil = 0; }})({robot})")
    wait(0.3)
    xa = b.state()["x"]
    wait(1.0)
    s = b.state()
    ok &= check(s["y"] == top and xa - s["x"] > 20, "she rides on its top", (xa, s))
    end = now() + 8
    while now() < end and b.state()["x"] > exact_x(26.94) + 6:
        wait(0.05)
    b.tap("space")
    wait(0.5)
    ok &= check("tan_6_high" in save_list(b, "collected"), "a hop from its top takes the tangerine on the fire-hose cabinet", b.state())
    # The cabin being made up: a peek.
    maid = room(b, "maid6")
    b.teleport(maid["doors"][0]["outX"], D6)
    b.tap("e")
    wait(0.9)
    ok &= check(route(b) == "maid6" and person(b, "amb_maid")["on"], "the cabin being made up: in through its open door", route(b))
    b.shot("region2-cabin")
    b.tap("e")
    wait(0.9)
    ok &= check(route(b) == "inside", "and out again", route(b))
    # Bliss: standing still on the dance floor, she dances (under the disco ball, a second: the user, 2026-12-02).
    b.teleport(exact_x(117.2 + 113 / 48), D6)
    wait(1.6)
    ok &= check(b.state()["mode"] == "scripted" and js(b, "window.__ship.player.anims.currentAnim.key") == "her-dance",
                "a second still on Bliss's dance floor: she dances", b.state())
    b.shot("region2-dance")
    wait(10.2)
    ok &= check(b.state()["mode"] == "play", "and stops", b.state())
    # (Not again until she has moved: the user, 2026-12-02.)
    wait(7.0)
    ok &= check(b.state()["mode"] == "play", "standing on after it, she does not dance again", b.state())
    b.hold("right", 0.12)
    wait(1.6)
    ok &= check(b.state()["mode"] == "scripted" and js(b, "window.__ship.player.anims.currentAnim.key") == "her-dance",
                "a step, and still again: she dances again", b.state())
    wait(10.2)
    # The Photo Studio's flash: caught in it she poses; no scare.
    b.teleport(exact_x(133.6), D6)
    end = now() + 9
    posed = False
    while now() < end and not posed:
        posed = b.state()["mode"] == "scripted"
        wait(0.05)
    ok &= check(posed, "caught in the studio's flash she poses")
    b.shot("region2-flash")
    wait(1.4)
    s = b.state()
    ok &= check(s["mode"] == "play" and abs(s["x"] - exact_x(133.6)) < 4, "and that is all: no scare", s)
    # The promenade: the jogger bumps her; standing aside (↑) lets him by.
    jog = "window.__ship.world.people.byId.haz_jogger"
    js(b, f"(p => {{ p.x = {exact_x(180)}; p.pausedUntil = window.__ship.time.now + 600000; }})({jog})")
    b.teleport(exact_x(150), D6, "promenade")
    b.key("up", True)
    wait(0.2)
    js(b, f"(p => {{ p.x = {exact_x(153)}; p.dir = -1; p.pausedUntil = 0; }})({jog})")
    # (Until he is by, not for a time: the 1.8 s this was had real time's slack in it.)
    end = now() + 4
    while now() < end and b.state()["mode"] == "play" and person(b, "haz_jogger")["x"] >= exact_x(150):
        wait(0.1)
    s = b.state()
    b.key("up", False)
    ok &= check(s["mode"] == "play" and person(b, "haz_jogger")["x"] < exact_x(150), "standing aside by the wall (↑), the jogger runs by", (s, person(b, "haz_jogger")))
    b.shot("region2-jogger")
    js(b, f"(p => {{ p.x = {exact_x(153)}; p.dir = -1; p.pausedUntil = 0; }})({jog})")
    wait(1.6)
    ok &= check(b.state()["mode"] == "scripted" and "Oops" in alert(b), "in his lane, he bumps her", alert(b))
    ok &= check(js(b, "window.__ship.worldLayer.list.some(o => o.anims?.currentAnim?.key === 'gags-jog-bowled')")
                and (js(b, f"{jog}.sprite.anims.currentAnim?.key") or "").startswith("people-jogger-s"),
                "9b: bowled back onto her bottom; he stops and scratches the back of his head", js(b, f"{jog}.sprite.anims.currentAnim?.key"))
    wait(2.6)
    b.wait_for("window.__ship.mode === 'play'", 3)
    ok &= check(b.state()["mode"] == "play", "a scare: she is back at a checkpoint", b.state())
    # He can be hopped. (Moved by hand he lets go of a door he was going through first: 9b's gag, 2026-11-19,
    # stops him in the doorway he met her in, and he would be behind a door still his.)
    js(b, f"(p => {{ if (p.through) {{ window.__ship.letGoDoor(p.through, p); p.through = null; }} p.x = {exact_x(180)}; p.pausedUntil = window.__ship.time.now + 600000; }})({jog})")
    b.teleport(exact_x(150), D6, "promenade")
    js(b, f"(p => {{ p.x = {exact_x(152.2)}; p.dir = -1; p.pausedUntil = 0; }})({jog})")
    # (Standing still, the hop wants timing; running at him it is easy. He stops by her for 0.45 s,
    # then runs on: she jumps 0.15 to 0.25 s into that pause (seen within a tenth; it clears him from
    # 0.1 to 0.3 s), so that she is high as he passes. A fixed 0.58 s from his start passed only with
    # real time's slack.)
    b.wait_for(f"{jog}.pausedUntil > window.__ship.time.now", 3)
    wait(0.15)
    b.hold("space", 0.8)
    end = now() + 2     # (until he is by)
    while now() < end and b.state()["mode"] == "play" and person(b, "haz_jogger")["x"] >= exact_x(150):
        wait(0.1)
    ok &= check(b.state()["mode"] == "play" and person(b, "haz_jogger")["x"] < exact_x(150), "or hopped", (b.state(), person(b, "haz_jogger")))
    js(b, f"(p => {{ p.pausedUntil = window.__ship.time.now + 600000; }})({jog})")
    # (Deck 6's reader's gusts held: his sheet slides along 171 to 177 m, where these checks stand her.)
    js(b, "(m => { if (m) m.update = () => {}; })(window.__ship.world.movers.find(m => m.def?.id === 'haz_reader_6'))")
    # The gulls on the rail fly up as she comes near, and settle again.
    gull = "window.__ship.world.movers.find(m => m.def?.id === 'gull_prom_2')"
    b.teleport(exact_x(170), D6, "promenade")
    wait(0.4)
    ok &= check(js(b, f"{gull}.rise") == 0, "a gull sits on the rail")
    b.teleport(exact_x(174), D6, "promenade")
    wait(0.7)
    ok &= check(js(b, f"{gull}.rise") > 0.5, "and flies up as she comes near", js(b, f"{gull}.rise"))
    b.shot("region2-gull")
    b.teleport(exact_x(185), D6, "promenade")
    wait(3.2)
    ok &= check(js(b, f"{gull}.rise") == 0, "then settles again", js(b, f"{gull}.rise"))
    # (The rival under the boats, `riv_prom`, was taken out: the user, 2026-12-05.)
    # The lifeboat station's gate and ladder (the Deck card), the locker, the lifeboat's inside. The ladder folded up out
    # of her reach until its card is used (the user's D6, 2026-12-02): E at its reader lets it down, and ↑ at its foot
    # (folded again by hand between the two); with ↑ held she goes up it as it lands.
    G = "window.__ship.world.ladders.find(L => L.id === 'gate')"
    gate = js(b, G)
    ok &= check(gate["down"] == 0 and "ladder_gate" not in flags(b), "the station's ladder folded up until its card is used", gate)
    b.teleport(gate["x"] + 12, gate["y0"], "promenade")
    wait(0.3)
    b.tap("e")
    wait(0.5)
    s = b.state()
    ok &= check(js(b, f"{G}.down") == 1 and "ladder_gate" in flags(b) and s["mode"] == "play" and s["y"] == gate["y0"],
                "E at its reader with the Deck card: the ladder comes down for good, she stays at its foot", (js(b, f"{G}.down"), s))
    js(b, f"(L => {{ L.down = 0; L.reader.done = false; window.__ship.world.drawLadder(L.gfx, L, 0); }})({G})")
    b.teleport(gate["x"], gate["y0"], "promenade")
    s = hold_until(b, "up", lambda s: s["y"] <= gate["y1"] and s["mode"] == "play", 6)
    ok &= check(s["y"] == gate["y1"] and route(b) == "promenade" and js(b, f"{G}.down") == 1,
                "with the Deck card, ↑ at its foot lets it down, and up the station's ladder to the boat walkway", s)
    boat = room(b, "lifeboat")
    b.teleport(boat["doors"][0]["outX"], boat["floor"], "promenade")
    b.shot("region2-walkway")
    b.tap("e")
    # (In through its roof hatch since 2026-11-21, the user: she climbs up behind the boat into it, about 2 s.)
    ok &= check(wait_js(b, "window.__ship.route === 'lifeboat' && window.__ship.mode === 'ladder'", 7) and b.state()["y"] < boat["floor"] - 40,
                "the one lifeboat with its hatch open: up behind it, in through the hatch, on the top of its ladder", (route(b), b.state()))
    s = hold_until(b, "down", lambda s: s["mode"] == "play", 4)
    ok &= check(s["y"] == boat["floor"], "down the ladder to its floor", s)
    b.teleport(boat["x0"] + 46, boat["floor"], "lifeboat")
    b.shot("region2-lifeboat")
    js(b, "window.__skipCloseups = false")      # (this once: the cover's moment, plan-the-rest §2.3)
    b.tap("e")
    wait(0.4)
    ok &= check(js(b, "window.__ship.save.books['2']") == "held", "the second book, on its bench", js(b, "JSON.stringify(window.__ship.save.books)"))
    shown = js(b, "window.__ship.viewing && window.__ship.uiLayer.list.some(o => o.texture && o.texture.key === 'cover-2')")
    b.shot("region2-cover")
    wait(0.5)
    b.tap("e")
    wait(0.5)
    ok &= check(shown and not js(b, "window.__ship.viewing"), "its cover shows over the screen as she takes it, and a key closes it", shown)
    js(b, "window.__skipCloseups = true")
    b.teleport(boat["x0"] + 336, boat["floor"], "lifeboat")
    b.tap("e")
    wait(0.9)
    ok &= check(b.state()["mode"] == "scripted", "the photo in its frame opens over the screen", b.state())
    b.shot("region2-photo")
    b.tap("e")
    wait(0.6)
    ok &= check(b.state()["mode"] == "play" and "pic_lifeboat" in save_list(b, "seen"), "and closes on a key", b.state())
    b.teleport(boat["doors"][0]["x"], boat["floor"], "lifeboat")
    b.key("up", True)
    out = wait_js(b, "window.__ship.route === 'promenade'", 5)
    b.key("up", False)
    ok &= check(out and wait_js(b, "window.__ship.mode === 'play'", 7) and b.state()["y"] == boat["floor"],
                "up the ladder past its top, out of the hatch and down behind the boat onto the walkway again", (route(b), b.state()))
    # The Library. Bumbot is asleep on its return trolley, so near-catch 2 comes first (its own case: `region2.quiet`): asleep on the return trolley; he knocks the rope stand into the aft door.
    shut = not use_door(b, 6, 194, -1)
    ok &= check(shut and "QUIET" in blocked(b), "the Library's aft door is roped off: QUIET PLEASE", blocked(b))
    # Running up to her desk: a finger to her lips (and the scene, 64 px from him).
    b.teleport(exact_x(188.5), D6)
    b.hold("right", 0.7)
    ok &= check(person(b, "npc_librarian")["state"] == "acting", "she runs past the desk: the librarian's finger goes to her lips", person(b, "npc_librarian"))
    ok &= check(wait_flag(b, "bb2"), "near-catch 2: he bolts from the return trolley", flags(b))
    wait(3.0)                   # (the librarian's start at the crash and her look at the door)
    # The Library: her bubble while a book is out, the trolley, the shelf, the chair.
    lib = js(b, "window.__ship.world.data.library")
    b.teleport(lib["trolley"]["x"] - 40, D6)
    wait(0.4)
    ok &= check(js(b, "window.__ship.world.people.byId.npc_librarian.bubbleItems[0].visible"), "the librarian shows a book while she carries one")
    b.shot("region2-librarian")
    b.teleport(lib["trolley"]["x"], D6)
    b.tap("e")
    end = now() + 6
    while now() < end and js(b, "window.__ship.save.books['2']") != "returned":
        wait(0.1)
    wait(0.8)
    ok &= check(js(b, "window.__ship.save.books['2']") == "returned" and b.state()["mode"] == "play", "E at the return trolley: she shelves it",
                js(b, "JSON.stringify(window.__ship.save.books)"))
    ok &= check(not js(b, "window.__ship.world.people.byId.npc_librarian.bubbleItems[0].visible"), "and her bubble is gone")
    b.shot("region2-shelf")
    # With several books on her, the trolley's row: she chooses which goes back (the user, 2026-11-22).
    L2 = "window.__ship.world.library"
    js(b, f"{L2}.got(7); {L2}.got(9)")
    b.tap("e")
    wait_js(b, f"!!{L2}.choosing", 3)
    row = js(b, f"{L2}.choosing && [{L2}.choosing.verb, {L2}.choosing.books]")
    wait(0.3)
    b.tap("e")
    wait_js(b, "window.__ship.save.books['9'] === 'returned'", 5)
    wait_js(b, f"!!{L2}.choosing", 3)
    again = js(b, f"{L2}.choosing && {L2}.choosing.books")
    b.tap("escape")
    wait(0.8)
    ok &= check(row == ["return", [7, 9]] and again == [7] and js(b, "window.__ship.save.books['7']") == "held" and b.state()["mode"] == "play",
                "two books on her: the trolley's row, the chosen goes back, the row again on the other, Esc keeps it", (row, again))
    js(b, "(s => { delete s.books[7]; delete s.books[9]; s.bookOrder = s.bookOrder.filter(n => n !== 7 && n !== 9); })(window.__ship.save)")
    js(b, f"{L2}.refresh()")
    # (Reading, the user, 2026-11-21: she sits facing us in the armchair, the books she carries in a row; E reads.)
    L = "window.__ship.world.library"
    js(b, f"{L}.got(6)")
    b.teleport(lib["chair"]["x"], D6)
    b.tap("e")
    wait_js(b, f"!!{L}.choosing", 3)
    # (Every book she has found is in the row, a given-back one greyed: the user, 2026-11-22; the chosen one the last she
    # can read.)
    ok &= check(js(b, f"JSON.stringify({L}.choosing && {L}.choosing.books)") == "[2,6]" and js(b, f"{L}.choosing.at") == 1
                and not js(b, "window.__ship.player.visible") and js(b, f"{L}.readingPic.frame.name") == "chair-4",
                "in the red chair she sits facing us, the books she found in the row (book 2, given back, greyed), on the one she carries",
                js(b, f"JSON.stringify({L}.choosing && {L}.choosing.books)"))
    js(b, f"(() => {{ {L}.got(2); window.__ship.save.books['2'] = 'returned'; }})()")
    b.tap("e")
    wait_js(b, f"!{L}.choosing && window.__ship.uiLayer.list.some(o => o.texture && o.texture.key === 'page-6')", 3)
    wait(0.6)                   # (a page takes no key for its first 0.45 s: the E that opened it must not close it)
    b.shot("region2-page")
    ok &= check(True, "E: she opens it, its first page shows")
    b.tap("e")
    wait_js(b, f"!!{L}.choosing", 3)
    ok &= check(6 in save_list(b, "read"), "a key closes it and the row is back: she may read again", save_list(b, "read"))
    b.tap("escape")
    wait_js(b, f"!{L}.reading && window.__ship.mode === 'play'", 3)
    ok &= check(b.state()["mode"] == "play" and js(b, "window.__ship.player.visible"), "Esc: she gets up", b.state())
    # The six armchairs at the reading tables are seats too, in full colours.
    chairs = js(b, f"JSON.stringify({L}.data.chairs)")
    ok &= check(len(json.loads(chairs)) == 7, "seven armchairs to read in", chairs)
    b.teleport(json.loads(chairs)[4]["x"], D6)
    b.tap("e")
    wait_js(b, f"!!{L}.choosing", 3)
    ok &= check(js(b, f"{L}.readingPic && {L}.readingPic.x") == json.loads(chairs)[4]["x"] - 34, "and in one at a reading table",
                js(b, f"{L}.readingPic && {L}.readingPic.x"))
    b.tap("escape")
    wait_js(b, f"!{L}.reading && window.__ship.mode === 'play'", 3)
    # (Near-catch 2 was at her first coming to the trolley, above.)
    b.teleport(exact_x(191), D6)
    wait(0.5)
    ok &= check(door_open(b, "part-door-6-194") and js(b, "(q => q.fall.visible && q.fall.frame.name === q.L.frames - 1)(window.__ship.world.story.quiet)"),
                "the rope stand lies where he knocked it; the door stands open")
    b.shot("region2-door")
    wait(2.0)
    ok &= check(door_open(b, "part-door-6-194"), "and stays so")
    b.hold("right", 1.6)
    ok &= check(3 in save_list(b, "regions"), "through it: region 3", b.state())
    # Deck 7's lobbies: the ways up are busy, each with its own thing.
    # (The atrium's own flight up from deck 7 and its CARPET WORKS rope went with the game's flights there, 2026-12-11.)
    # (The forward one since 2026-12-18, plan-the-rest §7l, 5: the florist's six vases on its first steps, behind her; its DELIVERY rope at
    # deck 8's end only; up at its foot, the shrug alone.)
    S, W = "window.__ship", "window.__ship.world"
    (vx, vy), _ = flight_feet("stairs-forward-7-8")
    vases = b.eval(f"[1, 2, 3, 4, 5, 6].map(k => (t => [t.img.visible, t.img.x, t.img.y, t.img.depth < {S}.DEPTH.player])({W}.things.find(t => t.id === 'prop_florist_' + k)))")
    ropes = b.eval(f"{S}.progress.blockDrawings.filter(d => d.id === 'florist').map(d => d.items[0].y)")
    b.teleport(vx, vy)
    b.hold("up", 0.5)
    last, said = b.eval(f"{S}.lastBlocked"), b.eval(f"{S}.alert.visible && {S}.alert.text")
    ok &= check(vases == [[True, vx - 11 * k, vy - 9 * k, True] for k in range(1, 7)] and ropes == [floor_y(8)]
                and bool(last) and last["shrug"] and not last["text"] and not said and b.state()["y"] == vy,
                "deck 7, the forward flight up: the florist's vases on its first six steps, behind her; the rope only at the top; a shrug, no words",
                (vases, ropes, last, said))
    # (The midship one since 2026-12-18, §7l, 6: the auction's four boxes on its steps, each flat on its own, its back edge where the next
    # step up ends, behind her; its ART AUCTION rope at deck 8's end only; the shrug alone too.)
    (ax, ay), _ = flight_feet("stairs-midship-7-8")
    boxes = b.eval(f"[2, 5, 8, 11].map(k => (t => (r => [t.img.visible, r.x, r.bottom, t.img.depth < {S}.DEPTH.player])(t.img.getBounds()))"
                   f"({W}.things.find(t => t.id === 'prop_auction_box_' + k)))")
    ropes = b.eval(f"{S}.progress.blockDrawings.filter(d => d.id === 'auction').map(d => d.items[0].y)")
    b.teleport(ax, ay)
    wait(2.6)       # (a shrug waits 2.5 s after the last, SHRUG.againMs: the forward foot was just tried)
    was = b.eval(f"{S}.lastBlocked")
    b.hold("up", 0.5)
    last, said = b.eval(f"{S}.lastBlocked"), b.eval(f"{S}.alert.visible && {S}.alert.text")
    ok &= check(boxes == [[True, ax - 11 * k - 3, ay - 9 * k, True] for k in (2, 5, 8, 11)] and ropes == [floor_y(8)]
                and last != was and last["shrug"] and not last["text"] and not said and b.state()["y"] == ay,
                "deck 7, the midship flight up: the auction's boxes flat on four of its steps, behind her; the rope only at the top; a shrug, no words",
                (boxes, ropes, last, said))
    # (The aft one since 2026-12-18, §7l, 7: the theatre's two paintings on its steps 2 and 5, placed as the boxes; its SCENERY MOVE rope kept
    # at the foot too, where the sign lights with the shrug.)
    (cx, cy), _ = flight_feet("stairs-aft-7-8")
    flats = b.eval(f"[1, 2].map(k => (t => (r => [t.img.visible, r.x, r.bottom, t.img.depth < {S}.DEPTH.player])(t.img.getBounds()))"
                   f"({W}.things.find(t => t.id === 'prop_flat_' + k)))")
    b.teleport(cx, cy)
    wait(2.6)
    was = b.eval(f"{S}.lastBlocked")
    b.hold("up", 0.5)
    last, said = b.eval(f"{S}.lastBlocked"), b.eval(f"{S}.alert.visible && {S}.alert.text")
    ok &= check(flats == [[True, cx - 11 * k - 3, cy - 9 * k, True] for k in (2, 5)] and last != was and last["shrug"]
                and last["text"] == "SCENERY MOVE" and not said and b.state()["y"] == cy,
                "deck 7, the aft flight up: the palm and the sunset flat on two of its steps, behind her; a shrug, the sign at its foot lit", (flats, last, said))
    ok &= check(person(b, "haz_fitter_7_1")["on"], "the carpet fitter is at work")
    b.shot("region2-carpet")
    return ok


def enter_region3(b):
    """A save at region 3's door: regions 1 and 2 done (the Deck card, the Library's door ajar)."""
    b.open("?reset&play")
    b.eval("(P => { ['bb1', 'lunch', 'bb_lift', 'bb2', 'riv_prom', 'glimpse1'].forEach(f => P.setFlag(f));"
           " P.open('cards', 'deck'); P.open('regions', 2); P.open('regions', 3); })(window.__ship.progress)")
    b.eval("window.__ship.cats.filter(c => c.flag === 'bb1' || c.flag === 'bb2').forEach(c => { c.gone = true; c.away = true; c.sprite.setVisible(false); })")
    wait(0.2)


def enter_region4(b):
    """A save at region 4's door: regions 1-3 done (the Deck and Entertainment cards, the stage's
    beat), she has just come up the red trunk to deck 9."""
    b.open("?reset&play")
    b.eval("(P => { ['bb1', 'lunch', 'bb_lift', 'bb2', 'riv_prom', 'glimpse1', 'bb3', 'pills'].forEach(f => P.setFlag(f));"
           " P.open('cards', 'deck'); P.open('cards', 'ent'); [2, 3, 4].forEach(r => P.open('regions', r)); })(window.__ship.progress)")
    b.eval("window.__ship.cats.filter(c => ['bb1', 'bb2', 'bb3'].includes(c.flag)).forEach(c => { c.gone = true; c.away = true; c.sprite.setVisible(false); })")
    b.eval("window.__ship.world.refresh()")
    wait(0.2)


def pills_for_the_stage_manager(b):
    """The second errand, start to end (the golden path's): down the theatre's trunk to deck 4, his pills from the shelf
    in his cabin, in her hands (a load since 2026-11-26: the user), not back up the trunk but by the aft stairs, into his
    hands: the Entertainment card."""
    tx = trunk_x("theatre")
    S = "window.__ship"
    # (Deck 4's second vacuum patrols the pocket by the trunk's door, the pills' test in play (plan-the-rest §7f, 2): held
    # still here, whose walk is blind; its hit is `mishaps.stretches`'.)
    b.eval(f"{S}.vacuums.filter(v => Math.abs(v.sprite.x - {tx}) < 20 * 48).forEach(v => {{ v.asideUntil = {S}.time.now + 600000; }})")
    b.teleport(tx, D6)
    b.tap("e")
    s = hold_until(b, "down", lambda s: s["y"] == D4, 8)
    b.hold("left", 0.5)
    if b.state()["y"] != D4 or b.state()["mode"] != "play":
        return check(False, "down the theatre's trunk to deck 4", b.state())
    cabin = room(b, "smcabin")
    b.teleport(cabin["doors"][0]["outX"], D4)
    b.tap("e")
    wait(0.9)
    b.teleport(cabin["x0"] + 174, D4, "smcabin")
    b.tap("e")
    wait(0.4)
    if not check(carrying(b) == "pills", "the bottle from his shelf, in her hands", carrying(b)):
        return False
    shelf = f"{S}.world.things.find(t => t.id === 'item_pills')"
    ok = check(b.eval(f"!{shelf}.items.some(i => i.visible)"), "off the shelf while she has it")
    b.teleport(cabin["doors"][0]["x"], D4, "smcabin")
    b.tap("e")
    wait(0.9)
    # Not up the ladder with her hands full.
    b.teleport(tx, D4)
    b.tap("e")
    b.hold("up", 0.6)
    ok &= check(b.state()["y"] == D4 and b.state()["mode"] == "play" and carrying(b) == "pills", "the trunk will not take her with it",
                (b.state()["mode"], carrying(b)))
    # (The aft stairs, 4 to 6, are walked by `region3`'s own case; here she is set by him.)
    # (He stands aft of centre stage since 2026-11-24, the dancers at the aft curtain: near-catch 3 remade.)
    # (On his forward side: aft of him is her bow's spot since 2026-12-05, and he stands 20 px forward once the stage is
    # cleared.)
    b.teleport(js(b, "window.__ship.world.people.byId.npc_stagemanager.x") - 24, D6)
    wait(0.3)
    b.tap("e")
    end = now() + 12
    while now() < end and "ent" not in save_list(b, "cards"):
        wait(0.2)
    wait(0.8)
    ok &= check(carrying(b) is None, "the bottle out of her hands", carrying(b))
    strip = f"{S}.world.things.find(t => t.id === 'item_strip')"
    ok &= check(not b.eval(f"!!({strip} && {strip}.items.some(i => i.visible)) || {S}.world.cond({strip}?.until ?? 'flag:pills') === false"),
                "and the Medical Center's strip is gone too")
    return ok and "ent" in save_list(b, "cards") and b.state()["mode"] == "play"


def scenario_region3__strip(b):
    """The Medical Center's strip of tablets (deck 3; plan-the-rest §7j), the other answer to the stage manager's wish: on its
    counter from the start, into her pocket (her hands free, shown on the HUD), up the ladder with her; nothing from him
    before he has asked; then E gives it to him for the Entertainment card, and his shelf's bottle is gone."""
    S = "window.__ship"
    b.open("?play&reset&at=medical")
    wait(0.8)
    b.tap("e")
    wait(1.0)
    x0 = b.eval(f"{S}.world.rooms.medical.def.x0")
    strip = f"{S}.world.things.find(t => t.id === 'item_strip')"
    ok = check(b.eval(f"{strip}.items.some(i => i.visible)"), "the strip on the Medical Center's counter from the start")
    hold_until(b, "left", lambda s: s["x"] <= x0 + 52, 8)
    wait(0.4)
    b.tap("e")
    wait(0.6)
    ok &= check(save_list(b, "items") == ["strip"] and carrying(b) is None and b.eval(f"{S}.hud.state().pocket.join()") == "strip",
                "E takes it into her pocket, her hands free, and it shows on the HUD", (save_list(b, "items"), b.eval(f"{S}.hud.state().pocket.join()")))
    b.teleport(x_of(CREW_DECK["ladder"]), D3)
    b.tap("e")
    wait(0.4)
    hold_until(b, "up", lambda s: s["y"] <= D4, 6)
    b.hold("left", 0.5)
    wait(0.9)
    ok &= check(b.state()["y"] == D4 and b.state()["mode"] == "play" and save_list(b, "items") == ["strip"], "up the service ladder with it", b.state())
    m = b.eval(f"(p => [p.x, p.y])({S}.world.people.byId.npc_stagemanager)")
    b.eval(f"{S}.scareContact = () => false")
    for asked in (False, True):
        b.open("?play&reset&at=manager6&items=strip" + ("&did=bb1,lunch,bb_lift,bb2,riv_prom,glimpse1,bb3" if asked else ""))
        wait(0.6)
        if not asked:
            b.eval(f"{S}.mode = 'play'")
            got = b.eval(f"{S}.world.story.pills()")
            ok &= check(got is False and save_list(b, "items") == ["strip"], "before he has asked, he takes nothing", got)
            continue
        b.tap("e")
        end = now() + 12
        while now() < end and "ent" not in save_list(b, "cards"):
            wait(0.2)
        wait(1.0)
        ok &= check("ent" in save_list(b, "cards") and save_list(b, "items") == [] and b.eval(f"{S}.hud.state().pocket.length") == 0,
                    "E gives it to him: the Entertainment card, the strip off the HUD", (save_list(b, "cards"), save_list(b, "items")))
        ok &= check(b.eval(f"!{S}.world.shown({S}.world.things.find(t => t.id === 'item_pills'))"), "and the bottle is gone from his shelf")
    return ok


def scenario_region3__pills_spill(b):
    """Deck 4's second vacuum meets her with his pills in her hands (the user, 2026-11-26: "the game glitches and hangs"):
    the bottle spills with no error (the vacuum's hit had no height, and the spill's sound threw every frame), and it is
    back on his shelf, hers to take again."""
    S = "window.__ship"
    b.open("?play&reset&did=bb1,lunch,bb_lift,bb2,riv_prom,glimpse1,bb3")
    cabin = room(b, "smcabin")
    b.teleport(cabin["x0"] + 174, D4, "smcabin")
    b.tap("e")
    wait(0.4)
    ok = check(carrying(b) == "pills", "the bottle in her hands", carrying(b))
    b.teleport(cabin["doors"][0]["x"], D4, "smcabin")
    b.tap("e")
    wait(1.0)
    vx = b.eval(f"{S}.vacuums[1].sprite.x")
    b.eval(f"(v => {{ v.minX = v.maxX = {vx}; v.speed = 0; }})({S}.vacuums[1])")
    errors = len(b.errors)
    b.teleport(vx - 60, D4)
    b.hold("right", 1.0)
    wait(2.5)
    ok &= check(carrying(b) is None and len(b.errors) == errors, "the vacuum spills it, the game runs on", (carrying(b), b.errors[errors:][:1]))
    b.teleport(cabin["x0"] + 174, D4, "smcabin")
    wait(0.6)
    b.tap("e")
    wait(0.4)
    ok &= check(carrying(b) == "pills", "a fresh one on his shelf, hers again", carrying(b))
    return ok


def scenario_region3__stage(b):
    """Near-catch 3 on the Stardust's stage, as remade (docs/near-catch-3-remake-log.md): the stage one picture, Bumbot
    at centre stage in his spotlight under the rope's loop, the stage manager with his back to him and not sneezing,
    the dancers at the aft curtain; the scene 154 px from him, the rival out of the wing ahead of her, the net on the
    lamp, the lamp down as the loop goes up, the hatch, the flour, his first sneeze, how long she is held; where it
    leaves her against the swinging lamp; arriving in a jump, off the balcony; a reload after."""
    S = "window.__ship"
    cat = f"{S}.cats.find(c => c.flag === 'bb3')"
    q = f"{S}.world.story.stage"
    P = f"{S}.world.people.byId"
    sm, dh, dm = f"{P}['npc_stagemanager']", f"{P}['amb_dancer_her']", f"{P}['amb_dancer_him']"
    her = f"{S}.player.anims.currentAnim?.key"
    clip = lambda who: f"({who}.sprite.anims.currentAnim?.key || '')"
    b.open("?reset&play&at=stage")
    st = b.eval(f"{S}.world.data.stage")
    cx, cf = b.eval(f"[{cat}.sprite.x, {cat}.floor]")
    F, top, x0 = st["floor"], st["top"], st["x"]
    ok = check(b.eval(f"{S}.worldLayer.list.some(o => o.texture?.key === 'stage-back' && o.x === {x0} && o.y === {F})"), "the stage is its own picture")
    ok &= check(not b.eval(f"{S}.worldLayer.list.some(o => /^(grand-piano|guitar|mic-stand|drum-kit)/.test(o.frame?.name || '') && Math.abs(o.y - {F}) < 2 && o.x > {x0} && o.x < {x0} + 320)"),
                "no piano, guitar or mic stand on it (the drum kit is in its picture)")
    # (The user, 2026-11-24: the stage "pops out too much": the theatre's pieces washed 6%, they were at 12%; the
    # stage's picture 12%, it was in full colour.)
    names = b.eval(f"[...new Set({S}.worldLayer.list.filter(o => o.texture?.key === 'shipart' && Math.abs(o.y - {F}) < 2 && o.x > {x0} - 1900 && o.x < {x0}).map(o => String(o.frame.name)).filter(n => /^(theatre-seat|audience|speaker-stack)/.test(n)).map(n => n.replace(/^.*-/, '')))]")
    ok &= check(names == ["w6"], "the theatre's seats, its audience and its speakers washed 6%", names)
    px = b.eval(f"(t => {{ const c = document.createElement('canvas'); c.width = 4; c.height = 4; const g = c.getContext('2d'); g.drawImage(t.getSourceImage(), 80, 60, 4, 4, 0, 0, 4, 4); return [...g.getImageData(0, 0, 1, 1).data]; }})({S}.textures.get('stage-back'))")
    ok &= check(px[0] > 35 and px[1] > 35, "the stage's picture washed toward the wall: its star cloth is not near black", px)
    ok &= check(b.eval(f"{cat}.sprite.anims.currentAnim.key") == "bumbot-wash" and abs(cx - (x0 + 158)) <= 2, "Bumbot washes at centre stage", cx - x0)
    ok &= check(abs(st["ropeX"] - 16.5 - cx) <= 1 and b.eval(f"{q}.ropeEnd") == F - 40, "the rope's loop over him, 40 px up", (st["ropeX"] - cx, F - b.eval(f"{q}.ropeEnd")))
    ok &= check(abs(st["spotX"] - cx) < 30, "under a lantern of the lighting bar", st["spotX"] - cx)
    ok &= check(b.eval(f"{q}.shut.visible && !{q}.open.visible"), "the hatch is shut")
    lamp = f"{q}.light"
    ok &= check(b.eval(f"!{lamp}.lamp.swinging && Math.abs({lamp}.lamp.y - ({top} + {lamp}.def.short)) < 1"), "the lamp hauled up, still")
    places = b.eval(f"[{sm}.x, {sm}.dir, {dh}.x, {dm}.x]")
    ok &= check(cx < places[0] < places[2] < places[3] and places[1] == 1, "the stage manager between Bumbot and his dancers, turned to them: his back to the cat", places)
    ok &= check(b.eval(clip(dh)).endswith("-dance") and b.eval(clip(dm)).endswith("-dance"), "the dancers rehearsing at the aft curtain")
    b.teleport(cx - 215, cf)
    sneezed = False
    end = now() + 6
    while now() < end:
        sneezed = sneezed or "sneeze" in b.eval(clip(sm))
        wait(0.1)
    ok &= check(not sneezed, "he does not sneeze before he has seen the cat")

    # Walking in: taken 154 px from him, in front of the forward curtain; the whole stage in the picture.
    hold_until(b, "right", lambda s: b.eval(f"{cat}.gone"), timeout=8)
    t0 = b.eval(f"{S}.time.now")
    hx = b.state()["x"]
    ok &= check(146 <= cx - hx <= 156 and hx < x0 + 36, "the scene begins 154 px from him, she in front of the forward curtain", (cx - hx, hx - x0))
    b.wait(0.1)
    ok &= check(b.eval(f"{S}.mode") == "scripted" and b.eval(her) == "her-creep-tiptoe", "she starts toward him on tiptoe", b.eval(her))
    b.wait(0.15)
    ok &= check("notice" in b.eval(clip(sm)) and b.eval(f"{sm}.dir") == -1, "the stage manager turns and starts at the cat", (b.eval(clip(sm)), b.eval(f"{sm}.dir")))
    # (One thing after another, the user, 2026-11-24: the shout stops her mid-step; Bumbot looks up; then the rival.)
    b.wait(0.3)
    ok &= check(b.eval(her) == "her-creep-tiptoe" and b.eval(f"{S}.player.anims.isPaused") and b.eval(f"!{P}['riv_stage']"),
                "the shout stops her mid-step, before anyone else has come", b.eval(her))
    ok &= check(b.eval(f"{cat}.sprite.anims.currentAnim.key") == "bumbot-stand-up" and b.eval(f"{cat}.sprite.y") == cf, "Bumbot has looked up from his washing, and stands")
    riv = f"{P}['riv_stage']"
    b.wait_for(f"{riv} && {riv}.on", timeout=2)
    tr = b.eval(f"{S}.time.now") - t0
    ok &= check(b.eval(f"{riv}.x") >= st["wingX"] and b.eval(f"{riv}.sprite.isCropped"), "the rival comes out from behind the proscenium's edge")
    ahead, back = True, None
    end = now() + 2
    while now() < end and not b.eval(f"{q}.snag.visible"):
        r = b.eval(f"{riv}.on ? [{riv}.x, {riv}.sprite.frame.cutX + {riv}.sprite.x - 40] : null")
        if r and b.eval(f"{riv}.x") - 18 > x0 + 36:
            ahead = ahead and r[0] - 18 > b.state()["x"] + 8
        if b.eval(her) == "her-start-back" and back is None:
            back = b.eval(f"{S}.time.now") - t0
        wait(0.02)
    ok &= check(ahead, "ahead of her all the way: never across her")
    ok &= check(back is not None and 0 <= back - tr <= 160 and b.state()["x"] - hx < 16, "she starts back as he bursts out, a few steps in", (tr, back, b.state()["x"] - hx))
    ok &= check(tr >= 700, "and he comes only once the stage manager's start has been seen", tr)
    ok &= check(b.eval(f"{dh}.dir === -1 && {dm}.dir === -1") and not b.eval(clip(dh)).endswith("-dance"), "the dancers have stopped and turned", b.eval(clip(dh)))
    view = b.eval(f"(v => [v.x, v.right])({S}.cameras.main.worldView)")
    b.wait_for(f"{q}.snag.frame.name >= 5", timeout=2)
    view = b.eval(f"(v => [v.x, v.right])({S}.cameras.main.worldView)")
    ok &= check(view[0] <= hx - 20 and view[1] >= x0 + 320, "she and the whole stage, to its aft curtain, in the picture", (hx - view[0], view[1] - x0 - 320))
    ok &= check(b.eval(f"{cat}.sprite.anims.currentAnim.key") == "bumbot-rope" and b.eval(f"!{riv}.on"), "Bumbot is in the loop as the net catches the lamp")
    ok &= check(b.eval(f"!!{lamp}.held && {q}.snag.depth > {lamp}.pic.depth"), "the lamp held by his net, behind it")
    b.shot("stage-snag")
    # The lamp down, the loop up: one line.
    pairs = []
    t5 = b.eval(f"{S}.time.now")
    end = now() + 3
    while now() < end and not b.eval(f"{q}.open.visible"):
        pairs.append(b.eval(f"[{lamp}.lamp.y, {q}.ropeEnd, {q}.snag.frame.name, {S}.time.now]"))
        wait(0.02)
    hung = next((t for y, r, f, t in pairs if f >= 8), t5) - t5
    ok &= check(hung >= 500, "he dangles on the lamp half a second and more before it gives", round(hung))
    fell = pairs[-1][3] - next((t for y, r, f, t in pairs if f >= 8), t5)
    ok &= check(fell >= 400, "and it comes down slowly enough to be followed, the loop going up with it", round(fell))
    pairs = [x[:3] for x in pairs]
    lamp0, rope0 = top + b.eval(f"{lamp}.def.short"), F - 40
    worst = max(abs((rope0 - r) - 1.7 * (y - lamp0)) for y, r, f in pairs)
    ok &= check(max(y for y, r, f in pairs) - lamp0 > 25 and worst < 30, "the loop goes up as the lamp comes down, 1.7 px for each of its px", (round(max(y for y, r, f in pairs) - lamp0), round(worst)))
    ok &= check(b.eval(f"{q}.open.visible && !{q}.shut.visible"), "he drops onto the hatch: it gives way")
    b.wait(0.12)
    ok &= check(b.eval(f"{lamp}.lamp.swinging && !{lamp}.held"), "let go, the lamp swings")
    seen = b.eval(f"(k => k.visible ? k.y - k.height + (k.isCropped ? k._crop.y : 0) : null)({cat}.sprite)")
    ok &= check(seen is None or seen >= top, "nothing of Bumbot over the stage's top", seen)
    b.wait_for(f"{q}.puff.visible", timeout=2)
    ok &= check(b.eval(f"!{q}.snag.visible && {cat}.away && !{cat}.sprite.visible"), "the rival is gone down it, Bumbot up into the flies; flour comes up")
    b.shot("stage-flour")
    b.wait_for(f"{clip(sm)}.includes('sneeze')", timeout=2)
    ok &= check(b.eval(f"{S}.mode") == "scripted", "the stage manager's first sneeze, before she is freed")
    b.wait_for(f"{her} === 'her-shrug'", timeout=2)
    b.wait_for(f"{S}.mode === 'play'", timeout=4)
    held = (b.eval(f"{S}.time.now") - t0) / 1000
    ok &= check(3.6 <= held <= 4.8, "she is held about 4.3 s: at 2.65 s it was too fast to follow (the user); it was 4.75 before the remake", round(held, 2))
    b.shot("stage-after")
    ok &= check("bb3" in flags(b) and b.eval(f"!{dh}.on && {P}['amb_dancer_her_off'].on && {P}['amb_dancer_her_off'].x === {places[2]} && {P}['amb_dancer_him_off'].x === {places[3]}"),
                "the beat is set; the dancers stand where they rehearsed")
    ok &= check(b.eval(f"{q}.ropeEnd") < top + 20 and b.eval(f"{sm}.dir") == -1, "the loop is up behind the valance; the stage manager faces the hole", b.eval(f"{q}.ropeEnd") - top)
    s0 = b.state()
    ok &= check(abs(s0["y"] - cf) < 1 and b.eval(f"{S}.player.body.enable && !{S}.player.flipX && {S}.cameras.main.followOffset.x === 0"), "she stands on the floor, hers again, facing aft")
    # Where it leaves her, the swinging lamp does not reach; and he sneezes on.
    sneezed, hit = False, False
    end = now() + 9
    while now() < end:
        sneezed = sneezed or "sneeze" in b.eval(clip(sm))
        hit = hit or b.eval(f"{S}.mode") != "play"
        wait(0.1)
    ok &= check(not hit, "nine seconds standing where it left her: the lamp does not reach her")
    ok &= check(sneezed, "and the stage manager sneezes again")
    ok &= check(b.eval(f"{sm}.bubbleItems[0].visible") is False, "his pills' bubble only when she is near")
    # The stage cleared for her bow (the user, 2026-12-05): nothing of it while she can see the stage; once she has left
    # it, the dancers gone and the stage manager 20 px forward.
    sx = b.eval(f"{sm}.x")
    ok &= check(b.eval(f"{P}['amb_dancer_her_off'].on && {P}['amb_dancer_him_off'].on") and "stage_clear" not in flags(b),
                "while she is on the stage, the dancers stay and he where he was")
    st_ = b.state()
    b.teleport(x0 - 600, F)
    wait(0.3)
    ok &= check("stage_clear" in flags(b) and b.eval(f"!{P}['amb_dancer_her_off'].on && !{P}['amb_dancer_him_off'].on && {sm}.x === {sx} - 20 && {sm}.sprite.x === {sx} - 20"),
                "out of her view: the dancers gone, the stage manager 20 px forward", b.eval(f"{sm}.x") - sx)

    # Arriving in a jump across his line of sight: straight down where she crossed it, and the scene from there.
    b.open("?reset&play&at=stage")
    hold_until(b, "right", lambda s: cx - s["x"] < 195, timeout=8)
    b.key("right", True)
    b.key("space", True)
    b.wait_for(f"{cat}.gone", timeout=4)
    b.key("space", False)
    b.key("right", False)
    s1 = b.state()
    ok &= check(cf - s1["y"] > 4 and 140 <= cx - s1["x"] <= 156, "in a jump, she is taken as she crosses his line of sight, in the air", (cx - s1["x"], cf - s1["y"]))
    b.wait_for(f"{her} === 'her-creep-tiptoe' || {her} === 'her-start-back'", timeout=3)
    s2 = b.state()
    ok &= check(abs(s2["y"] - cf) < 1 and abs(s2["x"] - s1["x"]) < 6, "comes straight down, and the scene from there", (s2["x"] - s1["x"], s2["y"] - cf))
    b.wait_for(f"{S}.mode === 'play'", timeout=6)
    ok &= check(abs(b.state()["y"] - cf) < 1 and "bb3" in flags(b), "and ends with her on the floor")

    # Off the balcony's front onto the stage (every lock open): the scene where she lands.
    b.open("?reset&play&at=stage&cards=all")
    b.teleport(exact_x(243.0), D7)
    hold_until(b, ["right", "space"], lambda s: s["y"] == D6 or b.eval(f"{cat}.gone"), 5)
    b.wait_for(f"{cat}.gone", timeout=4)
    b.wait_for(f"{S}.mode === 'play'", timeout=8)
    s3 = b.state()
    ok &= check(abs(s3["y"] - cf) < 1 and "bb3" in flags(b) and b.eval(f"{q}.open.visible && !{q}.snag.visible"), "off the balcony onto the stage: the scene, and she on the floor after", s3)
    ok &= check(s3["x"] < x0 + 44, "she came straight down in front of the curtain, clear of the lamp", s3["x"] - x0)
    b.wait(6)
    ok &= check(b.state()["mode"] == "play" and abs(b.state()["x"] - s3["x"]) < 2, "where the lamp does not reach her", b.state())

    # A reload after it.
    b.open("?play&at=stage&did=bb3")
    ok &= check(b.eval(f"{cat}.away && !{cat}.sprite.visible && {q}.open.visible && !{q}.shut.visible && {q}.ropeEnd < {top} + 20 && {sm}.dir === -1 && !{P}['amb_dancer_her_off'].on && {sm}.x === {places[0]} - 20"),
                "after a reload: he is gone, the hatch open, the loop up; the stage cleared (the dancers gone, the stage manager forward)")
    b.wait(1.5)
    ok &= check(b.eval(f"{lamp}.lamp.swinging"), "and the lamp swings")
    hold_until(b, "right", lambda s: s["x"] > cx - 150, timeout=8)
    ok &= check(b.eval(f"{S}.mode") == "play", "nothing starts when she walks up")
    return ok


def scenario_region3__portrait(b):
    """The Art Gallery's cat portrait (deck 7's play-test, 6): a second still in front of it, or ↑: she looks at it, her hand at
    the back of her head, then her shrug; not again until she has moved; a key ends it; the handlers come up end it."""
    S = "window.__ship"
    M = f"{S}.world.movers.find(m => m.def?.id === 'haz_painting')"
    scratch = f"(s => s.mode === 'scripted' && s.player.texture.key === 'her' && s.cache.json.get('her-meta').anims['head-scratch'].includes(Number(s.player.frame.name)))({S})"
    b.open("?reset&play&at=gallery7")
    x = b.eval(f"{S}.world.things.find(t => t.id === 'sec_cat_look').x")
    chimes = lambda: b.eval("window.__sfx.counts.secret || 0")
    c0 = chimes()
    # (The handlers held at their forward end.)
    b.eval(f"(m => {{ m.x = m.def.x0; m.state = 'held'; }})({M})")
    b.teleport(x - 70, D7, "inside"); wait(0.2)
    hold_until(b, "right", lambda s: s["x"] >= x - 24, 3)
    ok = check(b.state()["mode"] == "play" and wait_js(b, scratch, 3), "a second still at the cat's portrait: her back to us, her hand at the back of her head", b.state())
    ok &= check(wait_js(b, f"{S}.mode === 'play' && {S}.player.anims.currentAnim?.key === 'her-shrug'", 5), "then turns to us and shrugs, free")
    ok &= check("sec_cat_look" in save_list(b, "seen") and chimes() == c0 + 1, "a secret: the chime as she shrugs, recorded",
                (save_list(b, "seen"), chimes() - c0))
    wait(4)
    ok &= check(b.state()["mode"] == "play", "standing on, not again", b.state())
    b.tap("up")
    ok &= check(wait_js(b, scratch, 2), "up: again", b.state())
    ok &= check(wait_js(b, f"{S}.mode === 'play'", 6) and chimes() == c0 + 1, "the second look: no chime", chimes() - c0)
    b.tap("up")
    ok &= check(wait_js(b, scratch, 2), "up: once more", b.state())
    b.tap("left", 0.05)
    ok &= check(wait_js(b, f"{S}.mode === 'play'", 0.5), "a key ends it", b.state())
    # The handlers come up to her as she looks: it ends, and they are into her.
    b.teleport(x + 10, D7, "inside"); wait(0.1)
    b.tap("up"); wait(0.2)
    ok &= check(b.state()["mode"] == "scripted", "up: she looks", b.state())
    b.eval(f"(m => {{ m.x = {x} - 70; m.state = 'carry'; m.dir = 1; m.play('walkE'); m.hitAt = 0; }})({M})")
    ok &= check(wait_js(b, f"{M}.clip === 'dropE'", 2.2), "the handlers come up to her: into her, the painting dropped", b.eval(f"[{M}.x, {M}.state]"))
    return ok & check(wait_js(b, f"{S}.mode === 'play'", 10), "then her checkpoint", b.state())


def scenario_region3__painting(b):
    """The Art Gallery's painting (part 11's item 10): the two carry it to and fro and set it down at an end, rest and pick it
    up the other way; her cry sets it down where they are; she bumps into them: they drop it and she sits dizzy (28), then
    her checkpoint; a hop down onto it does the same; a full hop at the right moment clears it."""
    S = "window.__ship"
    M = f"{S}.world.movers.find(m => m.def?.id === 'haz_painting')"
    st = lambda: b.eval(f"(m => [m.state, m.clip, Math.round(m.x), m.dir])({M})")

    def carrying(x=None, d=1):
        b.eval(f"(m => {{ m.state = 'carry'; m.dir = {d}; m.play({d} > 0 ? 'walkE' : 'walkW'); m.hitAt = 0; "
               f"{'' if x is None else f'm.x = {x};'} }})({M})")

    b.open("?reset&play&at=gallery7&tangerines=infinite")
    b.eval(f"{S}.save.verbs.push('dash')")      # (region 3 is past near-catch 1: D is hers)
    d = b.eval(f"(m => [m.def.x0, m.def.x1, m.def.y])({M})")
    ok = check(st()[0] == "carry", "the two carry the painting", st())
    # To the aft end: set down, rest, picked up the other way.
    carrying(d[1] - 20, 1)
    ok &= check(wait_js(b, f"{M}.state === 'rest'", 4), "at the aft end they set it down and rest", st())
    ok &= check(wait_js(b, f"{M}.state === 'carry' && {M}.dir < 0", 8), "then pick it up and carry it back", st())
    # Her cry: set down where they are.
    carrying(exact_x(139), 1)
    b.teleport(exact_x(139) + 130, d[2], "inside"); wait(0.2)
    b.tap("d", 0.1)
    ok &= check(wait_js(b, f"{M}.state !== 'carry'", 2) and b.eval(f"{M}.clip").startswith("down"),
                "her cry: they set it down where they are", st())
    ok &= check(wait_js(b, f"{M}.state === 'carry' && {M}.dir > 0", 8), "and go on the way they were going", st())
    # Bumping into them: dropped, her dizzy sit, her checkpoint.
    carrying(exact_x(139), 1)
    b.teleport(exact_x(139) + 100, d[2], "inside"); wait(0.05)
    b.key("left", True)
    dropped = wait_js(b, f"{M}.clip === 'dropE'", 3)
    b.key("left", False)
    ok &= check(dropped and b.state()["mode"] != "play", "running into them: they drop it, and she is down", (st(), b.state()))
    ok &= check(wait_js(b, f"{S}.mode === 'play'", 10), "then her checkpoint", b.state())
    # A hop down onto it: the same.
    b.teleport(exact_x(139) + 120, d[2], "inside"); wait(0.3)
    carrying(exact_x(139), 1)
    b.teleport(exact_x(139) + 2, d[2] - 80, "inside")
    ok &= check(wait_js(b, f"{M}.clip === 'dropE'", 2), "coming down onto it from a hop: they drop it", st())
    # (A hit in the air plays as she lands: down, then her checkpoint.)
    ok &= check(wait_js(b, f"{S}.mode !== 'play'", 3) and wait_js(b, f"{S}.mode === 'play'", 12) and b.state()["y"] != d[2],
                "she sits dizzy as she lands, then her checkpoint", b.state())
    # A full hop at the right moment clears it.
    b.teleport(exact_x(139) + 260, d[2], "inside"); wait(0.5)
    carrying(exact_x(139), 1)
    b.key("left", True)
    end, jumped, held, hit = now() + 4, False, 0, False
    while now() < end:
        wait(1 / 60)
        dx = b.eval(f"{S}.player.x - {M}.x")
        if not jumped and dx <= 70:
            b.key("space", True); jumped = True
        if jumped:
            held += 1
            if held == 30:
                b.key("space", False)
        if b.eval(f"{M}.clip").startswith("drop"):
            hit = True; break
        if dx < -80:
            break
    b.key("left", False); b.key("space", False)
    ok &= check(not hit, "a full hop taken at the right moment clears it", st())
    return ok


def scenario_region3__cocktails(b):
    """Magnum's sitters and cocktail waiter (row 32 made over, 2026-12-06 and 07): the three in their chairs, sipping; the
    waiter walks in his colours in her way, serves with his back to us washed 14% and passable both ways; run into head
    on, her bounce (35) with no word, both glasses smashed, the tray on her head, he scratching it; from behind, the tray on
    the floor ahead of him; all put away at her checkpoint; a hop clears him; a tangerine goes by."""
    S = "window.__ship"
    b.open("?reset&play&at=cork7&tangerines=infinite", start=None)
    Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_cocktails_7')"
    P = f"{Q}.people[0]"
    st = lambda: json.loads(b.eval(f"JSON.stringify({Q}.state())"))  # noqa: E731
    sit = f"{S}.world.things.find(t => t.id === 'amb_magnums_sitters').items"
    b.teleport(exact_x(123.2), D7)
    seen = set()
    for _ in range(80):
        wait(0.1)
        seen |= {(i, f % 8 > 0) for i, f in enumerate(b.eval(f"{sit}.map(o => +o.frame.name)"))}
    ok = check(all((i, v) in seen for i in range(3) for v in (True, False)), "the three sitters sip now and then", sorted(seen))

    def held(at=123.4, d=1):
        """He stands at `at`, facing `d` (aft 1), between his stops."""
        b.eval(f"(p => {{ p.x = {exact_x(at)}; p.lookUntil = 0; p.waitUntil = 1e12; p.dir = {d}; }})({P})")

    def ready():
        b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0; {Q}.graceUntil = 0; {Q}.bouncedAt = 0")

    # Serving: his back to us, out of her way, washed; she walks by, both ways.
    for start, key, past in ((119.4, "right", "> %f" % exact_x(122.2)), (123.4, "left", "< %f" % exact_x(120.4))):
        b.teleport(exact_x(start), D7)
        wait(1.2)
        got = wait_js(b, f"{P}.x < {exact_x(122)} && {P}.lookUntil > {S}.time.now + 1600 && {P}.lookUntil < {S}.time.now + 2200", 30)
        clip = b.eval(f"{P}.sprite.anims.currentAnim?.key ?? ''")
        ready()
        b.key(key, True)
        by = wait_js(b, f"{S}.player.x {past} || !!{S}.lastMishap", 3)
        b.key(key, False)
        ok &= check(got and clip.endswith("-serve") and by and b.eval(f"!{S}.lastMishap"), f"serving, she passes him ({key})", (got, clip, b.eval(f"{S}.lastMishap")))
    wait_js(b, f"{P}.lookUntil > {S}.time.now && {P}.lookUntil < {S}.time.now + 1500", 30)
    k = b.eval(f"{P}.washK")
    ok &= check(abs(k - 0.14) < 0.002 and not st()["blocking"], "serving he is washed 14%", k)

    # Run into, head on and from behind.
    for d, front in ((1, False), (-1, True)):
        held(123.4, d)
        b.teleport(exact_x(121.6), D7)
        wait(1.4)
        ok &= check(st()["blocking"] and b.eval(f"({P}.washK ?? 0) < 0.001"), "between his stops he is in her way, in his colours", st())
        ready()
        b.key("right", True)
        hit = wait_js(b, f"!!{Q}.gag", 3)
        b.key("right", False)
        word = b.eval(f"!!{S}.alert?.visible")
        wait(1.3)
        g = st()
        h = b.eval(f"(h => h && [h.x, h.top])({S}.popups.herHead())")
        name = "head on" if front else "from behind"
        ok &= check(hit and g["gag"] and g["gag"]["front"] == front and g["gag"]["smashed"] == 2 and g["gag"]["landed"]
                    and b.eval(f"{S}.lastMishap.id") == "35" and not word, f"run into {name}: 35, no word, both glasses smashed, the tray down", (hit, g, word))
        t = g["gag"]["tray"] if g["gag"] else [0, 0]
        on_head = bool(h) and abs(t[0] - h[0]) < 6 and abs(t[1] - h[1]) < 5
        on_floor = abs(t[1] - D7) < 4 and (t[0] - g["x"]) * d > 40
        ok &= check(on_head if front else on_floor, "the tray on her head" if front else "the tray on the floor ahead of him", (t, h, g["x"]))
        fr = b.eval(f"{P}.meta.anims.scratch.includes(+{P}.sprite.frame.name)")
        ok &= check(fr, "he scratches his head", st()["frame"])
        back = wait_js(b, f"{S}.mode === 'play' && !{S}.scareFrom && !{Q}.gag", 8)
        ok &= check(back, "at her checkpoint all of it is put away", st())

    # A hop over him; a tangerine past him.
    held(123.4, 1)
    b.teleport(exact_x(121.0), D7)
    wait(1.4)
    ready()
    b.key("right", True)
    wait_js(b, f"{S}.player.x >= {exact_x(123.4) - 60}", 3)
    b.key("space", True)
    wait_js(b, f"{S}.player.x > {exact_x(124.4)} || !!{S}.lastMishap", 3)
    b.key("space", False)
    b.key("right", False)
    ok &= check(b.eval(f"!{S}.lastMishap && {S}.player.x > {exact_x(124.4)}"), "a hop clears him", b.eval(f"{S}.lastMishap"))
    held(122.6, 1)
    b.teleport(exact_x(120.9), D7)
    wait(0.8)
    b.key("right", True)
    wait(0.08)
    b.key("right", False)
    wait(0.3)
    b.key("f", True)
    wait(0.1)
    b.key("f", False)
    by = wait_js(b, f"{S}.loose.all.some(t => (t.img ?? t).x > {exact_x(124.5)})", 5)
    ok &= check(by and b.eval(f"!{P}.eating && !({P}.turnedUntil > 0)"), "a tangerine goes past him")
    return ok


def scenario_mishaps__florist(b):
    """The forward lobby's florist (deck 7's play-test, 3, 2026-12-07): between her two urns; at one, her back to us, washed with
    her bouquet, passable both ways; walking, in her way and her colours; run into head on, 39, the bouquet on Bumbusik's head, no
    word; at her back, 39b; a jump at her knocked back; stood in her way, never hit; a tangerine turns her back; gone with the
    catch, the bouquet in the forward urn."""
    S = "window.__ship"
    b.open("?reset&play&stay&at=lobby7&tangerines=infinite", start=None)
    Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_florist_7')"
    st = lambda: json.loads(b.eval(f"JSON.stringify({Q}.state())"))  # noqa: E731

    def ready():
        b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0; {Q}.graceUntil = 0; {Q}.bouncedAt = 0")

    def put(m, d):
        b.eval(f"(q => {{ const p = q.people[0]; p.x = {exact_x(m)}; p.dir = {d}; p.turnedUntil = 0; q.stage = 'walk'; q.at = {1 if d > 0 else 0}; q.nextAt = 0; }})({Q})")

    ok = True
    # At an urn she is passable, washed; the bouquet stands in it.
    for at, start, key, past in ((0, 74.5, "right", f"> {exact_x(77.2)}"), (1, 81.6, "left", f"< {exact_x(79.2)}")):
        b.teleport(exact_x(start), D7)
        put(78.2, 1 if at else -1)
        got = wait_js(b, f"{Q}.stage === 'fuss' && {Q}.at === {at} && {S}.time.now - {Q}.t0 > 400", 12)
        q = st()
        ok &= check(got and not q["blocking"] and abs(q["washK"] - 0.2) < 0.002 and q["inUrn"] == q["urns"][at], f"at the {'aft' if at else 'forward'} urn, washed, it stands in it", q)
        ready()
        b.key(key, True)
        by = wait_js(b, f"{S}.player.x {past} || !!{S}.lastMishap", 4)
        b.key(key, False)
        ok &= check(by and b.eval(f"!{S}.lastMishap"), f"she passes her there ({key})", b.eval(f"{S}.lastMishap"))

    # Run into: head on, at her back, in a jump.
    for name, d, jump, want in (("head on", -1, False, "39"), ("at her back", 1, False, "39b"), ("in a jump", -1, True, "39")):
        b.teleport(exact_x(76.0), D7)
        put(79.6, -1)
        wait(0.3)
        put(78.8 if d < 0 else 77.4, d)
        ready()
        x0 = b.eval(f"{S}.player.x")
        b.key("right", True)
        if jump:
            wait_js(b, f"{Q}.people[0].x - {S}.player.x < 92", 4)
            b.key("space", True)
        hit = wait_js(b, f"!!{S}.lastMishap", 5)
        b.key("right", False)
        b.key("space", False)
        wait(0.2)
        word = b.eval(f"!!{S}.alert?.visible")
        if want == "39":
            wait_js(b, f"!!{Q}.gag?.landed", 4)
        wait(0.4)
        q, h = st(), b.eval(f"(h => h && [h.x, h.top])({S}.popups.herHead())")
        ok &= check(hit and b.eval(f"{S}.lastMishap?.id") == want and word == (want == "39b"), f"run into {name}: {want}", (hit, b.eval(f"{S}.lastMishap"), word, x0))
        if want == "39":
            g = q["gag"]
            ok &= check(bool(g and h) and g["landed"] and abs(g["at"][0] - h[0]) < 6 and abs(g["at"][1] - h[1] - 7) < 4, f"{name}: the bouquet on her head", (g, h))
        ok &= check(q["blocking"] and abs(b.eval(f"{S}.player.y") - D7) < 1, "she sits on the floor, the florist stands", q)
        back = wait_js(b, f"{S}.mode === 'play' && !{S}.scareFrom && !{Q}.gag && !{Q}.frozen", 8)
        ok &= check(back, f"{name}: back, the bouquet in her arms again", st())

    # Stood in her way twenty seconds; a tangerine.
    put(80.0, -1)               # (out from under where she is set down: there, she is moved to her side)
    b.teleport(exact_x(78.0), D7)
    ready()
    wait(20)
    ok &= check(b.eval(f"!{S}.lastMishap && Math.abs({S}.player.x - {exact_x(78.0)}) < 1"), "stood in her way she is let be", (b.eval(f"{S}.lastMishap"), b.eval(f"{S}.player.x - {exact_x(78.0)}"), st()))
    b.teleport(exact_x(77.0), D7)
    wait(0.4)
    put(79.0, -1)
    b.key("right", True)
    wait(0.05)
    b.key("right", False)
    wait(0.05)
    b.key("f", True)
    wait(0.1)
    b.key("f", False)
    turned = wait_js(b, f"({Q}.people[0].turnedUntil ?? 0) > {S}.time.now", 3)
    wait(0.3)
    ok &= check(turned and not st()["blocking"], "a tangerine turns her back", st())
    b.open("?reset&play&at=lobby7&did=catch", start=None)
    wait(1.0)
    q = st()
    ok &= check(q["gone"] and not b.eval(f"{Q}.people[0].sprite.visible") and q["inUrn"] == q["urns"][0], "after the catch she is gone, the bouquet in the forward urn", q)
    return ok


def scenario_mishaps__fitter(b):
    """The atrium walk's carpet fitter and his bulge (deck 7's play-test, 4, 2026-12-07): he jumps on it and only his landing moves
    it, never under the sign; under her standing, 40, on her bottom at the floor's level; under her running, 40b, and run into, 40b,
    flat, her picture never going back; a hop clears it; stood by it nothing; a tangerine thrown as he
    gathers is eaten, then he jumps; one in the air is not taken; run into, he bounces her; gone with the catch."""
    S = "window.__ship"
    b.open("?reset&play&stay&at=carpet7&tangerines=infinite", start=None)
    Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_fitter_7')"
    st = lambda: json.loads(b.eval(f"JSON.stringify({Q}.state())"))  # noqa: E731
    hit = lambda: b.eval(f"{S}.lastMishap?.id ?? null")  # noqa: E731

    def stand(m, man, bulge=None, js=""):
        """Her there, him there, the bulge up at `bulge`; nothing touches her until it is all in place."""
        b.eval(f"{Q}.hitAt = 1e12; {Q}.bouncedAt = 1e12")
        wait_js(b, f"{S}.mode === 'play' && !{S}.scareFrom && !{S}.isSafe()", 12)
        # (He first: stood where she is put down, he eased her 24 px aside, and the bulge came up beside her, not under her; once
        # in some forty rounds, 2026-12-15.)
        b.eval(f"(q => {{ q.people[0].x = {exact_x(man)}; q.stage = 'walk'; q.boots = 0; }})({Q})")
        b.teleport(exact_x(m), D7)
        wait(0.3)
        up = f"q.b = {{ at: 'up', x: {exact_x(bulge)}, t0: {S}.time.now - 5000 }};" if bulge else ""
        b.eval(f"(q => {{ const p = q.people[0]; p.x = {exact_x(man)}; q.stage = 'walk'; q.boots = 0; {up} {js} q.hitAt = 0; q.bouncedAt = 0; q.graceUntil = 0; "
               f"{S}.lastMishap = null; {S}.safeUntil = 0; }})({Q})")

    ok = True
    # His round: every move of the bulge is his landing on it.
    b.eval(f"(q => {{ const o = q.off.bind(q); window.__offs = []; q.off = t => {{ o(t); window.__offs.push([q.stage, Math.abs(q.people[0].x - q.b.x), q.b.to]); }}; }})({Q})")
    wait(40)
    offs, clear = json.loads(b.eval("JSON.stringify(window.__offs)")), json.loads(b.eval(f"JSON.stringify({Q}.def.clear)"))
    ok &= check(len(offs) > 3 and all(w == "stomp" and d < 1 for w, d, _ in offs), "only his landing on it moves the bulge", offs)
    ok &= check(all(not clear[0] < to < clear[1] for _, _, to in offs), "it never comes up under the sign", (offs, clear))

    # Under her standing; under her running; run into.
    run = f"q.b = {{ at: 'run', x: {exact_x(89.5)}, to: {exact_x(92.4)}, t0: {S}.time.now }};"
    stand(92.4, 87.4, js=run)
    got = wait_js(b, f"!!{S}.lastMishap", 4)
    ok &= check(got and hit() == "40", "it pops up under her standing: 40", hit())
    down = wait_js(b, f"!!{Q}.gag?.down", 3)
    wait(0.5)
    g = st()["gag"]
    ok &= check(down and bool(g) and abs(g["at"][1] - D7 - 5) < 1, "she sits on the floor's level", g)
    ok &= check(wait_js(b, f"{S}.mode === 'play' && !{S}.scareFrom && !{Q}.gag", 8), "and is back")
    for way, key in ((1, "right"), (-1, "left")):
        stand(92.4 - way * 0.9, 87.2 if way > 0 else 95.4, 92.4)
        b.key(key, True)
        got = wait_js(b, f"!!{Q}.gag", 4)
        b.key(key, False)
        xs = []
        while b.eval(f"!!{Q}.gag") and len(xs) < 120:
            # (Her picture's front edge along her run, its empty part left out: 48 px of its 128 forward of its middle in the dive,
            # 58 flat out, 34 of her own lying one.)
            xs.append(b.eval(f"(g => g && [(g.pic.x - g.x) * g.dir + ({{ 14: 48, 15: 58 }}[{S}.cache.json.get('gags-meta').anims['jog-shoved'].indexOf(+g.pic.frame.name)] "
                             f"?? (g.pic.texture.key === 'her' && g.down ? 34 : 16))])({Q}.gag)")[0])
            wait(1 / 30)
        ok &= check(got and hit() == "40b" and len(xs) > 20 and all(q >= a - 2 for a, q in zip(xs, xs[1:])), f"run into ({key}): 40b, never back along the floor", (hit(), [round(x) for x in xs]))
    # The same, popping up as she runs.
    stand(92.4, 87.4, js=f"q.b = {{ at: 'tremble', x: {exact_x(92.4)} + 34, t0: {S}.time.now - 200 }};")
    b.key("right", True)
    got = wait_js(b, f"!!{S}.lastMishap", 2)
    b.key("right", False)
    ok &= check(got and hit() == "40b", "it pops up under her running: 40b", hit())
    # A hop clears it; stood by it, nothing.
    stand(91.0, 87.2, 92.4)
    b.key("right", True)
    wait_js(b, f"{S}.player.x > {exact_x(92.4) - 46}", 3)
    b.key("space", True)
    over = wait_js(b, f"{S}.player.x > {exact_x(92.4) + 40}", 3)
    b.key("right", False)
    b.key("space", False)
    ok &= check(over and hit() is None, "a hop clears it", hit())
    stand(92.4 - 12 / 48, 88.0, 92.4)
    wait(5)
    ok &= check(hit() is None and st()["b"]["at"] == "up" and st()["stage"] != "stomp", "stood by it, nothing, and he does not jump down on her", st())
    # He himself.
    stand(91.0, 92.0, 95.0, js="p.dir = 1;")
    b.key("right", True)
    got = wait_js(b, f"!!{S}.lastMishap", 3)
    b.key("right", False)
    ok &= check(got and hit() == "10f", "run into, he bounces her", hit())
    # A tangerine as he gathers; one in the air.
    for ms, eats in ((150, True), (600, False)):
        stand(84.5, 92.0, 92.0 + 30 / 48)
        wait_js(b, f"{Q}.stage === 'stomp'", 4)
        wait(ms / 1000)
        b.eval(f"window.__tan = {S}.loose.throw({Q}.people[0].x - 12, {D7} - 30, 30, 0, false)")
        wait(0.12)
        ok &= check(b.eval(f"!!{Q}.people[0].eating") == eats, f"a tangerine {'as he gathers: he eats it' if eats else 'in his jump: not taken'}", st())
        ok &= check(wait_js(b, f"{Q}.b.at !== 'up' || {Q}.b.x !== {exact_x(92.0) + 30}", 16) and wait_js(b, f"!{Q}.people[0].eating", 12) and not b.eval(f"!!{Q}.people[0].eatImg"),
                    "then he jumps on it, nothing left in his hand", st())
    b.open("?reset&play&at=carpet7&did=catch", start=None)
    wait(1.0)
    q = st()
    ok &= check(q["gone"] and not q["b"]["seen"] and not b.eval(f"{Q}.people[0].sprite.visible"), "after the catch he and the bulge are gone", q)
    return ok


def scenario_claw(b):
    """The Arcade's claw machine (deck 7's play-test, 7, 2026-12-09; src/world/claw.js): it pulses where E plays it; E opens its
    screen (no plate), she is held; ← steers the trolley and the claw rocks; a drop a little off the car grips it
    and it slips back to the floor; a plush is lifted and falls back onto its spot; a catch squarely over the car comes back
    up in the claw, and she steers it herself: the weak claw lets it go on the way (its luck forced), onto the floor; caught
    again, the luck spent (two slips running), steered over the drop box, E opens the claw: down its chute, the screen closes,
    the car is hers; again, the machine plays with no car, Esc leaves it."""
    S = "window.__ship"
    M = f"{S}.world.movers.find(m => m.def?.id === 'arc_claw')"
    st = lambda: json.loads(b.eval(f"JSON.stringify({M}.state())"))  # noqa: E731
    b.open("?reset&play&at=arcade7", start=None)
    b.eval(f"(q => q && (q.hitAt = 1e12))({S}.world.movers.find(m => m.def?.id === 'haz_vrgirl_7'))")
    x = b.eval(f"{M}.def.x")
    b.teleport(x - 6, D7, "inside"); wait(0.3)
    # (Its pulse is the highlight's own since 2026-12-09: washed 24% at rest as the Arcade's machines, as deep as its colours need.)
    hl = b.eval(f"{S}.highlight.state().filter(e => e.key === 'thing:arc_claw')")
    ok = check(len(hl) == 1 and hl[0]["parts"][0]["mode"] == "rest" and abs(hl[0]["parts"][0]["rest"] - 0.24) < 1e-6 and 0.05 < hl[0]["parts"][0]["k"] < 0.3,
               "it pulses where E would play it: the highlight's pulse, from its wash at rest", hl)
    b.tap("e")
    ok &= check(wait_js(b, f"{M}.state().open", 2) and b.eval(f"{S}.viewing"), "E opens its screen; she is held", st())
    ok &= check(not any("claw" in h for h in b.eval(f"{S}.world.hintLog ?? []")), "no plate (the user: the controls are intuitive)", b.eval(f"{S}.world.hintLog"))
    wait(0.5)
    x0 = st()["x"]
    b.key("left", True); wait(0.6); b.key("left", False)
    s1 = st()
    ok &= check(s1["x"] < x0 - 10 and abs(s1["th"]) > 0.01, "← steers the trolley, the claw rocks", s1)
    wait_js(b, f"Math.abs({M}.screen.v) < 0.5", 3)
    L = json.loads(b.eval("JSON.stringify(window.__ship.cache.json.get('claw'))"))
    car_mid = b.eval(f"{M}.screen.car.x + {M}.screen.car.w / 2")
    def over(px):
        b.eval(f"(S => {{ S.x = {px}; S.v = 0; S.th = 0; S.w = 0; }})({M}.screen)")
    # a little off the car: gripped, and it slips out on the way up, back to the floor
    over(car_mid + 5)
    b.tap("e")
    ok &= check(wait_js(b, f"{M}.state().grab === 'car'", 4), "a drop 5 px off the car grips it", st())
    ok &= check(wait_js(b, f"{M}.state().phase === 'idle'", 6), "it slips out on the way up", st())
    s2 = st()
    ok &= check(s2["car"] and s2["car"]["vy"] == 0 and abs(s2["car"]["y"] + b.eval(f"{M}.screen.car.h") - 1 - L["floor"]) < 0.5 and not s2["won"],
                "the car back on the floor, not won", s2)
    # a plush: lifted, and back onto its own spot
    over(70 + 9)
    b.tap("e")
    ok &= check(wait_js(b, f"{M}.state().plush?.held === true", 4), "a drop on the octopus lifts it", st())
    ok &= check(wait_js(b, f"{M}.state().phase === 'idle' && !{M}.state().plush", 6), "it slips back onto its spot", st())
    # squarely over the car: caught, back up in the claw; steered, the weak claw lets it go on the way (its luck forced)
    def catch():
        cm = b.eval(f"{M}.screen.car.x + {M}.screen.car.w / 2")
        over(cm)
        b.tap("e")
        return wait_js(b, f"{M}.state().phase === 'idle' && {M}.state().grab === 'car'", 6)
    b.eval(f"{M}.slips = 0; window.__clawLuck = 1")
    ok &= check(catch(), "squarely over the car: caught, back up in the claw, hers to steer", st())
    b.key("right", True)
    ok &= check(wait_js(b, f"{M}.state().grab === null", 4), "steered, the weak claw lets it go on the way", st())
    b.key("right", False)
    ok &= check(wait_js(b, f"{M}.state().phase === 'idle' && {M}.state().car?.vy === 0", 4) and not st()["won"], "onto the floor", st())
    # caught again, the luck spent (two slips running): steered over the box, E opens the claw
    b.eval(f"{M}.slips = 2")
    ok &= check(catch(), "caught again", st())
    over(L["chute"])
    b.tap("e")
    ok &= check(wait_js(b, f"{M}.state().done === 'won'", 4), "over the box, E opens the claw: down the chute", st())
    ok &= check(wait_js(b, f"!{M}.state().open && {S}.save.keeps.includes('keep:cat:car')", 4), "the screen closes, the car is hers", st())
    ok &= check(wait_js(b, f"{S}.mode === 'play' && !{S}.viewing", 6), "and she is free", b.state())
    b.eval("window.__clawLuck = undefined")
    wait(0.5)
    b.tap("e")
    ok &= check(wait_js(b, f"{M}.state().open", 2) and st()["car"] is None, "again: the machine plays, no car in it", st())
    wait(0.6)
    b.tap("escape")
    return ok & check(wait_js(b, f"!{M}.state().open && {S}.mode === 'play' && !{S}.viewing", 3), "Esc leaves it", st())


def scenario_mishaps__vrgirl(b):
    """The Arcade's girl boxing in a VR headset (deck 7's play-test, 7, 2026-12-07): her round, always within her stretch, her planted
    foot still; passable only in her breather; a punch at her front, 41, on her bottom at the floor's level; bumped into at her back,
    41b; behind her the third punch; a hop from 60 px clears her; a tangerine punched back, and in her breather eaten; her cry;
    gone with the catch."""
    S = "window.__ship"
    b.open("?reset&play&stay&at=arcade7&tangerines=infinite", start=None)
    Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_vrgirl_7')"
    st = lambda: json.loads(b.eval(f"JSON.stringify({Q}.state())"))  # noqa: E731
    hit = lambda: b.eval(f"{S}.lastMishap?.id ?? null")  # noqa: E731
    gx, d = exact_x(192.05), json.loads(b.eval(f"JSON.stringify([{Q}.def.x0, {Q}.def.x1])"))
    b.eval(f"{S}.save.verbs.push('dash')")

    def stand(x, face=1, stage="puff", ms=0, way=-1, at=None):
        """Bumbusik there facing so, the girl in that moment of her round."""
        b.eval(f"{Q}.hitAt = 1e12")
        wait_js(b, f"{S}.mode === 'play' && !{S}.scareFrom && !{S}.isSafe()", 12)
        b.teleport(x, D7)
        wait(0.3)
        b.eval(f"(q => {{ const p = q.people[0]; p.x = {at or gx}; q.way = {way}; q.jab = 0; q.fit(); q.go('{stage}', {S}.time.now - {ms}); q.hitAt = 0; q.graceUntil = 0; "
               f"{S}.player.setFlipX({'true' if face < 0 else 'false'}); {S}.lastMishap = null; }})({Q})")

    ok, seen, xs, free = True, set(), [], set()
    stand(exact_x(189.2))
    for _ in range(240):
        wait(0.05)
        q = st()
        seen.add((q["stage"], q["way"]))
        xs.append(q["x"])
        if not q["blocking"]:
            free.add(q["stage"])
    ok &= check(len(seen) >= 6 and min(xs) >= d[0] - 14 and max(xs) <= d[1] + 14 and max(xs) - min(xs) > 70, "she marches, punches and takes a breather, both ways, in her stretch", (sorted(seen), min(xs), max(xs), d))
    ok &= check(free == {"puff"}, "she is passable only in her breather", free)
    # Past her in the breather, through her.
    stand(gx - 60, stage="puff")
    b.hold("right", 0.8)
    ok &= check(hit() is None and b.state()["x"] > gx + 30, "in her breather Bumbusik runs by", b.state())
    # A punch from the front.
    stand(gx - 34, stage="swing", at=gx)
    got = wait_js(b, f"!!{S}.lastMishap", 2)
    ok &= check(got and hit() == "41", "a punch at her front: 41", hit())
    ok &= check(wait_js(b, f"!!{Q}.gag?.down", 3) and abs(st()["gag"]["at"][1] - D7 - 1) < 1 and st()["gag"]["at"][0] < gx - 34, "back onto her bottom on the floor's level", st())
    ok &= check(wait_js(b, f"{Q}.stage === 'win'", 1), "the girl jumps for joy", st())
    ok &= check(wait_js(b, f"{S}.mode === 'play' && !{S}.scareFrom && !{Q}.gag", 8) and st()["stage"] != "win", "and she is back", st())
    # Behind the girl: the third punch; nothing before it.
    stand(gx + 18, face=-1, stage="swing", at=gx)
    wait(0.5)
    ok &= check(hit() is None, "behind her the first punches miss", hit())
    ok &= check(wait_js(b, f"!!{S}.lastMishap", 1.5) and hit() == "41", "the third, round behind her, does not: 41", hit())
    # Bumped into her back by the girl's march.
    stand(gx - 30, face=-1, stage="walk", at=gx)
    ok &= check(wait_js(b, f"!!{S}.lastMishap", 2) and hit() == "41b", "marched into at her back: 41b", hit())
    # A hop, taking off 60 px short.
    stand(gx - 170, stage="walk", at=gx)
    b.key("right", True)
    wait_js(b, f"{S}.player.x > {Q}.people[0].x - 66", 3)
    b.key("space", True)
    over = wait_js(b, f"{S}.player.x > {Q}.people[0].x + 55 || !!{S}.lastMishap", 3)
    b.key("space", False)
    b.key("right", False)
    ok &= check(over and hit() is None, "a hop from 60 px clears her", hit())
    # A tangerine at her fists; in her breather.
    for stage, want in (("walk", False), ("puff", True)):
        stand(gx - 150, stage=stage, at=gx)
        b.eval(f"window.__vt = {S}.loose.throw({gx} - 60, {D7} - 30, 240, -60, false); window.__vt.pickableAt = {S}.time.now + 9e9")
        wait(0.35)
        back = b.eval("window.__vt.img.body && window.__vt.img.body.velocity.x < -20")
        ok &= check(st()["eating"] == want and (want or back), "in her breather she eats a tangerine" if want else "a tangerine at her fists is punched back", (st(), back))
    ok &= check(wait_js(b, f"!{Q}.people[0].eating", 12) and st()["stage"] == "puff", "then breathes on", st())
    stand(gx - 100, stage="walk", at=gx)
    b.tap("d", 0.1)
    ok &= check(wait_js(b, f"{Q}.stage === 'puff'", 1), "her cry: a breather at once", st())
    b.open("?reset&play&at=arcade7&did=catch", start=None)
    wait(1.0)
    ok &= check(st()["gone"] and not b.eval(f"{Q}.people[0].sprite.visible"), "after the catch she is gone", st())
    return ok


def scenario_mishaps__entourage(b):
    """Entourage's racing drone and vending machine (deck 7's play-test, 3, 2026-12-07): the drone never through a ring but by
    its opening, never lower than her crawl; crawling under it nothing; on her standing, 38, spun, then sat at the floor's level
    with it on her head, the girl's goggles up; hit in a jump she spins at once, all the way down; the machine's cans within
    2.3 m of it, one rolling and one lying each the slip (1), standing by one nothing, a hop over one nothing; all of it over
    with the catch."""
    S = "window.__ship"
    b.open("?reset&play&at=entourage7&cards=all", start=None)
    Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_entourage')"
    hit = lambda: b.eval(f"{S}.lastMishap?.id ?? null")  # noqa: E731

    def stand(m, drone=False):
        """There, between hits; `drone`: it may touch her."""
        b.eval(f"{Q}.hitAt = 1e12")          # (none while she is being put there)
        wait_js(b, f"{S}.mode === 'play' && !{S}.scareFrom && !{S}.isSafe()", 12)
        b.teleport(exact_x(m), D7)
        b.eval(f"(m => {{ m.hitAt = {'-1e9' if drone else '1e12'}; m.slipAt = 0; }})({Q}); {S}.lastMishap = null; {S}.safeUntil = 0")
        wait(0.3)

    # Its flight, half a minute of it.
    stand(73.2)
    b.eval(f"(m => {{ const u = m.update; window.__fl = []; m.update = function (d, t) {{ u.call(m, d, t); window.__fl.push([m.px, m.def.y - m.py]); }}; }})({Q})")
    wait(30)
    fl, rings = b.eval("window.__fl"), b.eval(f"{Q}.def.rings")
    off = [f for f in fl if any(abs(f[0] - r) < 32 and not 53 < f[1] < 86 for r in rings)]
    sides = {sum(f[0] > r for r in rings) for f in fl}
    ok = check(not off and sides == {0, 1, 2}, "the drone crosses a ring only by its opening, both ways", (off[:2], sides))
    ok &= check(min(f[1] for f in fl) > 38, "and never comes down to her crawl", min(f[1] for f in fl))
    b.eval(f"delete ({Q}).update")

    # On her hands and knees, all the way under it.
    stand(72.6, True)
    b.key("down", True)
    wait(0.2)
    through = hold_until(b, ["left"], lambda _: b.eval(f"{S}.player.x < {exact_x(65.0)} || !!{S}.lastMishap"), 9)
    b.key("down", False)
    ok &= check(hit() is None and b.eval(f"{S}.player.x") < exact_x(65.2), "crawling, she comes through under it", (through, hit()))

    # On her, standing.
    dive = f"(m => {{ const p = {S}.player; m.x = p.x; m.h = m.def.y - p.body.top - 4; m.legs = []; m.t1 = {S}.time.now; m.leg(400, m.x, m.h); m.hitAt = -1e9; }})({Q})"
    stand(68.6)
    b.eval(dive)
    on = wait_js(b, f"{S}.lastMishap?.id === '38' && !!{Q}.gag", 2)
    head = b.eval(f"(m => [m.px, m.py])({Q})")
    ok &= check(on and abs(head[0] - exact_x(68.6)) < 16 and not b.eval(f"!!{S}.alert?.visible"), "on her: it is on her head and she spins (38), no word", (on, hit(), head, b.eval(f"[{S}.alert?.visible, {S}.alert?.text]")))
    sat = wait_js(b, f"{Q}.gag?.sitting", 4)
    pic = b.eval(f"[{Q}.pic.y, {Q}.pic.texture.key, {Q}.pilot.frame.name, {Q}.on !== null]")
    ok &= check(sat and pic[0] == D7 + 3 and pic[1] == "her" and 8 <= int(pic[2]) <= 16 and pic[3], "then she sits at the floor's level, it on her head, the girl's goggles up", (pic, D7))
    ok &= check(wait_js(b, f"!!{Q}.away", 3), "it wobbles off her")

    # In a jump: at once.
    stand(69.0)
    ok &= check(b.eval(f"{S}.player.visible && !{Q}.pic && !{Q}.on"), "at her checkpoint all of it is put away")
    b.key("space", True)
    wait(0.25)
    b.eval(dive)
    air = wait_js(b, f"!!{S}.gagPending && {Q}.air && !{S}.grounded && !{S}.player.visible && {Q}.pic?.texture.key === 'gags'", 1)
    b.key("space", False)
    down = wait_js(b, f"!!{Q}.gag && {S}.grounded", 2)
    ok &= check(air and down and hit() == "38", "hit in a jump, she spins at once, and on when she is down", (air, down, hit()))

    # The cans.
    stand(64.6)
    reach, lying = [], None
    for _ in range(150):
        wait(0.1)
        cans = b.eval(f"{Q}.cans.map(c => [c.x, c.rolling, c.way])")
        reach += [abs(c[0] - exact_x(61.0)) / 48 for c in cans]
        lying = next((c for c in cans if c[1] is False and c[2] > 0), None)
        if lying and len(reach) > 60:
            break
    ok &= check(lying and max(reach) < 2.3 and hit() is None, "the machine's cans stop within 2.3 m of it", (max(reach), lying, hit()))
    b.eval(f"(m => {{ m.jam = () => {{}}; m.cans.forEach(c => {{ c.way > 0 && Math.abs(c.x - {lying[0]}) < 1 ? c.t0 = {S}.time.now - 2500 : (c.live = false); }}); }})({Q})")
    b.teleport(lying[0], D7)
    wait(0.4)
    ok &= check(hit() is None, "standing on a can, nothing", hit())
    b.eval(f"{Q}.cans.forEach(c => c.t0 = {S}.time.now - 2500)")
    b.teleport(lying[0] + 70, D7)
    wait(0.2)
    b.eval(f"{Q}.cans.forEach(c => c.t0 = {S}.time.now - 2500)")
    b.key("left", True)
    b.key("space", True)
    wait(0.75)
    b.key("left", False)
    b.key("space", False)
    over = b.eval(f"{S}.player.x")
    ok &= check(hit() is None and over < lying[0] - 8, "a hop clears one", (hit(), over, lying[0]))
    wait(0.5)
    b.teleport(lying[0] + 60, D7)
    b.eval(f"(m => {{ m.cans.forEach(c => {{ c.t0 = {S}.time.now - 2500; }}); m.slipAt = 0; }})({Q})")
    b.key("left", True)
    slip = wait_js(b, f"{S}.lastMishap?.id === '1'", 1.5)
    b.key("left", False)
    ok &= check(slip and b.eval(f"{Q}.cans.some(c => c.kick)"), "run onto, a lying can is the slip (1), and shoots out from under her", hit())
    stand(62.6)
    b.eval(f"(m => {{ delete m.jam; m.shot = {{ phase: 'shake', at: 0 }}; const r = Math.random; Math.random = () => 0; m.jam({S}.time.now); Math.random = r; m.jam = () => {{}}; }})({Q})")
    roll = wait_js(b, f"{S}.lastMishap?.id === '1'", 2)
    ok &= check(roll, "a can rolling into her, the slip too", (hit(), b.eval(f"JSON.stringify({Q}.state().cans)")))

    # The evening of the catch.
    stand(73.2)
    b.eval(f"{S}.progress.setFlag('catch')")
    wait(0.5)
    q = json.loads(b.eval(f"JSON.stringify({Q}.state())"))
    ok &= check(int(q["pilot"]) == 17 and not q["cans"] and b.eval(f"{Q}.img.y") > D7 - 8, "after the catch: her beanbag empty, the drone on the floor", q)
    return ok


def scenario_region3__cards(b):
    """The casino's angry poker player (row 50 made over, 2026-12-07): as she comes he shakes, slams the table, his cards up
    and down round him; out of their reach no hit; then a high card over her head standing, a low one onto her shins: thrown
    down (37a), no word, the card on her legs, dropping off straight down, her own sit as deep as the others'; a hop clears a
    low one; beside his outburst, 37a; lying cards are nothing; on her face, the groping (36); from behind, on her belly
    (37b), the card dropping off too; all put away at her checkpoint."""
    S = "window.__ship"
    b.open("?reset&play&at=chips7", start=None)
    Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_cards_7')"
    X0 = exact_x(162.4)
    st = lambda: json.loads(b.eval(f"JSON.stringify({Q}.state())"))  # noqa: E731
    hit = lambda: b.eval(f"{S}.lastMishap?.id ?? null")  # noqa: E731

    def stand(x, hold=True):
        """There, facing aft, between his rounds (`hold`: no round of his own)."""
        wait_js(b, f"{S}.mode === 'play' && !{S}.scareFrom", 8)
        b.teleport(x, D7)
        b.eval(f"(m => {{ m.respawned(); m.coolUntil = {'1e12' if hold else '0'}; m.hitAt = -1e9; }})({Q}); {S}.lastMishap = null; {S}.safeUntil = 0; {S}.player.setFlipX(false)")
        wait(0.6)

    def begin(kind=None):
        b.eval(f"(m => {{ m.start({S}.time.now); const c = m.choose; m.choose = t => {{ delete m.choose; c.call(m, t); if (m.r) m.r.kind = {json.dumps(kind)} ?? m.r.kind; }}; }})({Q})")

    def card(dx, up, dir):
        """A thrown card of his `dx` px from her, `up` px over the floor."""
        b.eval(f"(m => {{ const p = {S}.player, c = m.card('throw', p.x + {dx}, p.y - {up}, {{ dir: {dir}, lane: {up}, x0: p.x + {dx}, y0: p.y - {up}, rate: 22, k0: 0 }}); }})({Q})")

    # As she comes: the tell, the outburst, out of its reach.
    stand(X0 - 290, hold=False)
    b.key("right", True)
    on = wait_js(b, f"{Q}.state().stage === 'boil'", 4)
    gap = b.eval(f"{X0} - {S}.player.x")
    wait(0.3)
    b.key("right", False)
    air = 0
    for _ in range(40):
        wait(0.05)
        air = max(air, sum(c[0] == "spray" for c in st()["air"]))
        if st()["n"]:
            break
    q = st()
    ok = check(on and 150 < gap <= 200 and air == 13 and hit() is None, "as she comes he shakes, then 13 cards fly; stopped in time, none touches her", (gap, air, hit()))
    ok &= check(q["stage"] == "turn" and q["dir"] == -1, "then he turns to her", q)
    kinds = []
    for _ in range(120):
        wait(0.05)
        q = st()
        if q["kind"] and len(kinds) < q["n"]:
            kinds.append(q["kind"])
        if len(kinds) == 2 or q["stage"] is None:
            break
    ok &= check(sorted(kinds) == ["high", "low"], "the first two he throws are never the same", kinds)

    # A high one over her head, standing; the low one after it on her shins.
    stand(X0 - 170)
    begin("high")
    over = wait_js(b, f"{Q}.cards.some(c => c.kind === 'throw' && c.x < {S}.player.x - 12)", 6)
    ok &= check(over and hit() is None, "standing, the high card passes over her head", (over, hit()))
    got = wait_js(b, f"{S}.lastMishap?.id === '37a'", 4)
    face = b.eval(f"(f => f && [f.part, f.seen])({Q}.face)")
    ok &= check(got and face == ["legs", False] and not b.eval(f"!!{S}.alert?.visible"), "the low one on her shins: thrown down (37a), the card on her legs, no word", (hit(), face))
    sat = wait_js(b, f"{Q}.state().pic?.[2] === 'her-dazed-sit-plain'", 3)
    ok &= check(sat and st()["pic"][1] == D7 + 3, "she ends in her own sit, as deep as the others", st()["pic"])
    wait(0.5)
    x = st()["face"][0]
    drop = wait_js(b, f"{Q}.state().face?.[2]", 2)
    xs = []
    for _ in range(9):
        wait(0.06)
        xs.append(st()["face"][:2])
    ok &= check(drop and all(abs(q[0] - x) <= 1 for q in xs) and xs[-1][1] == D7 + 2, "the card falls straight down off her to the floor", (x, xs))
    back = wait_js(b, f"{S}.mode === 'play' && !{S}.scareFrom && !{Q}.face && !{Q}.pic && !{Q}.cards.length", 8)
    ok &= check(back, "at her checkpoint all of it is put away", st())

    # A hop clears a low one.
    stand(X0 - 170)
    begin("low")
    wait_js(b, f"{Q}.cards.some(c => c.kind === 'throw' && c.x < {S}.player.x + 45)", 6)
    b.key("space", True)
    by = wait_js(b, f"{Q}.cards.some(c => c.kind === 'throw' && c.x < {S}.player.x - 15)", 2)
    b.key("space", False)
    ok &= check(by and hit() is None, "a hop clears the low card", hit())

    # Beside his outburst; then the cards lying about are nothing.
    # (A random burst misses her there about once in a hundred: the seed's draw can be that one, so up to three.)
    for _ in range(3):
        stand(X0 - 50)
        begin()
        if wait_js(b, f"!!{S}.lastMishap", 2.3):
            break
    ok &= check(hit() == "37a", "beside his outburst she is thrown down", hit())
    stand(X0 - 170)
    b.eval(f"{Q}.burst({S}.time.now)")
    lay = wait_js(b, f"{Q}.state().lying >= 12 && {Q}.state().air.length === 0", 4)
    b.key("right", True)
    past = wait_js(b, f"{S}.player.x > {X0 + 60} || !!{S}.lastMishap", 4)
    b.key("right", False)
    ok &= check(lay and past and hit() is None, "lying cards are nothing: she runs over them", hit())

    # On her face: the groping. From behind: on her belly, and the card drops off her too.
    stand(X0 - 170)
    card(24, 49, -1)
    got = wait_js(b, f"{S}.lastMishap?.id === '36' && {Q}.state().pic?.[2] === 'gag-card-grope'", 2)
    ok &= check(got, "a card on her face: she gropes about (36)", (hit(), st()["pic"]))
    stand(X0 - 170)
    card(-24, 14, 1)
    got = wait_js(b, f"{S}.lastMishap?.id === '37b' && {Q}.state().pic?.[2] === 'her-dazed-lie'", 3)
    drop = wait_js(b, f"{Q}.state().face?.[2]", 3)
    ok &= check(got and drop, "from behind: flat on her belly (37b), the card dropping off her", (hit(), st()["face"]))
    return ok


def scenario_region3__perfume(b):
    """Tradewinds' perfume tester (row 23, as the user settled it, 2026-12-06): out of her reach she sprays now and then,
    no hit; the spray comes back at her and its cloud covers her: standing beside her on either side, the dust's coughing fit (32); the carton
    rolled past her by a hop, a spray of hers under way: the cloud gone, she turns to us tapping her foot, no hit (EK: a
    ride past her is always safe); stopped in front of her, the carton blocks her (no spray, in profile); moved off, she
    sprays again."""
    S = "window.__ship"
    PF = f"{S}.world.movers.find(m => m.def?.id === 'haz_perfume_7')"
    DL = f"{S}.world.movers.find(m => m.def?.id === 'haz_carton_7')"
    st = lambda: b.eval(f"{PF}.state()")
    hit = lambda: b.eval(f"{S}.lastMishap?.id ?? null")

    def fresh():
        """A new game at the carton, her own first spray (begun as she came) waited out and the next held."""
        b.open("?reset&play&at=carton7")
        b.eval(f"{PF}.next = 1e12")
        wait_js(b, f"{PF}.state().mode === 'idle' && {PF}.puffs.length === 0", 4)

    b.open("?reset&play&at=carton7")
    floor, sx = b.eval(f"[{PF}.def.y, {PF}.def.x]")
    # Out of her reach: she sprays now and then, no hit.
    b.teleport(exact_x(177.5), floor, "inside"); wait(0.3)
    sprays, was, end = 0, False, now() + 12
    while now() < end and sprays < 2:
        wait(0.1)
        on = st()["spraying"]
        sprays += on and not was
        was = on
    ok = check(sprays >= 2 and hit() is None, "out of her reach she sprays now and then, no hit", (sprays, hit()))
    # The cloud round her, on either side of her: 32.
    for m in (174.2, 173.4):
        fresh()
        b.teleport(exact_x(m), floor, "inside"); wait(0.3)
        b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0; {PF}.begin()")
        got = wait_js(b, f"{S}.lastMishap?.id === '32'", 3)
        ok &= check(got, f"standing by her at {m} m, her cloud: the dust's coughing fit (32)", (hit(), st()))
    # The carton rolled past her by a hop, a spray of hers under way: the cloud gone, she faces us tapping, no hit.
    fresh()
    b.eval(f"(m => {{ m.x = m.img.x = m.zone.x = {exact_x(176.4)}; m.zone.body.updateFromGameObject(); }})({DL})")
    c = b.eval(f"{DL}.x")
    b.teleport(c + 88, floor, "inside"); wait(0.3)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0; {PF}.begin()")
    b.key("left", True)
    end, jumped, fronts, taps, puffs = now() + 6, 0, 0, True, []
    while now() < end:
        wait(1 / 60)
        dx, rolling, s1, fr = b.eval(f"[{S}.player.x - {DL}.x, {DL}.rolling !== null, {PF}.state(), {PF}.person().meta.anims.tap]")
        if not jumped and abs(dx) <= 44:
            b.key("space", True); jumped = now()
        elif jumped and now() - jumped >= 0.08:
            b.key("space", False)
        if jumped and abs(dx) <= 8:
            b.key("left", False)
        if rolling and s1["mode"] == "front":
            fronts += 1
            taps &= s1["frame"] in fr
            puffs.append(s1["puffs"])
        if jumped and not rolling and fronts:
            break
    b.key("left", False); b.key("space", False)
    ok &= check(fronts > 5 and taps and not any(puffs) and hit() is None,
                "the carton rolled past her: her spray held, the cloud gone, she faces us tapping, no hit", (fronts, taps, puffs[:3], hit()))
    wait(0.5)
    gap = b.eval(f"Math.abs({DL}.x - {sx})")
    ok &= check(gap < 32 and st()["mode"] == "blocked", "stopped in front of her: it blocks her", (gap, st()))
    b.teleport(exact_x(178.0), floor, "inside")
    b.eval(f"{PF}.next = 0")
    sprays, end = 0, now() + 7
    while now() < end:
        wait(0.1)
        sprays += st()["spraying"]
    idle = b.eval(f"(p => p.meta.anims.idle.includes(p.sprite.frame.name) || p.sprite.frame.name === p.meta.stand)({PF}.person())")
    ok &= check(not sprays and st()["mode"] == "blocked" and idle, "blocked, she never sprays, in profile with the bottle down", (sprays, st(), idle))
    # Moved off: she sprays again.
    b.eval(f"(m => {{ m.x = m.img.x = m.zone.x = {exact_x(180.5)}; m.zone.body.updateFromGameObject(); }})({DL})")
    again = wait_js(b, f"{PF}.state().spraying", 8)
    ok &= check(again, "the carton moved off: she sprays again", st())
    return ok


def scenario_region3__carton(b):
    """Deck 7's duty-free carton on its cart (row 31, as the user had it after playing, 2026-12-06): in the shop's middle;
    every hop onto it rolls it 2.5 m the way of the hop, slowing to a stop, she held standing where she lands (a key held
    moves her not at all on it) until it has almost stopped; hopped onto again from behind, again and again, it rolls on,
    until the shop's forward glass door stops it at its face; from its top there she opens that door by E; a hop on the
    spot facing aft rolls it back, and riding over the basket she takes its tangerine; the carton is drawn in front of the
    tangerine and behind her."""
    S = "window.__ship"
    M = f"{S}.world.movers.find(m => m.def?.id === 'haz_carton_7')"
    b.open("?reset&play&at=carton7")
    # (Row 23's perfume tester held still: this case is the carton's; `region3.perfume` is hers.)
    b.eval(f"{S}.world.movers.find(m => m.def?.id === 'haz_perfume_7').update = () => {{}}")
    x, lo, hi, floor = b.eval(f"(m => [m.def.x, m.span.lo, m.span.hi, m.def.y])({M})")
    cx = lambda: b.eval(f"Math.round({M}.x)")
    on = lambda: b.eval(f"(m => m.on({S}.player))({M})")
    R = 120                                 # (2.5 m)
    ok = check(cx() == x and lo < exact_x(173) and hi > exact_x(185), "the carton stands in the shop's middle, its way door to door",
               (cx(), x, lo, hi))
    ok &= check(b.eval(f"(m => {S}.tangerines.filter(t => t.id === 'tan_7_tradewinds').every(t => t.sprite.depth < m.img.depth) && m.img.depth < {S}.player.depth)({M})"),
                "drawn in front of the basket's tangerine and behind her")

    def hop_on(key, run=88):
        """From `run` px behind it, running with `key` held, a short hop onto it; the key let go over it, held again while
        it rolls (it must not move her). The samples of her place on it and the scene's mode while it rolls."""
        c = b.eval(f"{M}.x")
        b.teleport(c + (run if key == "left" else -run), floor, "inside"); wait(0.3)
        b.key(key, True)
        end, jumped, gaps, modes = now() + 5, 0, [], []
        while now() < end:
            wait(1 / 60)
            dx = b.eval(f"{S}.player.x - {M}.x")
            if not jumped and abs(dx) <= 44:
                b.key("space", True); jumped = now()
            elif jumped and now() - jumped >= 0.08:
                b.key("space", False)       # (a short hop, timed by the clock: her running jump is 103 px long)
            if jumped and abs(dx) <= 8 and not gaps:
                b.key(key, False)           # (over it: let go, as a player lands on it)
            rolling, gap, mode = b.eval(f"(m => [m.rolling !== null, {S}.player.x - m.x, {S}.mode])({M})")   # (one look)
            if rolling:
                b.key(key, True)
                gaps.append(round(gap, 1)); modes.append(mode)
            elif gaps:
                break
        b.key(key, False); b.key("space", False)
        return gaps, modes

    # Hopped onto running forward: 2.5 m, held where she lands, free as it almost stops.
    gaps, modes = hop_on("left")
    held = [g for g, m in zip(gaps, modes) if m == "scripted"]
    ok &= check(len(held) > 5 and max(held) - min(held) <= 0.5 and modes[0] == "scripted",
                "held where she lands, the key held moving her not at all", (len(gaps), held[:2], held[-2:], modes[-3:]))
    wait(0.3)
    ok &= check(cx() == x - R and b.state()["mode"] == "play", "it rolled 2.5 m forward, she free", (cx(), x - R, b.state()))
    # Again and again from behind it: it rolls on each time, until the forward door stops it.
    for k in range(4):
        before = cx()
        hop_on("left"); wait(0.3)
        ok &= check(cx() < before, f"hopped onto again ({k + 2}): it rolls on", (before, cx()))
        if cx() == round(lo):
            break
    ok &= check(cx() == round(lo), "until the forward glass door stops it at its face", (cx(), lo))
    # From its top there, E opens that door.
    b.teleport(cx(), floor - b.eval(f"{M}.h"), "inside"); wait(0.4)
    ok &= check(on(), "standing on it at the door", b.state())
    door = "part-door-7-172"
    ok &= check(f"bulkhead:{door}" in b.eval(f"JSON.stringify({S}.highlight.state())"), "there the door pulses",
                b.eval(f"JSON.stringify({S}.highlight.state())"))
    b.tap("e"); wait(0.3)
    ok &= check(b.eval(f"{S}.bulkheads.find(d => d.id === '{door}').open"), "from its top, E opens the door", b.state())
    # A hop on the spot facing aft: back 2.5 m; then over the basket, her taking its tangerine.
    b.tap("right", 0.05); wait(0.3)
    a0 = cx()
    b.tap("space", 0.1)
    ok &= check(wait_js(b, f"{M}.rolling !== null", 2) and wait_js(b, f"{M}.rolling === null", 4) and cx() == a0 + R,
                "a hop on the spot facing aft: 2.5 m aft", (a0, cx()))
    b.eval(f"(m => {{ m.x = m.img.x = m.zone.x = {round(exact_x(181.2))}; m.zone.body.updateFromGameObject(); }})({M})")
    t0 = b.state()["tangerines"]
    hop_on("right"); wait(0.3)
    ok &= check(b.state()["tangerines"] == t0 + 1, "riding over the basket she took its tangerine", (cx(), b.state()))
    print("errors:", b.eval("window.__errors || []"))
    return ok


def scenario_region3(b):
    """Region 3 (docs/build-plan.md, step 3): the theatre and deck 7 aft: the casino's chips, the
    jackpot, the drop onto the stage, near-catch 3 (the rival down the trap door, Bumbot up the fly
    rope), the swinging light, the bow, the pills from deck 4 and the Entertainment card, the
    dressing room's book, the lighting booth's photo, the red trunk to deck 9."""
    enter_region3(b)
    ok = True
    # The ways that open with region 3.
    s = climb(b, "stairs-aft-5-6", 2.6)
    ok &= check(s["mode"] == "stairs", "the aft stairs 5-6: the rehearsal's rope is gone", s)
    ok &= check(use_door(b, 7, 110, -1), "Magnum's door opens from the midship lobby")
    # The casino's chip machine (after refinement 16, 2026-12-06): the casino lady on its stool pulls its lever; a loss
    # stops its reels on a mix, a win on three sevens and pours its chips out of the tray onto the floor; running on the
    # chips she slips.
    spill = "window.__ship.world.movers.find(m => m.constructor.name === 'ChipMachine')"
    ok &= check(js(b, f"!!{spill} && {spill}.ok"), "the chip machine is drawn by its pieces, the lady on its stool")
    x = js(b, f"{spill}.def.x")
    # (The one machine that spills now, 166.8 m, since the two by the jackpot went, 2026-12-06, is under deck 8's
    # steward's round, whose cart stops her at the top of a hop on deck 7 (his test is her feet within 100 px of his
    # floor; offered to the user as a fault): parked at the far end of his round while the chips are checked.)
    js(b, f"(r => {{ if (r) {{ r.x = Math.abs(r.def.x0 - {x}) > Math.abs(r.def.x1 - {x}) ? r.def.x0 : r.def.x1; r.until = window.__ship.time.now + 600000; }} }})"
          f"(window.__ship.world.movers.find(m => m.constructor.name === 'Rounds' && m.def.x0 < {x} && m.def.x1 > {x}))")
    # (And deck 7's angry poker player, 2 m forward of the chips, row 50 of 2026-12-07: he loses as she comes at him, and
    # his cards met her at the start of the run-up to the chips, so that "a running jump over them" ended at her
    # checkpoint; held while the chips are checked, let go after. Found 2026-12-12.)
    sharp = "window.__ship.world.movers.find(m => m.constructor.name === 'CardSharp')"
    js(b, f"(m => {{ if (m) {{ m.respawned(); m.coolUntil = window.__ship.time.now + 600000; }} }})({sharp})")
    b.teleport(x - 150, D7)
    js(b, f"(m => {{ m.round = null; m.forceWin = false; m.next = window.__ship.time.now; }})({spill})")
    pours = js(b, f"{spill}.pours")
    ok &= check(wait_js(b, f"{spill}.lever.frame.name === '12-lt'", 3), "the lady pulls its lever: the knob down in her fist")
    ok &= check(wait_js(b, f"!{spill}.round", 6) and js(b, f"{spill}.reels.frame.name").startswith("lose")
                and js(b, f"{spill}.pours") == pours, "a loss: its reels stop on a mix, no chips",
                (js(b, f"{spill}.reels.frame.name"), js(b, f"{spill}.pours")))
    js(b, f"(m => {{ m.forceWin = true; m.next = window.__ship.time.now; m.hold = true; }})({spill})")
    ok &= check(wait_js(b, f"!!({spill}.round && {spill}.round.lying)", 8) and js(b, f"{spill}.reels.frame.name") == "win-lt",
                "a win: three sevens, and its chips are on the floor", js(b, f"{spill}.reels.frame.name"))
    wait(1.0)
    b.shot("region3-chips")
    b.teleport(x - 20, D7)
    wait(0.5)
    ok &= check(b.state()["mode"] == "play", "standing still on them is nothing", b.state())
    half = js(b, f"{spill}.def.half")
    b.teleport(x - half - 50, D7)
    hold_until(b, "right", lambda s: s["x"] >= x - half - 14, 3)
    b.hold(["right", "space"], 0.85)
    ok &= check(b.state()["mode"] == "play" and b.state()["x"] > x + half, "nor is a running jump over them", b.state())
    b.teleport(x + 20, D7)
    b.hold("left", 0.5)
    ok &= check(b.state()["mode"] == "scripted" and "Whoa" in alert(b), "running on them: slipped", alert(b))
    wait(2.8)
    js(b, f"(m => {{ m.hold = false; m.round = null; m.chips.clear(); m.next = window.__ship.time.now + 600000; }})({spill})")
    js(b, "window.__ship.world.movers.filter(m => m.constructor.name === 'Rounds').forEach(r => { r.until = 0; })")
    js(b, f"(m => {{ if (m) m.coolUntil = window.__ship.time.now + 1000; }})({sharp})")
    # The jackpot machine pays her (refinement 16, 2026-12-06, its glint gone): she pulls its lever from its side, its reels stop on
    # three tangerines, and they come out of its tray onto the carpet ahead of her, not under her; she walks over them.
    jx = js(b, "window.__ship.world.things.find(t => t.id === 'sec_jackpot').x")
    b.teleport(jx - 8, D7)
    wait(0.3)
    had = b.state()["tangerines"]
    b.tap("e")
    ok &= check(wait_js(b, "window.__ship.world.jackpot.run !== null", 3), "E at the jackpot machine: she pulls its lever")
    ok &= check(wait_flag(b, "jackpot", 10), "its reels stop, it pays: jackpot", flags(b))
    st = b.state()
    lie = js(b, "window.__ship.tangerines.filter(t => t.id.startsWith('tan_7_jackpot') && t.sprite.active).map(t => t.sprite.x)")
    ok &= check(abs(st["x"] - (jx + 39)) <= 1 and st["tangerines"] == had, "she pulled from the lever's side, nothing at her feet", st)
    ok &= check(len(lie) == 3 and all(st["x"] - x > 12 for x in lie), "three tangerines lie ahead of her, none under her", lie)
    ok &= check(js(b, "window.__ship.world.jackpot.reels.frame.name").startswith("won"), "its reels stay on three tangerines")
    b.shot("region3-jackpot")
    b.hold("left", 1.4)
    ok &= check(b.state()["tangerines"] == had + 3, "she walks over them: three tangerines", b.state())
    # (The Art Gallery's cat: `region3.portrait`.)
    # The lighting booth and the stage door want the Entertainment card.
    booth = room(b, "lighting")
    b.teleport(booth["doors"][0]["outX"], D7)
    b.tap("e")
    wait(0.4)
    ok &= check(route(b) == "inside" and "Entertainment" in alert(b), "the lighting booth wants the Entertainment card", alert(b))
    # Off the balcony's end, down onto the stage: no scare.
    st = js(b, "window.__ship.world.data.stage")
    # (Before the beat, from in front of the stage: 154 px from Bumbot she is taken, near-catch 3 as remade,
    # `region3.stage`; so the stage is looked at from the house, and its hatch cannot be stood on yet.)
    b.teleport(exact_x(242.5), D6)
    wait(0.4)
    ok &= check(person(b, "npc_stagemanager")["on"] and person(b, "amb_dancer_her")["on"] and not person(b, "amb_dancer_her_off")["on"],
                "the stage manager with his dancers, rehearsing")
    b.shot("region3-stage")
    stage = "window.__ship.world.story.stage"
    ok &= check(js(b, f"{stage}.shut.visible") and not js(b, f"{stage}.open.visible"), "the stage's hatch is shut before the beat")
    b.teleport(exact_x(243.0), D7)
    b.hold("right", 0.8)
    ok &= check(b.state()["y"] == D7, "the balcony's front holds her", b.state())
    hold_until(b, ["right", "space"], lambda s: s["y"] == D6, 4)
    wait(0.3)
    s = b.state()
    ok &= check(s["y"] == D6 and s["mode"] in ("play", "scripted"), "hopped, she drops onto the stage: no scare", s)
    # Near-catch 3 (where she landed, or as she walks on).
    hold_until(b, "right", lambda s: s["mode"] == "scripted" or "bb3" in flags(b), 4)
    wait(1.0)
    b.shot("region3-rival")
    ok &= check(wait_flag(b, "bb3", 16), "near-catch 3: the rival goes down the trap door, Bumbot up the fly rope", flags(b))
    ok &= check(js(b, f"{stage}.open.visible") and not js(b, f"{stage}.shut.visible"), "the trap door stays open")
    ok &= check(not person(b, "amb_dancer_her")["on"] and person(b, "amb_dancer_her_off")["on"], "the dancers stand where they rehearsed, stopped")
    light = "window.__ship.world.movers.find(m => m.lamp)"
    wait(1.2)
    ok &= check(js(b, f"{light}.lamp.swinging"), "and the stage light swings")
    wait(4.0)
    ok &= check(b.state()["mode"] == "play", "where the scene left her it does not reach her", b.state())
    b.shot("region3-after")
    # He wants his pills; she has none yet. (Aft of centre stage since 2026-11-24.)
    # (On his forward side: aft of him is her bow's spot since 2026-12-05, and he stands 20 px forward once the stage is
    # cleared.)
    b.teleport(js(b, "window.__ship.world.people.byId.npc_stagemanager.x") - 24, D6)
    wait(0.4)
    ok &= check(js(b, "window.__ship.world.people.byId.npc_stagemanager.bubbleItems[0].visible"), "the stage manager shows a pill bottle")
    b.tap("e")
    wait(0.5)
    ok &= check("ent" not in save_list(b, "cards") and b.state()["mode"] == "play", "E without them: nothing yet")
    # The bow, aft of the open trap door where the dancers stood (the user, 2026-12-05: there, and 1 s still, not 3).
    b.teleport(exact_x(248.95), D6)
    wait(1.4)
    ok &= check(b.state()["mode"] == "scripted" and js(b, "window.__ship.player.anims.currentAnim.key") == "her-bow",
                "a second still where the dancers stood: she bows to the house", b.state())
    b.shot("region3-bow")
    wait(2.2)
    # The light at the bottom of its swing.
    b.teleport(js(b, f"{light}.def.x"), D6)
    end = now() + 4
    hit = False
    while now() < end and not hit:
        hit = b.state()["mode"] == "scripted"
        wait(0.05)
    ok &= check(hit and "Ouch" in alert(b), "under the swinging light: bonked", alert(b))
    ok &= check(js(b, "window.__ship.worldLayer.list.some(o => /^gags-jog-(spin|shoved)/.test(o.anims?.currentAnim?.key || ''))"),
                "12a or 12b: the jogger's spin or belly-flop (the user, 2026-11-19: reuse)")
    # (Until she is back at her checkpoint, not for a time: the gag is longer than the fall it replaced.)
    b.wait_for("window.__ship.mode === 'play'", 8)
    wait(0.3)
    # The open trap door: one deck down onto the galley's flour sacks, beside the rival.
    b.teleport(st["trapX"], D6)
    wait(1.6)
    ok &= check(route(b) == "galley" and b.state()["mode"] == "play", "into the open trap door: the galley, no scare", (route(b), b.state()))
    ok &= check(person(b, "riv_galley")["on"], "where the security officer sits in the flour")
    b.shot("region3-galley")
    g = room(b, "galley")
    b.teleport(g["doors"][0]["x"], D5, "galley")
    b.tap("e")
    wait(0.9)
    ok &= check(route(b) == "inside" and b.state()["y"] == D5, "out of the galley on deck 5", b.state())
    # The pills, down the theatre's trunk and back; his card.
    ok &= check(pills_for_the_stage_manager(b), "his pills from his cabin on deck 4: he hands over the Entertainment card", save_list(b, "cards"))
    wait(0.5)
    ok &= check(not js(b, "window.__ship.world.people.byId.npc_stagemanager.bubbleItems[0].visible"), "his bubble is gone")
    b.shot("region3-card")
    # With the card: the dressing room's book, the lighting booth's photo.
    dr = room(b, "dressing")
    b.teleport(dr["doors"][0]["outX"], D6)
    b.tap("e")
    wait(0.9)
    ok &= check(route(b) == "dressing", "the stage door opens", route(b))
    b.teleport(dr["x0"] + 118, D6, "dressing")
    b.shot("region3-dressing")
    b.tap("e")
    wait(0.4)
    ok &= check(js(b, "window.__ship.save.books['3']") == "held", "the third book, on the make-up table")
    b.teleport(dr["doors"][0]["x"], D6, "dressing")
    b.tap("e")
    wait(0.9)
    b.teleport(booth["doors"][0]["outX"], D7)
    b.tap("e")
    wait(0.9)
    ok &= check(route(b) == "lighting", "the lighting booth opens", route(b))
    b.teleport(booth["x0"] + 459, D7, "lighting")
    b.shot("region3-catwalk")
    b.tap("e")
    wait(0.9)
    ok &= check(b.state()["mode"] == "scripted", "the words scratched into the catwalk's railing at its end", b.state())
    b.tap("e")
    wait(0.6)
    ok &= check("sec_engraving" in save_list(b, "seen"), "seen")
    b.teleport(booth["doors"][0]["x"], D7, "lighting")
    b.tap("e")
    wait(0.9)
    # The way on: the red trunk from Bliss up to deck 9.
    b.teleport(trunk_x("magnums"), D6)
    b.tap("e")
    hold_until(b, "up", lambda s: s["y"] == D9, 9)
    b.hold("right", 0.6)
    ok &= check(4 in save_list(b, "regions"), "up the red trunk from Bliss to deck 9: region 4", b.state())
    return ok


def scenario_sweep(b):
    b.open("?reset&play")
    b.eval("window.__ship.progress.frozen = true")      # teleporting round the ship opens nothing
    ok = True
    # Every card flight is shut going up without its card, and free coming down (its escape side);
    # every block stops her both ways.
    for (core, deck), lock in FLIGHT_LOCKS.items():
        if core == "atrium":
            continue
        name = f"stairs-{core}-{deck - 1}-{deck}"
        s = climb(b, name, 0.5)
        ok &= check(s["mode"] == "play" and s["y"] == floor_y(deck - 1), f"{name} shut going up ({lock[1]})", alert(b))
        _, (x1, y1) = flight_feet(name)
        b.teleport(x1, y1)
        b.hold("down", 0.5)
        s = b.state()
        ok &= check(s["mode"] == "play", f"{name} coming down: blocked", s)
    # The atrium's blocks, at the foot of each blocked flight. (The photographer's flash held: the foot of the 5-6 flight is
    # in his session's light since deck 5's fill, 2026-11-29, and its flash posed her there, `scripted`, on its clock.)
    b.eval("(st => (st.flashOf ?? []).forEach(q => { q.at = Infinity; }))(window.__ship.world.story)")
    for (core, deck), lock in FLIGHT_LOCKS.items():
        if core != "atrium":
            continue
        foot = b.eval(f"(f => [f.bottom.x, f.bottom.y])(window.__ship.flights.find(f => f.name.startsWith('stairs-atrium-{deck - 1}-')))")
        b.teleport(*foot)
        b.hold("up", 0.5)
        s = b.state()
        ok &= check(s["mode"] == "play", f"the atrium's stairs {deck - 1}-{deck} blocked ({lock[1]})", alert(b))
        # (And from each arm's top, coming down: a block stops her both ways.)
        for top in b.eval("(t => [t[-1], t[1]])(window.__ship.shoe.tops)"):
            b.teleport(top["x"], top["y"])
            b.hold("down", 0.5)
            ok &= check(b.state()["mode"] == "play", f"and from its top at {top['x']} coming down", b.state())
    b.eval("(st => (st.flashOf ?? []).forEach(q => { q.at = null; }))(window.__ship.world.story)")
    # Every locked door, from its locked side; a card door opens from its free side.
    for (deck, m), lock in DOOR_LOCKS.items():
        if (deck, m) in ((11, 74), (10, 40)):
            continue      # the spa's and the bridge's own doors, checked by their names below
        sides = [-1, 1] if lock[0] in ("flag", "block") else [s for s in (-1, 1) if s != lock[-1]]
        for side in sides:
            ok &= check(not use_door(b, deck, m, side), f"the door on deck {deck} at {m} m shut from the {'bow' if side < 0 else 'stern'} side ({lock[0]})")
        if lock[0] in ("oneway", "card") and lock[-1]:
            ok &= check(use_door(b, deck, m, lock[-1]), f"and open from the other side")
    for name, deck, m in (("spa-door", 11, 74), ("bridge-door", 10, 40)):
        b.teleport(exact_x(m) + 16, floor_y(deck))
        b.tap("e")
        wait(0.15)
        ok &= check(not door_open(b, name), f"{name}: gold, shut", alert(b))
    # The walls at the decks' ends: walking into a locked face, she stays out.
    for (deck, end), lock in END_WALL_LOCKS.items():
        bx = b.eval(f"window.__ship.progress.barriers.filter(b => b.id === 'end-wall-{deck}-{end}').map(b => b.x)")
        side = 1 if lock[0] != "oneway" or lock[1] < 0 else -1      # the locked side
        x = max(bx) + 40 if side > 0 else min(bx) - 40
        b.teleport(x, floor_y(deck))
        b.hold("left" if side > 0 else "right", 1.0)
        s = b.state()
        held = s["x"] >= max(bx) if side > 0 else s["x"] <= min(bx)
        ok &= check(held, f"deck {deck}'s {end} end wall holds her on its locked side ({lock[0]})", s)
    # The plan's rooms: a card door stays shut without its card; an aired balcony cabin's corridor
    # door is shut from the corridor.
    doors = b.eval("Object.values(window.__ship.world.rooms).filter(r => r.def).flatMap(r => r.doors.filter(d => d.lock).map(d => "
                   "({ id: d.id, x: d.outX, y: d.outY, route: d.outRoute, lock: d.lock })))")
    for d in doors:
        if d["lock"].startswith("flag"):
            continue          # the balcony guest's own door, opened from inside (region 7's step)
        b.teleport(d["x"], d["y"], d["route"])
        b.tap("e")
        wait(0.4)
        ok &= check(route(b) == d["route"], f"the door of {d['id']} shut ({d['lock']})", route(b))
    ok &= check(len(doors) >= 12, "every locked room door was tried", len(doors))
    # The lifeboat station's ladder wants the Deck card from below, at its foot and at its reader; it stays folded (D6).
    gate = b.eval("window.__ship.world.ladders[0]")
    b.teleport(gate["x"], gate["y0"], "promenade")
    b.hold("up", 0.5)
    ok &= check(b.state()["mode"] == "play" and "Deck" in alert(b), "the boat walkway's ladder wants the Deck card", alert(b))
    wait(1.2)
    b.teleport(gate["x"] + 12, gate["y0"], "promenade")
    wait(0.3)
    b.tap("e")
    wait(0.2)
    ok &= check("Deck" in alert(b) and b.eval("window.__ship.world.ladders[0].down") == 0,
                "E at its reader wants it too, and the ladder stays folded up", alert(b))
    # The bridge's hatch is shut until the alarm. (Near-catch 6 held: under the hatch she is in its scene's reach since its
    # remake, 2026-11-25, and Bumbot is there for her whenever she comes near: the scene took her, `scripted`.)
    hatch = b.eval("window.__ship.world.gates[0].x")
    b.eval("window.__ship.world.story.bridge.cat.gone = true")
    b.teleport(hatch, D10)
    b.hold("up", 0.6)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["y"] == D10, "the bridge's hatch is shut before the alarm", s)
    b.eval("window.__ship.world.story.bridge.cat.gone = false")
    # The Spinnaker balcony's windscreen bars the jump down to the balcony forward of the spa.
    b.teleport(x_of(34), D12)
    b.hold("left", 1.0)
    b.hold(["left", "space"], 0.8)
    b.hold("left", 0.6)
    s = b.state()
    ok &= check(s["y"] == D12, "deck 12's windscreen can't be jumped", s)
    # The verbs are learned: no climb up a post without the socks, no glide without the parasol, no crawl
    # before the linen room's beat, no dash before the first sight of him.
    s = climb_post(b, 233, 1, D11)
    ok &= check(s["y"] == D11 and s["mode"] == "play", "no climb up the sun cover's post without the socks", s)
    # (Jump is pressed once she is in the air: pressed on the floor first, she would jump, and
    # could come down on the sun cover's top.)
    b.eval(f"window.__ship.spawnAt({{x: {x_of(238)}, y: {D11 - 110}, route: 'inside'}})")       # in the air over the Great Outdoors
    wait(0.15)
    b.key("space", True)
    wait(0.75)
    s = b.state()
    b.key("space", False)
    ok &= check(s["y"] == D11, "no glide without the parasol: she just falls", s)
    linen = b.eval("window.__ship.rooms.find(r => r.route === 'linen').door")
    b.teleport(linen, D9, "linen")
    b.hold(["down", "left"], 2.4)
    wait(0.6)
    ok &= check(route(b) == "linen" and not b.eval("window.__ship.crawling"), "no crawling into the shaft before the beat", route(b))
    # The stage's trap door is shut before the rehearsal's beat.
    trap = b.eval("window.__ship.world.data.trapdoor")
    b.teleport(trap["x"] - 30, trap["y"])
    b.eval("window.__ship.cats.forEach(c => { c.gone = true; })")      # (he would stop her on the way)
    b.hold("right", 0.5)
    wait(0.6)
    ok &= check(route(b) == "inside", "the trap door holds before the beat", route(b))
    # The elevators light only region 1's landings at the start.
    lit = b.eval("window.__ship.lifts.map(l => l.floors.filter(f => window.__ship.progress.regionOpen(f.region)).map(f => f.deck))")
    # (The atrium's two glass lifts start at deck 6 since 2026-12-11: none of their landings is lit yet.)
    ok &= check(sorted(map(sorted, lit)) == [[], [], [4, 5], [4, 5], [4, 5]], "the elevators light only decks 4-5 at the start, the two glass ones none", lit)
    return ok


def mover(mid):
    return f"window.__ship.world.movers.find(m => m.def && m.def.id === '{mid}')"


def wait_js(b, text, timeout=8):
    """Waits until an expression is true in the game."""
    end = now() + timeout
    while now() < end:
        if b.eval(text):
            return True
        wait(0.04)
    return False


def scared(b, word, within=3.0):
    """A fright with `word` in it comes within a while."""
    end = now() + within
    while now() < end:
        if b.state()["mode"] == "scripted" and word in alert(b):
            return True
        wait(0.04)
    return False


def restack(b, stk):
    """The towel stack stood up again by hand (once fallen it stays fallen, 2026-11-18)."""
    js(b, f"(t => {{ const sv = window.__ship.save; sv.broken = sv.broken.filter(i => i !== t.def.id); t.state = 'up';"
          f" t.pic.anims.stop(); t.stack.setVisible(true).setAngle(0); t.stool.setVisible(true); t.pic.setVisible(false); }})({stk})")


def scenario_region4__pillows(b):
    """Near-catch 4 in the linen room, as remade on the user's own structure (docs/near-catch-4-remake-log.md): a stack
    of pillows in the emptied cart, too tall to hop and no way past it; pushed, the cart bumps Bumbot's shelf and he is
    off; the cover falls as his paws reach it, before he is in; he goes in at the opening's height; the top pillows fly
    aft, the lower two ride the cart on and slide off; where they lie (clear of the door, low under the chute's hatch);
    the cover lower on the floor; the hint for crawling, once; the cart hers to stand on after; a load with the beat done."""
    S = "window.__ship"
    q = f"{S}.world.story.linen"
    cat = f"{S}.cats.find(c => c.flag === 'bb4')"
    lc = f"{S}.world.pushables.find(t => t.id === 'cart_linen')"
    sh = f"{S}.world.shaft"
    shown = lambda o: b.eval(f"{o}.visible && {o}.alpha > 0.5")
    b.open("?reset&play&at=linen")
    L = b.eval(f"{q}.L")
    floor, duct = b.eval(f"{q}.floor"), b.eval(f"{S}.world.data.duct")
    ok = check(b.eval(f"{lc}.items[0].frame.name") == "laundry-cart-empty", "the cart is the empty one", b.eval(f"{lc}.items[0].frame.name"))
    ok &= check(shown(f"{q}.ride") and b.eval(f"{q}.ride.frame.name") == 0 and b.eval(f"{q}.ride.x === {lc}.x"), "a stack of pillows in it")
    top = L["top"]
    ok &= check(top > 68 and L["ride"]["y"] + L["ride"]["cell"][1] > -32, "its top over her jump's height, its foot in the tub under the rim", (top, L["ride"]))
    ok &= check(b.eval(f"{lc}.zone.body.height") == 128, "the cart with it is a wall to the ceiling", b.eval(f"{lc}.zone.body.height"))
    ok &= check(not shown(f"{q}.near") and not shown(f"{q}.far") and b.eval(f"{sh}.cover.visible"), "no pillows on the floor yet; the cover on the mouth")
    # (We cannot jump past it, or on top of it: three jumps at it, her highest and her furthest forward.)
    cx = b.eval(f"{lc}.x")
    b.key("left", True)
    wait(0.4)
    high, fwd = floor, 1e9
    for _ in range(3):
        b.key("space", True)
        end = now() + 0.75
        while now() < end:
            wait(0.03)
            st = b.state()
            high, fwd = min(high, st["y"]), min(fwd, st["x"])
        b.key("space", False)
        wait(0.1)
    st = b.state()
    ok &= check(st["y"] == floor and fwd > cx + 20 and b.eval(f"{lc}.x") == cx, "jumping at it: neither onto it nor past it, and it does not move", (st, fwd, high))
    ok &= check(not b.eval(f"{cat}.gone"), "he sleeps on", b.eval(f"{cat}.sprite.anims.currentAnim.key"))
    # Pushed: the cart's front past his body's aft end, a bump, and he goes.
    b.tap("e")
    ok &= check(b.state()["mode"] == "push", "E at its end: she takes hold", b.state())
    aft = b.eval(f"{cat}.sprite.x - 32 + 49")
    ok &= check(wait_js(b, f"{cat}.gone", 6), "pushed up to his shelf: he is off")
    t0 = b.eval(f"{q}.T")
    front = b.eval(f"{lc}.x - 22.5")
    ok &= check(aft - 7 <= front <= aft - 5, "as the cart bumps his shelf: its front 6 px past his nose", front - aft)
    b.key("left", False)              # (she lets go as he goes: the push still goes on until the last pillows are off)
    seen = dict(cover=None, lip=None, inside=None, ride=[], flew=None, mode=set(), walled=None)
    end = now() + 3
    while now() < end and not (b.eval(f"!!{q}.over")):
        T = b.eval(f"{S}.time.now - {q}.T")
        v = b.eval(f"[{sh}.cover.visible, {cat}.sprite.x, {cat}.sprite.y, {cat}.sprite.anims.currentAnim.key, {q}.ride.visible && {q}.ride.alpha > 0, {q}.ride.x, {lc}.x, {q}.frame, {S}.mode, {lc}.zone.body.height, {cat}.away]")
        if not v[0] and seen["cover"] is None:
            seen["cover"] = (T, v[1], v[3])
        if v[3] == "bumbot-crawl" and seen["inside"] is None:
            seen["inside"] = (T, v[0], v[2])
        if v[4]:
            seen["ride"].append(abs(v[5] - v[6]))
        if v[7] >= 1 and seen["flew"] is None:
            seen["flew"] = T
        if T < 650:
            seen["mode"].add(v[8])
        if v[9] < 128 and seen["walled"] is None:
            seen["walled"] = (T, v[7])
        wait(1 / 60)
    ok &= check(seen["cover"] and seen["cover"][2] == "bumbot-leap" and seen["cover"][0] < 220 and seen["cover"][1] > duct["mouthX"] + 14,
                "the cover begins its fall while he is still in the air, as his paws reach it", seen["cover"])
    ok &= check(seen["inside"] and not seen["inside"][1] and seen["inside"][0] >= 300, "he goes into the mouth with its cover already off", seen["inside"])
    ok &= check(seen["inside"] and seen["inside"][2] == duct["upper"] - 5, "in at the opening's height, 5 px over the shaft's floor for her", (seen["inside"], duct["upper"]))
    ok &= check(seen["flew"] is not None and seen["flew"] < 120, "the top pillows are knocked off as he springs", seen["flew"])
    ok &= check(seen["ride"] and max(seen["ride"]) == 0, "the pillows still in the cart move with it exactly", max(seen["ride"] or [9]))
    ok &= check(seen["mode"] == {"push"}, "the push goes on by itself until the last pillows are off, her keys let go", seen["mode"])
    ok &= check(seen["walled"] and seen["walled"][1] >= L["release"], "the cart a wall until the last two leave it", seen["walled"])
    ok &= check("crawl" in save_list(b, "verbs") and "bb4" in flags(b), "he is gone: crawling is hers")
    ok &= check(alert(b) == "", "no words over her as he goes", alert(b))
    b.shot("region4-pillows")
    wait(0.6)
    at = b.eval(f"{lc}.x")
    wait(0.3)
    ok &= check(b.state()["mode"] == "push" and b.eval(f"{lc}.x") == at, "and the cart is hers again: it stands where the push ended, her hands on it", (b.state(), at))
    # Where they lie: two low behind where the cart stood, two at the aft rack; the door and the hatch's handle clear.
    box = lambda o: b.eval(f"(o => [o.x, o.y, o.x + o.width, o.y + o.height])({o})")
    near, far = box(f"{q}.near"), box(f"{q}.far")
    ok &= check(shown(f"{q}.near") and shown(f"{q}.far") and not shown(f"{q}.free") and not shown(f"{q}.ride"), "the four lie on the floor, the clip's own pictures put away")
    door = b.eval(f"{S}.rooms.find(r => r.route === 'linen').door")
    ok &= check(near[2] <= door - 21 and far[0] >= door + 16, "the room's door clear of them: its frame runs 21 px forward of its middle, 16 aft", (near, far, door))
    hatch = b.eval(f"{S}.world.data.linen.chuteX")
    ok &= check(near[0] < hatch < near[2] and floor - near[1] <= 18, "the two under the chute's hatch lie low: its handle, 19 px up, is over them", (near, floor - near[1]))
    ok &= check(far[2] <= b.eval(f"{S}.world.rooms.linen.def?.x1 ?? {far[2]}") and far[3] == floor and near[3] == floor, "on the floor, inside the room", (near, far))
    ok &= check(b.eval(f"{q}.near.depth < {lc}.items[0].depth && {q}.near.depth < {S}.player.depth"), "behind the cart and her")
    down = box(f"{sh}.down")
    ok &= check(wait_js(b, f"{sh}.down.visible && {sh}.down.alpha === 1", 2) and down[3] == floor + 4,
                "the cover flat on the floor, 4 px lower than the wall's foot", (down, floor))
    ok &= check(b.eval(f"{sh}.down.depth < {lc}.items[0].depth"), "and still behind the cart")
    # The mouth's near side has no hole for whoever is behind it to show through.
    holes = b.eval(f"""(t => {{ const im = t.getSourceImage(), c = document.createElement('canvas'); c.width = im.width; c.height = im.height;
        const g = c.getContext('2d'); g.drawImage(im, 0, 0); const d = g.getImageData(0, 0, im.width, im.height).data, a = (x, y) => d[(y * im.width + x) * 4 + 3];
        let n = 0; for (let y = 0; y < im.height; y++) for (let x = 0; x < 12; x++) {{ if (a(x, y)) continue;
            let l = 0, r = 0, u = 0, w = 0; for (let i = 0; i < x; i++) l |= a(i, y); for (let i = x + 1; i < 12; i++) r |= a(i, y);
            for (let j = 0; j < y; j++) u |= a(x, j); for (let j = y + 1; j < im.height; j++) w |= a(x, j); if (l && r && u && w) n++; }} return n; }})({S}.textures.get('shaft-mouth'))""")
    ok &= check(holes == 0, "the mouth's near side has no empty pixel inside its outline", holes)
    # The cart is hers again: pushed on to the mouth, and she can stand on it.
    b.key("left", True)
    ok &= check(wait_flag(b, "cart_linen", 8), "the cart, empty, pushed on to the shaft's mouth", flags(b))
    b.key("left", False)
    ok &= check(b.eval(f"{lc}.zone.body.height") == b.eval(f"{S}.world.data.linen.cartTop"), "it is its rim's height again", b.eval(f"{lc}.zone.body.height"))
    wait(0.3)
    b.hold(["left", "space"], 0.4)
    wait(0.5)
    st = b.state()
    ok &= check(st["y"] == duct["upper"], "she jumps onto it, level with the shaft's floor", st)
    # (The user, 2026-11-24: "The tooltip has to show (after the Bumbot's escape) only when we jump on top of the cart".)
    ok &= check(wait_js(b, f"({S}.world.hintLog || []).includes('↓ to crawl')", 2), "up on the cart: the hint how to crawl", hints_shown(b))
    b.shot("region4-pillows-on-cart")
    # Ten seconds standing there: nothing touches her; down and up again, the hint is not said twice.
    wait(10)
    ok &= check(b.state()["mode"] == "play" and alert(b) == "", "ten seconds on: still hers, the words gone", (b.state(), alert(b)))
    b.hold("right", 0.5)
    wait(0.4)
    ok &= check(b.state()["y"] == floor, "down off it", b.state())
    b.hold(["left", "space"], 0.4)
    wait(0.6)
    ok &= check(b.state()["y"] == duct["upper"] and hints_shown(b).count("↓ to crawl") == 1, "and up on it again: no hint a second time",
                (b.state(), hints_shown(b)))
    # A game loaded with the beat done: no stack, the pillows lying, the cover down, the cart its rim's height.
    b.open("?reset&play&at=linen&did=bb4")
    ok &= check(not shown(f"{q}.ride") and shown(f"{q}.near") and shown(f"{q}.far") and not shown(f"{q}.free"), "loaded after the beat: the pillows lie on the floor, none in the cart")
    ok &= check(b.eval(f"{lc}.zone.body.height") == b.eval(f"{S}.world.data.linen.cartTop") and b.eval(f"{sh}.down.visible && !{sh}.cover.visible"),
                "the cart its rim's height, the cover down")
    ok &= check(not b.eval(f"{cat}.sprite.visible"), "and no Bumbot on the shelf")
    ok &= check(alert(b) == "", "standing on the floor there: no hint", alert(b))
    near = box(f"{q}.near")
    ok &= check(b.eval(f"{lc}.x + 22.5") <= near[0] and b.eval(f"{lc}.zone.x === {lc}.x"), "the cart where the last pillows left it, forward of the two on the floor",
                (b.eval(f"{lc}.x"), near))
    b.shot("region4-pillows-after")
    return ok


STEWARD_CART = "window.__ship.world.pushables.find(t => t.id === 'cart_steward')"
STEWARD_ROUND = "window.__ship.world.story.round"


def through_the_family_fort(b):
    """Round the steward's trolley (deck 9, 2026-12-13): in at the family's door (175.6 m), on hands and knees through the children's
    fort, where crawling is learned, out at their other door (183.6 m). True if she is out in the corridor aft of him."""
    ad = room(b, "adjoin")
    b.teleport(ad["doors"][0]["outX"], D9)
    b.tap("e")
    wait(0.9)
    hold_until(b, "right", lambda s: s["x"] > ad["x0"] + 224, 4)
    wait(0.6)
    hold_until(b, ["down", "right"], lambda s: s["x"] > ad["x0"] + 330, 6)
    wait(0.3)
    hold_until(b, "right", lambda s: s["x"] > ad["doors"][1]["x"] - 6, 3)
    b.tap("e")
    wait(0.9)
    return route(b) == "inside" and abs(b.state()["x"] - exact_x(183.6)) < 12


def push_the_round(b):
    """Behind the steward's trolley: E, and forward, past his three doors, to his card. The doors served as it went, in order."""
    hold_until(b, "left", lambda s: s["x"] < js(b, f"{STEWARD_CART}.x") + 32, 3)
    wait(0.2)
    b.tap("e")
    wait(0.2)
    b.key("left", True)
    served, end = [], now() + 30
    while now() < end and "cart_free" not in flags(b):
        n = js(b, f"{STEWARD_ROUND}.served")
        if not served or served[-1] != n:
            served.append(n)
        wait(0.1)
    b.key("left", False)
    wait_js(b, "window.__ship.save.cards.includes('hk')", 6)
    wait_js(b, "window.__ship.mode === 'play'", 4)
    return served


def scenario_region4(b):
    """Region 4 (docs/build-plan.md, step 4): Housekeeping, deck 9's corridor: the steward's round and
    his card, the honeymooners' picture and the fourth book, the vacuum that darts out, the towel
    stack, the sprinkler, the balcony cabin and the glimpse from its balcony, the door that flies
    open, "Do Not Disturb", the family's cabins and the children's fort, near-catch 4 into the vent,
    the laundry cart under it, the duct with its grilles down into deck 8, the chute to the laundry."""
    enter_region4(b)
    ok = True
    W = "window.__ship.world"
    now = "window.__ship.time.now"
    tangerines = lambda: b.state()["tangerines"]
    # Up the red trunk: the crew door by it is her checkpoint here.
    b.teleport(trunk_x("magnums"), D9)
    b.hold("right", 0.7)
    ok &= check("cp_9_arrive" in save_list(b, "activated"), "the crew door by the trunk: a checkpoint as she arrives", save_list(b, "activated"))
    # The steward's round (2026-12-13, src/world/steward.js): his trolley heaped to the ceiling with pillows fills the corridor; the
    # door at 194 m aft of him is shut from the lobby, so that she cannot come up behind him that way.
    ok &= check(not use_door(b, 9, 194, 1), "the door aft of the steward is shut from the lobby")
    cart, rd = STEWARD_CART, STEWARD_ROUND
    cx = js(b, f"{cart}.x")
    ok &= check(abs(cx - exact_x(182)) < 2, "his trolley at 182 m", cx)
    b.teleport(exact_x(178), D9)
    wait(0.3)
    st = person(b, "npc_steward")
    ok &= check(st["on"] and -22 < st["x"] - (cx - 16) < 2 and js(b, f"{cart}.items[0].visible && {rd}.lots.every(i => i.visible && i.alpha === 1)"),
                "the steward at its handle, the three lots of pillows on it", st)
    b.hold("right", 2.0)
    ok &= check(b.state()["x"] < cx - 48, "he and it fill the corridor: she stops at his back", (b.state()["x"], cx))
    ok &= check(js(b, f"{W}.people.byId.npc_steward.bubbleItems[0].visible"), "his bubble shows a cart")
    b.shot("region4-steward")
    b.hold(["right", "space"], 0.7)
    ok &= check(b.state()["x"] < cx - 48, "and can't be hopped", b.state())
    b.eval("window.__ship.save.verbs.includes('dash') || window.__ship.save.verbs.push('dash'); window.__ship.save.tangerines += 1")
    b.key("right", True)
    b.tap("d")
    wait(1.0)
    b.key("right", False)
    ok &= check(b.state()["x"] < cx - 48 and js(b, f"{cart}.x") == cx and js(b, f"{rd}.served") == 0, "nor does her dash clear it", b.state())
    linen = b.eval("window.__ship.rooms.find(r => r.route === 'linen').door")
    b.teleport(linen, D9)
    b.tap("e")
    wait(0.2)
    ok &= check("Housekeeping" in alert(b) and route(b) == "inside", "the linen room wants the Housekeeping card", alert(b))
    wait(0.5)
    # Round him: the family's cabins, the children's fort, where she learns to crawl; its two tangerines.
    n = tangerines()
    ok &= check("crawl" not in save_list(b, "verbs"), "she cannot crawl yet", save_list(b, "verbs"))
    ok &= check(through_the_family_fort(b), "in at the family's door, through the fort, out at their other door", b.state())
    ok &= check("crawl" in save_list(b, "verbs") and hints_shown(b).count("↓ to crawl") == 1, "crawling learned at the fort, its hint there", hints_shown(b))
    ok &= check(tangerines() == n + 2, "two tangerines hidden in it", tangerines() - n)
    # Behind it: E, and forward. At each door it stops, two pillows go in, the rest come down; she stands 33 px from its middle throughout.
    hold_until(b, "left", lambda s: s["x"] < cx + 32, 3)
    wait(0.2)
    b.tap("e")
    b.key("left", True)
    wait(0.6)
    gap, steps = [], []
    for _ in range(4):
        gap.append(round(js(b, f"window.__ship.player.x - {cart}.x"), 2))
        steps.append(js(b, f"+{rd}.st.sprite.frame.name - {rd}.st.meta.anims.tugwalk[0]"))
        wait(1 / 11)
    ok &= check(all(g == 33 for g in gap), "she pushes it at her gap, 33 px from its middle", gap)
    ok &= check(all(0 <= q < 8 for q in steps) and all((p - q) % 8 in (0, 1, 2) for p, q in zip(steps, steps[1:])) and len(set(steps)) > 1,
                "he walks backwards: his steps run from the clip's end to its start", steps)
    for i in range(3):
        ok &= check(wait_js(b, f"{rd}.served === {i} && {rd}.T !== null && window.__ship.time.now - {rd}.T > 760", 9), f"door {i + 1}: it stops there", js(b, f"{cart}.x"))
        ok &= check(js(b, f"{cart}.x === {cart}.doors[{i}] + 20 && {rd}.leaf.visible && {rd}.leaf.x === {cart}.doors[{i}] && {rd}.arm.visible"),
                    "  the door a little open, the arm out to the pillows", js(b, f"[{cart}.x, {cart}.doors[{i}], {rd}.leaf.visible, {rd}.arm.visible]"))
        if i == 1:
            b.shot("region4-round")
        left = 2 - i
        ok &= check(wait_js(b, f"{rd}.lots.filter(l => l.alpha === 1).length === {left} && !{rd}.arm.visible", 3), f"  two pillows in, {left * 2} left on it",
                    js(b, f"{rd}.lots.map(l => l.alpha)"))
    ok &= check(wait_js(b, "window.__ship.save.flags.includes('cart_free')", 3), "after the third the trolley is empty", b.state())
    b.key("left", False)
    wait(0.6)
    b.shot("region4-thanks")
    ok &= check(wait_js(b, "window.__ship.save.cards.includes('hk')", 4),
                "he thanks her and tosses her the Housekeeping card, short", save_list(b, "cards"))
    wait_js(b, "window.__ship.mode === 'play'", 3)
    # (The user, 2026-12-13: an invisible wall where he had stood, until he was in at his door.)
    s = hold_until(b, "left", lambda s: s["x"] < exact_x(171), 3)
    ok &= check(s["x"] < exact_x(171) and "steward_gone" not in flags(b), "she goes on forward at once, past where he stood", s)
    # After him: he wheels it aft, in at the crew door, and is gone for good.
    ok &= check(wait_js(b, f"{rd}.st.sprite.visible && {rd}.img.x > {cart}.x + 20", 4), "he wheels the empty trolley off aft", js(b, f"{rd}.img.x"))
    for _ in range(200):
        if "steward_gone" in flags(b):
            break
        if b.state()["x"] < min(js(b, f"{rd}.img.x") - 60, exact_x(188.5)):
            b.hold("right", 0.2)
        else:
            wait(0.1)
    ok &= check("steward_gone" in flags(b) and not person(b, "npc_steward")["on"] and not js(b, f"{rd}.img.visible"), "in at the crew door, and gone", b.state())
    ok &= check(use_door(b, 9, 194, -1), "the door at 194 m opens from the corridor")
    # The honeymooners.
    b.teleport(exact_x(133.6), D9)
    wait(0.4)
    ok &= check(js(b, f"{W}.people.byId.npc_bride.bubbleItems[0].visible"), "the honeymooners hold out a camera")
    b.shot("region4-honeymooners")
    # (Made again 2026-12-13, src/world/honeymoon.js: she steps to her spot, takes their camera, takes the picture; the book
    # is hers, and she is free while they go in at their door.)
    b.tap("e")
    W4 = f"{W}.story.wed"
    ok &= check(wait_js(b, f"{W4}?.T > 2600", 8) and js(b, f"{W4}.herPic.visible") and not js(b, "window.__ship.player.visible")
                and not js(b, f"{W}.people.byId.npc_bride.sprite.visible"), "E: she takes their camera and raises it", b.state())
    b.shot("region4-photo")
    ok &= check(js(b, f"{W4}.x0 + 6") == js(b, "window.__ship.player.x"), "from her spot forward of them", b.state())
    ok &= check(wait_js(b, f"!!{W4}?.flash", 3), "its flash")
    ok &= check(wait_flag(b, "photo", 16), "the picture taken, their thanks", flags(b))
    ok &= check(js(b, "window.__ship.save.books['4']") == "held", "the fourth book is their thanks")
    ok &= check(wait_js(b, "window.__ship.mode === 'play'", 3) and js(b, "window.__ship.player.visible") and js(b, f"!!{W4}"),
                "she is free while they go in", b.state())
    ok &= check(wait_js(b, f"{W4}?.T > 12500 && {W4}.swing.visible", 8), "their door open, he carries her in")
    ok &= check(wait_js(b, f"!{W4}", 4), "and it shuts behind them")
    ok &= check(not person(b, "npc_bride")["on"] and not person(b, "npc_groom")["on"], "they have gone in")
    # The vacuum by the open cabin's door, forward of its frame (the user, 2026-12-13).
    vac = mover("haz_vacuum_9")
    vx = js(b, f"{vac}.def.x")
    # (In play she meets it walking aft from the trunk's door, its lamp hers: her one checkpoint, 2026-11-30.)
    b.eval("window.__ship.reachCheckpoint('cp_9_arrive')")
    b.teleport(vx - 160, D9)
    wait(0.3)
    ok &= check(js(b, f"{vac}.state") == "in" and js(b, f"{vac}.armed"), "the vacuum waits by the cabin's door")
    ok &= check(room(b, "cleanup")["doors"][0]["outX"] - vx == 31, "left of its frame", vx)
    b.key("right", True)
    hit = scared(b, "Weeeee", 2.5)
    b.key("right", False)
    b.shot("region4-vacuum")
    ok &= check(hit and js(b, "window.__ship.lastMishap?.id") == "5a" and not js(b, f"{vac}.sprite.visible"),
                "running at the doorway: it darts out at her, and she rides it off (5a)", (alert(b), js(b, "window.__ship.lastMishap?.id")))
    wait_js(b, "window.__ship.mode === 'play'", 8)
    ok &= check(abs(b.state()["x"] - x_of(118)) < 30 and js(b, f"{vac}.state === 'in' && {vac}.sprite.visible"),
                "and she is back at the trunk's own door (its lamp over it, plan-the-rest §7e), the vacuum in its doorway", b.state())
    # A jump as it rattles clears it.
    b.teleport(vx - 160, D9)
    wait_js(b, f"{vac}.state === 'in' && {vac}.armed", 6)
    b.key("right", True)
    wait_js(b, f"{vac}.state === 'wait'", 3)
    b.key("space", True)
    wait(0.75)
    b.key("space", False)
    b.key("right", False)
    wait(0.3)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["x"] > vx - 30, "a jump as it rattles clears it", s)
    stk = mover("haz_towels_9")
    sx = js(b, f"{stk}.def.x")
    # (Running on toward the towel stack after it, the stack falls in front of her: its own checks below.)
    # Back in, it does nothing while she stands at the door; the cabin being cleaned.
    wait(1.6)
    cl = room(b, "cleanup")
    b.teleport(cl["doors"][0]["outX"], D9)
    wait(0.5)
    ok &= check(b.state()["mode"] == "play", "back by the door it leaves her alone", b.state())
    b.tap("e")
    wait(0.9)
    # (Its stewardess works on deck 10 since 2026-11-20, in a doorway there since 2026-12-12 (10F); her clock, `bookmark`, on the chest left of the door, 2026-12-13.)
    ok &= check(route(b) == "cleanup" and js(b, f"{W}.things.some(t => t.id === 'keep_bookmark' && t.route === 'cleanup')"),
                "the cabin being cleaned: her clock on the chest of drawers", route(b))
    b.shot("region4-cleanup")
    b.teleport(cl["doors"][0]["x"], D9, "cleanup")
    b.tap("e")
    wait(0.9)
    # The towel stack: coming at it, it wobbles and falls the way she goes, onto her as she passes
    # it; stopped short as it wobbles, it falls in front of her and she walks on over the heap.
    # (The vacuum is kept in its doorway for this: beside the stack she is within its reach.)
    wait_js(b, f"{vac}.state === 'in'", 6)
    js(b, f"{vac}.update = () => {{}}")
    # (And the room-service round held where it is, row 51 since 2026-12-11: the stack is set up again from 127 m, inside
    # its stretch.)
    js(b, f"{mover('haz_breakfast_9')}.update = () => {{}}")
    b.teleport(sx - 700, D9)
    restack(b, stk)
    b.teleport(sx - 160, D9)
    wait(0.3)
    b.key("right", True)
    hit = scared(b, "Mmmph", 2.5)
    b.key("right", False)
    b.shot("region4-buried")
    ok &= check(hit, "running past the towel stack: it falls on her, buried", alert(b))
    wait_js(b, "window.__ship.mode === 'play'", 8)
    # (Back at her checkpoint it stands again: a respawn puts it back, not saved; the user, 2026-12-06, "19. Respawn".)
    b.teleport(sx - 700, D9)
    wait(0.6)
    ok &= check(js(b, f"{stk}.state") == "up" and js(b, f"{stk}.stack.visible") and "haz_towels_9" not in save_list(b, "broken"),
                "after her respawn it stands again on its stool (not kept in the save)", js(b, f"{stk}.state"))
    # (Stood up again by hand for the other way past it.)
    restack(b, stk)
    b.teleport(sx - 160, D9)
    wait(0.3)
    b.key("right", True)
    wobbled = wait_js(b, f"{stk}.state === 'wobble'", 3)
    b.key("right", False)
    fell = wait_js(b, f"{stk}.state === 'down'", 3)
    ok &= check(wobbled and fell and b.state()["mode"] == "play", "stopped as it wobbles, it falls in front of her", b.state())
    b.hold("right", 1.2)
    ok &= check(b.state()["mode"] == "play" and b.state()["x"] > sx + 40, "and she walks on over the heap", b.state())
    # The sprinkler: its drip is the tell; under it while it rains she is drenched.
    spr = mover("haz_sprinkler_9")
    px = js(b, f"{spr}.def.x")
    wait_js(b, f"{spr}.phase({now}) === 'on'", 6)
    wait_js(b, f"{spr}.phase({now}) === 'off'", 6)
    b.teleport(px - 80, D9)
    b.hold("right", 1.15)
    ok &= check(b.state()["mode"] == "play" and b.state()["x"] > px + 48, "between its showers she runs under the sprinkler", b.state())
    wait_js(b, f"{spr}.phase({now}) === 'tell'", 6)
    b.teleport(px, D9)
    hit = scared(b, "Brrr", 2.5)
    b.shot("region4-drenched")
    ok &= check(hit, "under it when it rains: drenched", alert(b))
    wait(2.8)
    # The balcony cabin: the green card's door, a checkpoint, the basket, the balcony and who is up there.
    bc = room(b, "balcabin9")
    n = tangerines()
    b.teleport(bc["doors"][0]["outX"], D9)
    wait(0.2)
    b.tap("e")
    wait(0.9)
    ok &= check(route(b) == "balcabin9", "the balcony cabin opens with the card", route(b))
    ok &= check(not b.eval("window.__ship.checkpoints.some(c => c.id === 'cp_balcabin')"), "(its corridor side has no checkpoint since plan-the-rest §7e: only its balcony's)")
    b.teleport(bc["x0"] + 150, D9, "balcabin9")
    wait(0.4)
    b.shot("region4-balcabin")
    b.hold("space", 0.3)
    wait(0.6)
    ok &= check(tangerines() == n + 1, "a tangerine in its fruit basket", tangerines())
    b.teleport(bc["doors"][1]["x"], D9, "balcabin9")
    b.tap("e")
    wait(1.5)
    b.shot("region4-balcony")
    ok &= check(route(b) == "promenade" and "glimpse_balcony" in flags(b), "out on its balcony: Bumbot on the rail a deck up", (route(b), flags(b)))
    b.tap("e")
    wait(1.0)
    ok &= check(route(b) == "balcabin9", "and back in", route(b))
    b.teleport(bc["doors"][0]["x"], D9, "balcabin9")
    b.tap("e")
    wait(0.9)
    # The door that flies open (2026-11-18): coming at it from aft, past its hinge, it bursts open and
    # slams her flat on the wall (13a, its own clip); from forward it never hits her.
    sw = mover("haz_swing_9")
    wx = js(b, f"{sw}.def.x")
    # (From aft she has come past the crew door at 190 m, its lamp hers: her one checkpoint, 2026-11-30.)
    b.eval("window.__ship.reachCheckpoint('cp_9_mid')")
    b.teleport(wx + 200, D9)
    wait(0.2)
    b.key("left", True)
    hit = scared(b, "Ouch", 3.0)
    b.key("left", False)
    b.shot("region4-bonked")
    ok &= check(hit and js(b, f"{sw}.state") == "squash", "coming at the door that flies open from aft: slammed flat on the wall", (alert(b), js(b, f"{sw}.state")))
    ok &= check(person(b, "haz_swing_9_who")["on"], "the kid with the water pistol looks out")
    wait_js(b, "window.__ship.mode === 'play'", 8)
    wait(0.6)
    mid = js(b, "window.__ship.checkpoints.find(c => c.id === 'cp_9_mid').x")
    ok &= check(abs(b.state()["x"] - mid) < 30, "back at the corridor's aft crew door (the balcony cabin's corridor side is no checkpoint since plan-the-rest §7e)", b.state())
    wait_js(b, f"{sw}.state === 'shut' && {sw}.armed", 6)
    b.teleport(wx + 200, D9)
    b.key("left", True)
    wait_js(b, f"{sw}.state === 'wait'", 3)
    b.key("left", False)
    ok &= check(wait_js(b, f"{sw}.state === 'burst'", 3), "stopping short of it, it bursts open by itself")
    wait(0.3)
    b.hold("left", 1.6)
    ok &= check(b.state()["mode"] == "play" and b.state()["x"] < wx - 40, "then on past it, untouched", b.state())
    b.teleport(wx - 200, D9)
    wait(1.5)
    wait_js(b, f"{sw}.state === 'shut' && {sw}.armed", 6)
    b.hold("right", 2.4)
    ok &= check(b.state()["mode"] == "play" and b.state()["x"] > wx + 40, "from forward: past it, never hit", b.state())
    # "Do Not Disturb".
    dx = js(b, f"{mover('haz_dnd_9')}.def.x")
    b.teleport(dx - 8, D9)
    wait(0.3)
    ok &= check(b.state()["mode"] == "play", "the Do Not Disturb door: left alone, nothing")
    b.tap("e")
    wait(0.35)
    b.shot("region4-startled")
    ok &= check(b.state()["mode"] == "scripted" and "sorry" in alert(b), "E at it: startled", alert(b))
    # (23, 2026-11-19: her hands over her eyes, then off on tiptoe forward, away from the door, to the swinging door
    # there, and her checkpoint.)
    tip = "window.__ship.worldLayer.list.find(o => o.anims?.currentAnim?.key === 'gags-dnd-tiptoe')"
    ok &= check(wait_js(b, f"!!{tip}", 2), "she covers her eyes, then tiptoes off")
    x0 = js(b, f"{tip}.x")
    wait(0.5)
    ok &= check(js(b, f"{tip}?.x ?? 0") < x0 - 35 and js(b, f"{tip}.flipX"), "away from the door, at her quick tiptoe", (x0, js(b, f"{tip}?.x")))
    ok &= check(wait_js(b, "window.__ship.mode === 'play'", 8), "and back at her checkpoint", b.state())
    # The standing cart and its tangerine; the one on the little table.
    # (Until she is over it, not for a time: the cart's top is 21 px wide, and 0.4 s carried her a
    # hair past it whenever the machine was quick.)
    b.teleport(exact_x(169.6) - 44, D9)
    hold_until(b, ["right", "space"], lambda s: s["x"] >= exact_x(169.6) - 6, 2)
    wait(0.5)
    b.hold("left", 0.08)
    wait(0.2)
    ok &= check("tan_9_cart" in save_list(b, "collected") and b.state()["mode"] == "play", "onto the standing cart for its tangerine", b.state())
    b.teleport(exact_x(185.6) - 30, D9)
    b.hold("right", 0.4)
    ok &= check("tan_9_luggage" in save_list(b, "collected"), "and the one on the little table past the family's far door", save_list(b, "collected"))
    b.teleport(exact_x(191.0), D9)
    b.hold("right", 0.5)
    ok &= check("cp_9_mid" in save_list(b, "activated"), "the crew door before the aft lobby: a checkpoint")
    # The linen room: near-catch 4, into the vent.
    b.teleport(linen, D9)
    b.tap("e")
    wait(0.9)
    ok &= check(route(b) == "linen", "with the card, into the linen room", route(b))
    b.shot("region4-linen")
    lc = f"{W}.pushables.find(t => t.id === 'cart_linen')"
    # (The laundry cart is in her way, solid, hers to push from the start; Bumbot asleep on the bottle shelf is off into
    # the shaft, knocking the cover off its mouth, as the cart all but touches him: the user, 2026-11-23. The room is
    # mirrored since that day: its door aft, the cart pushed forward, the mouth on its forward wall.)
    duct = js(b, f"{W}.data.duct")
    ok &= check(js(b, f"{W}.data.linen.chuteX") == js(b, f"{W}.data.linen.laundryCartX"),
                "the chute's hatch stands straight over the laundry's cart on deck 4", js(b, f"{W}.data.linen"))
    b.hold("left", 0.9)
    ok &= check(b.state()["x"] > js(b, f"{lc}.x"), "the laundry cart stops her", b.state())
    b.tap("e")
    ok &= check(b.state()["mode"] == "push", "E by the cart's end: she takes hold", b.state())
    ok &= check(js(b, f"{W}.things.find(t => t.id === 'vent_cover').items[0].visible"), "the cover on the shaft's mouth")
    b.key("left", True)
    ok &= check(wait_flag(b, "bb4", 12), "the cart all but touching him: near-catch 4, Bumbot leaps into the shaft's mouth", flags(b))
    wait(0.5)
    ok &= check(js(b, f"{W}.things.find(t => t.id === 'vent_cover_down').items[0].visible")
                and not js(b, f"{W}.things.find(t => t.id === 'vent_cover').items[0].visible"), "its cover knocked off, flat on the floor in front of the mouth")
    ok &= check("crawl" in save_list(b, "verbs"), "crawling is learned")
    b.shot("region4-vent")
    # The cart on to the mouth, onto its rim, down on hands and knees, and in: no cut, the room still in view.
    ok &= check(wait_flag(b, "cart_linen", 8), "pushed to the shaft's mouth", flags(b))
    b.key("left", False)
    ok &= check(js(b, f"{lc}.x - {lc}.width / 2 - 2") <= duct["mouthX"] + 1, "its end against the mouth's", js(b, f"{lc}.x"))
    wait(0.3)
    b.shot("region4-cart")
    b.hold(["left", "space"], 0.4)
    wait(0.5)
    s = b.state()
    ok &= check(s["y"] == D9 - js(b, f"{W}.data.linen.cartTop") == duct["upper"], "she jumps up onto its rim, level with the shaft's floor", s)
    b.shot("region4-on-cart")
    # (Standing, the mouth's end is a wall: she does not run off the cart's end into the gap under it.)
    b.hold("left", 0.8)
    s = b.state()
    ok &= check(route(b) == "linen" and s["y"] == duct["upper"] and s["x"] >= duct["mouthX"] + 6,
                "running forward on the cart, standing: the mouth stops her, still on the rim", s)
    b.key("down", True)
    wait(0.25)
    ok &= check(js(b, f"window.__ship.crawling && {W}.shaft.mouth.depth > window.__ship.player.depth && {W}.shaft.mouth.alpha === 1"),
                "on hands and knees at the mouth: its near side is drawn over her")
    b.shot("region4-at-mouth")
    b.key("down", False)
    ok &= check(into_the_shaft(b, jump=False), "down on hands and knees on it and forward: into the shaft", route(b))
    ok &= check(js(b, "window.__ship.player.flipX") and js(b, "!window.__ship.cameras.main.fadeEffect.isRunning"),
                "facing forward as she went in, and no fade")
    ok &= check(js(b, "window.__ship.rooms.find(r => r.route === 'linen').room.visible"), "the linen room still in view behind her")
    b.shot("region4-mouth")
    # The slope behind the wall: her slide, to her hands and knees at its foot, in the slab between the decks.
    b.key("left", True)
    ok &= check(wait_js(b, f"window.__ship.mode === 'scripted' && {W}.shaft.slide.visible", 3), "over the slope's lip: her slide", b.state())
    b.shot("region4-slide")
    ok &= check(wait_js(b, "window.__ship.mode === 'play'", 3) and b.state()["y"] == duct["lower"] and b.state()["x"] < duct["slopeFoot"],
                "down it, on her hands and knees at its foot", b.state())
    b.key("left", False)
    ok &= check(js(b, "window.__ship.player.visible && window.__ship.player.anims.currentAnim.key") == "her-crawl", "crawling has its own clip")
    ok &= check(js(b, "window.__ship.shellAlpha[8]") == 0 and js(b, "window.__ship.viewDeck") == 9, "deck 8 open under the shaft")
    wait(0.4)
    b.shot("region4-duct")
    # The grilles: each over what is really below it; a tangerine on the way.
    n = tangerines()
    lit = lambda what: js(b, f"{W}.cones.find(c => c.what === '{what}').lit")
    ok &= check(lit("party") == 0 and lit("atrium") == 0, "no grille open but the one she is over: the rest are lit slats in the floor", (lit("atrium"), lit("party")))
    xs = [duct["exitX"]] + sorted(g["x"] for g in duct["grilles"])
    ok &= check(min(b_ - a_ for a_, b_ in zip(xs, xs[1:])) >= 180, "the grilles one to a place, well apart", xs)
    for what, below in (("hall", "the midship lift hall"), ("atrium", "the atrium"), ("party", "the party's door")):
        g = next(g for g in duct["grilles"] if g["what"] == what)
        for _ in range(3):              # (a gust may take her off it)
            shaft_crawl(b, lambda q: q["x"] < g["x"] + 4)
            wait(0.6)
            if lit(what) > 0.9:
                break
        ok &= check(lit(what) > 0.9, f"over the grille at {round((g['x'] - 480) / 48)} m: {below} shows", lit(what))
        b.shot(f"region4-over-{what}")
    ok &= check(tangerines() == n + 1, "a tangerine lost in the shaft", tangerines())
    party = js(b, f"{W}.things.find(t => t.id === 'amb_party').x")
    ok &= check(abs(next(g["x"] for g in duct["grilles"] if g["what"] == "party") - party) < 60, "that grille is over the door with the balloons", party)
    # The last grille gives way under her: she drops out where the shaft ends, no cut.
    s = through_the_shaft(b)
    ok &= check(route(b) == "inside" and s["y"] == D8 and abs(s["x"] - duct["exitX"]) < 40 and 5 in save_list(b, "regions"),
                "the last grille gives way: she drops into deck 8 forward where the shaft ends: region 5", s)
    wait(0.6)
    ok &= check("duct" in flags(b) and js(b, f"(t => t.items[0].visible && t.items[0].alpha === 1)({W}.things.find(t => t.id === 'shaft_exit_hang'))"),
                "the grille hanging open after her, by its right edge")
    ok &= check(js(b, f"{W}.ductEyes === undefined"), "nothing of Bumbot in the shaft: he is long gone")
    b.shot("region4-dropped")
    # The chute.
    b.teleport(js(b, f"{W}.data.linen.chuteX"), D9, "linen")
    wait(0.4)
    chimes = b.eval("window.__sfx.counts.secret || 0")
    ok &= check("sec_chute" not in save_list(b, "seen"), "the chute not yet found", save_list(b, "seen"))
    b.tap("e")
    ok &= check(wait_js(b, "window.__ship.route === 'chute'", 4), "E at the chute's hatch: she goes in, and the view drops down the hull")
    b.shot("region4-chute")
    ok &= check(wait_js(b, "window.__ship.route === 'laundry'", 4), "the laundry fades in round the outlet")
    ok &= check(wait_flag(b, "chute", 8) and route(b) == "laundry", "out of it into the cart of towels and out over its side: on deck 4", route(b))
    ok &= check(js(b, f"!!{W}.story.hat"), "a towel on her head")
    ok &= check("sec_chute" in save_list(b, "seen") and b.eval("window.__sfx.counts.secret || 0") == chimes + 1,
                "the chute is a secret: the chime as she pops up in the towels, recorded",
                (save_list(b, "seen"), b.eval("window.__sfx.counts.secret || 0") - chimes))
    wait(0.5)
    ok &= check(js(b, f"!!{W}.story.hat"), "and it stays there while she stands")
    ok &= check(person(b, "riv_laundry")["on"], "the security officer in a towel, his uniform in the wash")
    b.shot("region4-laundry")
    ok &= check(js(b, "window.__ship.viewOverride") is None, "the view no longer held on deck 4 once she is out (the corridor's decks dimmed)")
    ok &= check(js(b, "(() => { const s = window.__ship, d = s.rooms.find(r => r.route === 'laundry').dim; return d.depth > s.DEPTH.player; })()"),
                "the room's dim over the balconies' railings round it, as over all she is under")
    b.hold("left", 0.2)
    ok &= check(not js(b, f"!!{W}.story.hat"), "the towel slides off her head the moment she moves")
    ok &= check(js(b, f"!!{W}.story.towelDown"), "and lies on the laundry's floor")
    door = js(b, f"{W}.rooms.laundry.door")
    b.teleport(door, D4, "laundry")
    wait(0.2)
    b.tap("e")
    ok &= check(wait_js(b, "window.__ship.route === 'inside'", 2) and not js(b, f"!!{W}.story.towelDown"),
                "out in the corridor at once: the towel on the laundry's floor is not there", route(b))
    ok &= check(wait_js(b, "window.__ship.deckDim.shown > 0.9", 2), "the decks round the corridor dimmed", js(b, "window.__ship.deckDim.shown"))
    return ok


def enter_region5(b):
    """A save at region 5's door: regions 1-4 done (three cards, the crawl), she has just dropped
    out of the duct's far grille into deck 8's forward corridor."""
    b.open("?reset&play")
    b.eval("(P => { ['bb1', 'lunch', 'bb_lift', 'bb2', 'riv_prom', 'glimpse1', 'bb3', 'pills', 'cart_free', 'steward',"
           " 'photo', 'bb4', 'cart_linen', 'duct'].forEach(f => P.setFlag(f));"
           " ['deck', 'ent', 'hk'].forEach(c => P.open('cards', c)); [2, 3, 4, 5].forEach(r => P.open('regions', r)); })(window.__ship.progress)")
    b.eval("window.__ship.cats.filter(c => ['bb1', 'bb2', 'bb3', 'bb4'].includes(c.flag)).forEach(c => { c.gone = true; c.away = true; c.sprite.setVisible(false); })")
    b.eval("window.__ship.world.refresh()")
    wait(0.2)


def enter_region6(b):
    """A save at region 6's door: regions 1-5 done, she has come up the forward stairs to deck 11."""
    enter_region5(b)
    # (She has the winter swimmers' badge by now: deck 11's first pool is on her way, the user, 2026-12-03.)
    b.eval("(P => { P.open('regions', 6); if (!P.save.flags.includes('morsow')) P.save.flags.push('morsow'); })(window.__ship.progress)")
    b.eval("window.__ship.world.refresh(); window.__ship.lockedUntil = 0; window.__ship.alert.setVisible(false)")
    b.teleport(exact_x(79.5), D11)
    wait(0.3)


def enter_region7(b):
    """A save at region 7's door: region 6 done (the socks, the pool drained, the kid fed, the table
    with her husband), she stands on the balcony of deck 9's balcony cabin."""
    enter_region6(b)
    b.eval("(P => { P.learn('socks'); ['bb5', 'kid_fed', 'refilled', 'table', 'glimpse_balcony'].forEach(f => P.setFlag(f)); })(window.__ship.progress)")
    b.eval("window.__ship.cats.filter(c => c.flag === 'bb5').forEach(c => { c.gone = true; c.away = true; c.sprite.setVisible(false); })")
    wait(0.3)
    b.eval("window.__ship.world.refresh(); window.__ship.lockedUntil = 0; window.__ship.alert.setVisible(false)")
    bc = room(b, "balcabin9")
    b.teleport(bc["doors"][1]["outX"], D9, "promenade")
    wait(0.4)
    b.eval("window.__ship.lockedUntil = 0; window.__ship.alert.setVisible(false)")


def enter_region8(b):
    """A save at region 8's door: region 7 done (the guest let in, the hallways open), she has climbed
    the sun cover onto deck 12's aft terrace."""
    enter_region7(b)
    b.eval("(P => { ['guest', 'riv_walkway'].forEach(f => P.setFlag(f)); P.open('regions', 7); P.open('regions', 8); })(window.__ship.progress)")
    wait(1.2)
    b.eval("window.__ship.world.refresh(); window.__ship.lockedUntil = 0; window.__ship.alert.setVisible(false)")
    b.teleport(exact_x(216.6), floor_y(12))
    wait(0.4)
    b.eval("window.__ship.lockedUntil = 0; window.__ship.alert.setVisible(false)")


def scenario_region4__service(b):
    """Deck 9's room-service round (part 11, §7f row 51, the user, 2026-12-11: deck 5's stewardess and trolley placed again,
    her doors 123.6 and 127.6 m): a tray taken in at a door and on to the other; walked into, a fright, and back at the
    trunk's lamp she arrives by; in her dash she is through the stewardess and the trolley."""
    S = "window.__ship"
    B = f"{S}.world.movers.find(m => m.def?.id === 'haz_breakfast_9')"
    D9 = floor_y(9)
    b.open("?reset&play&at=service9")
    wait(0.6)
    # (In play she passes the trunk's lamp as she arrives, 118 m.)
    b.eval(f"{S}.reachCheckpoint('cp_9_arrive')")
    doors = b.eval(f"{B}.doors().map(x => Math.round((x - {exact_x(0)}) / 4.8) / 10)")
    ok = check(doors == [123.6, 127.6], "deck 9's round: her two doors", doors)
    b.wait_for(f"{B}.state === 'serving'", timeout=30)
    served = b.eval(f"{B}.i")
    b.wait_for(f"{B}.state === 'push' && {B}.i !== {served}", timeout=30)
    ok &= check(True, "a tray taken in at a door, the trolley wheeled on to the other")
    # Walked into from forward, the round held: a fright, and back by the trunk.
    b.eval(f"{B}.until = {S}.time.now + 60000")
    b.teleport(b.eval(f"Math.min({B}.x, {B}.cartX)") - 60, D9)
    wait(0.3)
    s = hold_until(b, "right", lambda st: st["mode"] != "play", timeout=3)
    ok &= check(s["mode"] == "scripted" and b.eval(f"{S}.lastMishap?.id") in ("10a", "10b", "10c", "10d", "10e", "10f"),
                "walked into: a fright", (s["mode"], b.eval(f"{S}.lastMishap?.id")))
    b.wait_for(f"{S}.mode === 'play'", timeout=10)
    wait(2.5)
    m = her(b)["m"]
    ok &= check(117 <= m <= 120, "back at the trunk's lamp, 118 m", m)
    b.eval(f"{B}.until = 0")
    # Her dash: through her and her trolley, whatever the round is doing.
    b.eval(f"{S}.save.verbs.push('dash')")
    for k in range(3):
        b.eval(f"{S}.save.tangerines = 5; {S}.lastMishap = null")
        b.teleport(exact_x(119.5), D9)
        wait(0.4 + 1.1 * k)
        b.key("right", True)
        dashed, end = False, now() + 6
        while now() < end:
            wait(1 / 30)
            s = her(b)
            if not dashed and 0 < b.eval(f"Math.min({B}.x, {B}.cartX)") - s["x"] < 70:
                b.tap("d")
                dashed = True
            if s["hit"] or s["m"] > 130:
                break
        b.key("right", False)
        ok &= check(dashed and not s["hit"] and s["m"] > 130, f"her dash through the round ({b.eval(f'{B}.state')})",
                    (dashed, s["hit"], s["m"]))
        b.wait_for(f"{S}.mode === 'play'", timeout=10)
    return ok


def scenario_region4__capekid(b):
    """Deck 9 aft's kid in a towel cape (part 11, §7f row 63, the user, 2026-12-11): on patrol between the doors at 235.6 and
    239.6 m, his ear to each with his back to us (out of her way); walking, run into he only holds her (no fright), and a hop
    clears him; her dash: through him, and he spins into his hero pose; a tangerine he eats; with the pillows he turns to his
    door and she goes by."""
    S = "window.__ship"
    W = f"{S}.world"
    K = f"{W}.movers.find(m => m.def?.id === 'haz_capekid_9')"
    D9 = floor_y(9)
    st = lambda: b.eval(f"{K}.state()")
    m_of = lambda x: round((x - exact_x(0)) / 48, 2)
    b.open("?reset&play&at=capekid9")
    wait(0.6)
    b.eval(f"{S}.reachCheckpoint('cp_9_arrive')")
    # His patrol: his ear to each door, out of her way there.
    at = []
    for _ in range(2):
        b.wait_for(f"{K}.state().listening", timeout=30)
        k = st()
        at.append((m_of(k["x"]), k["blocking"]))
        b.wait_for(f"!{K}.state().listening", timeout=10)
    ok = check(sorted(a for a, _ in at) == [235.6, 239.6] and not any(bl for _, bl in at),
               "on patrol: his ear to each of his two doors, out of her way there", at)
    # Walked into, as he walks: held at his side, no fright.
    b.wait_for(f"!{K}.state().listening && {K}.state().blocking", timeout=10)
    k = st()
    b.teleport(k["x"] - k["dir"] * 60, D9)
    wait(0.2)
    b.eval(f"{S}.lastMishap = null")
    key = "right" if k["dir"] > 0 else "left"
    b.key(key, True)
    held, end = 0, now() + 1.6
    while now() < end:
        wait(1 / 30)
        k = st()
        if k["blocking"] and abs(her(b)["x"] - k["x"]) < 20:
            held += 1
    b.key(key, False)
    s = her(b)
    ok &= check(held > 5 and s["mode"] == "play" and not b.eval(f"{S}.lastMishap"), "run into as he walks: he only holds her",
                (held, s["mode"], b.eval(f"{S}.lastMishap?.id")))
    # A hop over him.
    b.wait_for(f"!{K}.state().listening && {K}.state().blocking", timeout=10)
    b.eval(f"{K}.people[0].waitUntil = {S}.time.now + 60000")
    x = st()["x"]
    b.teleport(x - 75, D9)
    wait(0.3)
    b.key("right", True)
    hold_until(b, "right", lambda q: q["x"] > x - 50, timeout=2)
    b.key("right", True)
    b.key("space", True)
    wait(0.3)
    b.key("space", False)
    wait(0.9)
    b.key("right", False)
    s = her(b)
    ok &= check(s["x"] > x + 10 and s["mode"] == "play" and not b.eval(f"{S}.lastMishap"), "a hop clears him", (s["x"] - x, s["mode"]))
    b.eval(f"{K}.people[0].waitUntil = 0")
    # Her dash: through him; he spins and lands in his hero pose.
    b.eval(f"{S}.save.verbs.push('dash'); {S}.save.tangerines = 5; {S}.lastMishap = null")
    b.wait_for(f"!{K}.state().listening && {K}.state().blocking", timeout=10)
    x = st()["x"]
    b.teleport(x - 110, D9)
    wait(0.3)
    b.key("right", True)
    spun, end = False, now() + 3
    tapped = False
    while now() < end:
        wait(1 / 30)
        s = her(b)
        if not tapped and st()["x"] - s["x"] < 70:
            b.tap("d")
            tapped = True
        spun = spun or st()["spinning"]
        if s["x"] > st()["x"] + 30:
            break
    b.key("right", False)
    s = her(b)
    ok &= check(tapped and spun and s["x"] > st()["x"] and not b.eval(f"{S}.lastMishap"), "her dash: through him, and he spins",
                (tapped, spun, s["x"] - st()["x"]))
    b.wait_for(f"!{K}.state().spinning", timeout=4)
    ok &= check(True, "his hero pose held, then on with his patrol")
    # A tangerine: he eats it.
    b.wait_for(f"!{K}.state().listening && {K}.state().blocking", timeout=10)
    b.eval(f"{K}.people[0].waitUntil = {S}.time.now + 60000")
    x = st()["x"]
    b.teleport(x - 45, D9)
    wait(0.4)
    b.eval(f"{S}.save.tangerines = 3; {S}.player.setFlipX(false)")
    b.tap("f")
    ok &= check(wait_js(b, f"{K}.state().eating", 5), "a tangerine thrown to him: he eats it", st())
    b.wait_for(f"!{K}.state().eating", timeout=10)
    b.eval(f"{K}.people[0].waitUntil = 0")
    # The pillows: he turns to his door and she goes by.
    src = f"{W}.things.find(t => t.id === 'src_pillows')"
    b.teleport(b.eval(f"{src}.x") - 14, D9)
    wait(0.3)
    b.tap("e")
    wait(0.4)
    ok &= check(b.eval(f"{W}.carry?.kind") == "pillows", "the pillows in her hands")
    b.wait_for(f"!{K}.state().listening && {K}.state().blocking", timeout=15)
    b.eval(f"{K}.people[0].waitUntil = {S}.time.now + 60000")
    x = st()["x"]
    b.teleport(x - 70, D9)
    wait(0.3)
    b.key("right", True)
    aside, end = False, now() + 3
    while now() < end:
        wait(1 / 30)
        aside = aside or st()["aside"]
        if her(b)["x"] > x + 30:
            break
    b.key("right", False)
    s = her(b)
    ok &= check(aside and s["x"] > x + 20 and b.eval(f"{W}.carry?.kind") == "pillows", "the pillows: he turns to his door, she goes by",
                (aside, s["x"] - x, b.eval(f"{W}.carry?.kind")))
    b.eval(f"{K}.people[0].waitUntil = 0")
    return ok



def scenario_region4__scooter(b):
    """Deck 9's holiday granny on her scooter in the atrium's gallery (part 11, §7f row 73, the user, 2026-12-12): to and fro
    over 83 to 89.5 m, flipped round at each end (no turning clip); run into, she bounces her (10f); a hop clears her; her
    dash: through her, and she brakes (her `brake` clip played); a tangerine she eats on her scooter."""
    S = "window.__ship"
    W = f"{S}.world"
    K = f"{W}.movers.find(m => m.def?.id === 'haz_scooter_9')"
    D9 = floor_y(9)
    st = lambda: b.eval(f"{K}.state()")
    b.open("?reset&play&at=scooter9")
    wait(0.6)
    b.eval(f"{S}.reachCheckpoint('cp_9_arrive')")
    ok = check(js(b, f"(q => !!q && q.def.x0 === {round(exact_x(83.0))} && q.def.x1 === {round(exact_x(89.5))})({K})"),
               "her line over 83 to 89.5 m", js(b, f"(q => q && [q.def.x0, q.def.x1])({K})"))
    # Her lap: both ends reached, facing back the moment she turns, no clip between.
    b.teleport(round(exact_x(80.0)), D9)
    xs, dirs, end = [], set(), now() + 30
    while now() < end and not (min(xs or [1e9]) <= exact_x(83.0) + 1 and max(xs or [0]) >= exact_x(89.5) - 1 and len(dirs) == 2):
        wait(0.1)
        k = st()
        xs.append(k["x"]); dirs.add(k["dir"])
    ok &= check(min(xs) <= exact_x(83.0) + 1 and max(xs) >= exact_x(89.5) - 1 and len(dirs) == 2,
                "her lap: 83 to 89.5 m, both ways", (round((min(xs) - exact_x(0)) / 48, 2), round((max(xs) - exact_x(0)) / 48, 2), dirs))
    # Run into: she bounces her (10f).
    b.eval(f"(q => {{ q.people[0].x = {round(exact_x(87.0))}; q.dir = -1; q.waitUntil = {S}.time.now + 60000; }})({K})")
    wait(0.2)
    x = st()["x"]
    b.teleport(x - 90, D9)
    wait(0.4)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
    b.key("right", True)
    hit, end = None, now() + 3
    while now() < end and not hit:
        wait(1 / 30)
        hit = js(b, f"{S}.lastMishap?.id ?? null")
    b.key("right", False)
    ok &= check(hit == "10f", "run into her: she bounces her (10f)", hit)
    # A hop over her.
    b.wait_for(f"{S}.mode === 'play'", timeout=15)
    wait(2.0)
    b.eval(f"(q => {{ q.people[0].x = {round(exact_x(87.0))}; q.waitUntil = {S}.time.now + 60000; }})({K})")
    x = st()["x"]
    b.teleport(x - 75, D9)
    wait(0.4)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
    b.key("right", True)
    hold_until(b, "right", lambda q: q["x"] > x - 50, timeout=2)
    b.key("right", True)
    b.key("space", True)
    wait(0.3)
    b.key("space", False)
    wait(0.9)
    b.key("right", False)
    s = her(b)
    ok &= check(s["x"] > x + 10 and s["mode"] == "play" and not b.eval(f"{S}.lastMishap"), "a hop clears her", (s["x"] - x, s["mode"]))
    # Her dash: through her; she brakes.
    b.eval(f"{S}.save.verbs.push('dash'); {S}.save.tangerines = 5; {S}.lastMishap = null")
    b.eval(f"(q => {{ q.people[0].x = {round(exact_x(87.0))}; q.waitUntil = {S}.time.now + 60000; }})({K})")
    x = st()["x"]
    b.teleport(x - 110, D9)
    wait(0.4)
    b.key("right", True)
    braked, tapped, frames, wash, end = False, False, set(), 0, now() + 3
    brake = js(b, f"{K}.people[0].meta.anims.brake")
    while now() < end:
        wash = max(wash, b.eval(f"{K}.people[0].washK ?? 0"))
        wait(1 / 30)
        s = her(b)
        if not tapped and x - s["x"] < 70:
            b.tap("d")
            tapped = True
        k = st()
        braked = braked or k["braking"]
        frames.add(k["frame"])
        if s["x"] > x + 30:
            break
    b.key("right", False)
    # (20%, not the 35% of her place, as deck 9's other four when she can pass them: the user, 2026-12-13.)
    ok &= check(abs(wash - 0.2) < 0.002, "washed 20% as she goes through her", wash)
    s = her(b)
    ok &= check(tapped and braked and s["x"] > x and not b.eval(f"{S}.lastMishap"), "her dash: through her, and she brakes",
                (tapped, braked, s["x"] - x))
    end = now() + 4
    while st()["braking"] and now() < end:
        frames.add(st()["frame"])
        wait(1 / 30)
    seen = len({int(f) for f in frames} & set(brake))
    ok &= check(seen >= 10 and not st()["braking"], "her brake played through (its frames seen), then on", (seen, len(brake)))
    # A tangerine: she eats it.
    b.eval(f"(q => {{ q.people[0].x = {round(exact_x(87.0))}; q.waitUntil = {S}.time.now + 60000; }})({K})")
    wait(0.3)
    x = st()["x"]
    b.teleport(x - 45, D9)
    wait(0.4)
    b.eval(f"{S}.save.tangerines = 3; {S}.player.setFlipX(false)")
    b.tap("f")
    ok &= check(wait_js(b, f"{K}.state().eating", 5), "a tangerine thrown to her: she eats it", st())
    wait(0.1)
    ok &= check(not st()["blocking"], "eating she is out of her way")
    b.wait_for(f"!{K}.state().eating", timeout=12)
    b.eval(f"{K}.waitUntil = 0")
    return ok

def scenario_region4__guest(b):
    """Deck 10's guest of 10230 (row 65, the Refinement session, 2026-12-12; src/world/guest.js): he paces 173.5 to 180.5 m
    in his dressing gown, his watch at each end; he never walks into her standing; run into he bounces her (10f); her dash
    past his front: through him, and he looks back after her; from behind: out of her way, no turn; a tangerine he eats; once the tea is hers (out of his sight)
    he waits at his open door (187.6 m), turned to her; if it goes cold he paces again, the door shut; E at his door with the
    tea: he takes it from her hands on the side she is on, hands her book 13, the door shut on him, the delivery done, and
    he is gone."""
    S = "window.__ship"
    W = f"{S}.world"
    K = mover("haz_guest_10")
    D10 = floor_y(10)
    X0, X1, DOOR = exact_x(173.5), exact_x(180.5), exact_x(187.6)
    st = lambda: b.eval(f"{K}.state()")
    b.open("?reset&play&at=guest10&cards=all")
    wait(0.6)
    b.eval(f"{S}.reachCheckpoint('cp_hall_10a')")
    ok = check(st() is not None and st()["stage"] == "walk" and st()["blocking"], "the guest pacing his stretch, in her way", st())
    # His watch at an end of his stretch, then back the other way.
    ok &= check(wait_js(b, f"{K}.state().stage === 'watch'", 25), "at an end, his watch", st())
    k = st()
    ok &= check(abs(k["x"] - X0) < 2 or abs(k["x"] - X1) < 2, "the watch at an end of his stretch", round((k["x"] - exact_x(0)) / 48, 2))
    d0 = k["dir"]
    ok &= check(wait_js(b, f"{K}.state().stage === 'walk'", 4) and st()["dir"] == -d0, "then back the other way", st())

    def facing_him(gap):
        """She is `gap` px ahead of him on his way, he walking at her."""
        b.wait_for(f"{K}.state().stage === 'walk'", timeout=20)
        k = st()
        mid = (X0 + X1) / 2
        if (k["x"] - mid) * k["dir"] > 0:          # (near the end he walks to: wait for his turn)
            b.wait_for(f"{K}.state().dir === {-k['dir']} && {K}.state().stage === 'walk'", timeout=20)
            k = st()
        b.teleport(round(k["x"] + k["dir"] * gap), D10)
        b.eval(f"{S}.player.setFlipX({str(k['dir'] > 0).lower()}); {S}.lastMishap = null; {S}.safeUntil = 0")
        return k

    # He never walks into her standing: 40 px short he turns back.
    k = facing_him(90)
    turned = wait_js(b, f"{K}.state().dir === {-k['dir']}", 6)
    gap = abs(her(b)["x"] - st()["x"])
    ok &= check(turned and gap >= 38 and not b.eval(f"{S}.lastMishap"), "he never walks into her standing: he turns back short of her", gap)
    # Run into: he bounces her (10f).
    k = facing_him(80)
    key = "left" if k["dir"] > 0 else "right"
    b.key(key, True)
    hit = wait_js(b, f"!!{S}.lastMishap", 3)
    b.key(key, False)
    ok &= check(hit and b.eval(f"{S}.lastMishap?.id") == "10f", "run into: he bounces her (10f)", b.eval(f"{S}.lastMishap?.id"))
    b.wait_for(f"{S}.mode === 'play'", timeout=12)
    # Her dash past his front: through him, and he looks back after her. (D takes a tangerine.)
    b.eval(f"{S}.save.verbs.push('dash'); {S}.save.tangerines = 5")
    k = facing_him(110)
    key = "left" if k["dir"] > 0 else "right"
    b.key(key, True)
    tapped, glanced, end = False, False, now() + 3
    while now() < end:
        wait(1 / 30)
        if not tapped and abs(st()["x"] - her(b)["x"]) < 70:
            b.tap("d")
            tapped = True
        glanced = glanced or st()["stage"] == "glance"
        if (her(b)["x"] - st()["x"]) * k["dir"] < -30:
            break
    b.key(key, False)
    ok &= check(tapped and glanced and not b.eval(f"{S}.lastMishap"), "her dash past his front: through him, his look back", (tapped, glanced))
    # Her dash past him from behind: out of her way, washed, no turn (the user, 2026-12-12).
    b.eval(f"{S}.save.tangerines = 5; {S}.lastMishap = null")
    b.wait_for(f"{K}.state().stage === 'walk'", timeout=10)
    k = st()
    b.teleport(round(k["x"] - k["dir"] * 110), D10)
    b.eval(f"{S}.player.setFlipX({str(k['dir'] < 0).lower()})")
    key = "right" if k["dir"] > 0 else "left"
    b.key(key, True)
    tapped, glanced, passable, end = False, False, False, now() + 3
    while now() < end:
        wait(1 / 30)
        if not tapped and abs(st()["x"] - her(b)["x"]) < 70:
            b.tap("d")
            tapped = True
        glanced = glanced or st()["stage"] == "glance"
        passable = passable or (tapped and st()["stage"] == "walk" and not st()["blocking"])
        if (her(b)["x"] - st()["x"]) * k["dir"] > 30:
            break
    b.key(key, False)
    ok &= check(tapped and passable and not glanced and not b.eval(f"{S}.lastMishap"),
                "her dash past him from behind: out of her way, walking on, no turn", (tapped, passable, glanced))
    # A tangerine: he eats it. (Her dash over first: it carries her on.)
    b.wait_for(f"!{S}.lungeSafe() && {S}.mode === 'play' && {K}.state().stage === 'walk' && {K}.state().blocking", timeout=10)
    b.eval(f"(g => {{ g.waitMs = 60000; g.go('wait', {S}.time.now); }})({K})")
    k = st()
    b.teleport(round(k["x"] - 45), D10)
    wait(0.4)
    b.eval(f"{S}.save.tangerines = 3; {S}.player.setFlipX(false)")
    b.tap("f")
    ok &= check(wait_js(b, f"{K}.state().eating", 5), "a tangerine thrown to him: he eats it", st())
    b.wait_for(f"!{K}.state().eating", timeout=10)
    b.eval(f"(g => {{ g.waitMs = null; }})({K})")
    # The tea, hers out of his sight: he waits at his open door.
    b.teleport(round(exact_x(150)), D10)
    wait(0.3)
    b.eval(f"{W}.carryBox.start('tea')")
    wait(0.3)
    k = st()
    ok &= check(k["stage"] == "atdoor" and abs(k["x"] - DOOR) < 2 and not k["blocking"], "the tea hers, out of his sight: he waits at his door", k)
    b.teleport(round(DOOR - 300), D10)
    wait(0.3)
    ok &= check(st()["dir"] == -1, "waiting, turned to her as she comes (forward of him)", st()["dir"])
    # Gone cold: back to his pacing, the door shut.
    b.teleport(round(DOOR - 120), D10)
    wait(0.3)
    b.eval(f"{W}.carryBox.drop()")
    ok &= check(wait_js(b, f"{K}.state().stage === 'walk'", 3), "the tea gone: back to his pacing", st())
    # The tea again, and E at his door: he takes it.
    b.teleport(round(exact_x(150)), D10)
    wait(0.3)
    b.eval(f"{W}.carryBox.start('tea')")
    wait(0.3)
    # (E from where she hands it over, a pace from him: the user, 2026-12-12.)
    b.teleport(round(DOOR - 36), D10)
    b.eval(f"{S}.player.setFlipX(false)")
    wait(0.4)
    b.tap("e")
    took = wait_js(b, f"{K}.state().stage === 'take' && {K}.state().dir === -1 && !{W}.carryBox.kind", 5)
    ok &= check(took and not b.eval(f"{W}.carryBox.kind"), "E at his door: he takes the tea from her hands", st())
    booked = wait_js(b, f"!!{S}.save.books?.['13']", 6)
    ok &= check(booked and st()["stage"] == "take" and st()["visible"], "he hands her book 13 first, still at his door", st())
    ok &= check(wait_js(b, f"{K}.state().stage === 'in'", 5) and not st()["visible"], "then the door shut on him", st())
    ok &= check(b.wait_for(f"{S}.mode === 'play'", timeout=4) is not False and b.eval(f"{S}.save.flags.includes('dlv_tea')"),
                "the delivery done, she is free", b.eval(f"{S}.mode"))
    ok &= check(abs(her(b)["x"] - (DOOR - 34)) < 3, "from her side (forward of him, as she came): a pace from his door, half a pace back as he took it",
                her(b)["x"] - DOOR)
    return ok


def scenario_region4__dome(b):
    """Deck 10's man photographing the dome (10AE, the Refinement session, 2026-12-13; src/world/domeman.js): he shuffles
    backwards from 89.5 to 84.5 m with his camera up, takes the picture, lowers the camera, walks back, and begins again; he
    never backs into her standing, nor walks into her; run into he bounces her (10f) and stands until she is gone; a hop
    clears him from both sides, coming and going; her dash: through him, he nearly topples; a tangerine he eats."""
    S = "window.__ship"
    K = mover("haz_domeman_10")
    D10 = floor_y(10)
    X0, X1 = exact_x(84.5), exact_x(89.5)
    st = lambda: b.eval(f"{K}.state()")
    b.open("?reset&play&at=dome10", start=None)
    wait(0.6)
    k = st()
    ok = check(k and k["stage"] == "shuffle" and k["blocking"] and k["visible"], "the man in his gallery, shuffling backwards, in her way", k)
    ok &= check(b.eval(f"!{S}.world.people.byId.amb_domeman"), "the one who only stood there is gone")
    # A whole round, she out of his way.
    b.eval(f"{S}.player.setFlipX(true)")
    seen, xs, end = [], [], now() + 40
    while now() < end and seen.count("shuffle") < 2 + (seen[:1] == ["shuffle"]):
        wait(1 / 20)
        k = st()
        xs.append(k["x"])
        if not seen or seen[-1] != k["stage"]:
            seen.append(k["stage"])
    ok &= check(seen[:6] == ["shuffle", "aim", "lower", "walk", "raise", "shuffle"], "his round: backwards, the picture, the camera down, back, up again", seen)
    ok &= check(min(xs) >= X0 - 0.5 and max(xs) <= X1 + 0.5 and min(xs) < X0 + 1 and max(xs) > X1 - 1, "over 84.5 to 89.5 m, not past", (min(xs) - X0, max(xs) - X1))

    def at_stage(name, lo=X0 + 60, hi=X1 - 60):
        return wait_js(b, f"(k => k.stage === '{name}' && k.x > {lo} && k.x < {hi})({K}.state())", 40)

    # She stands behind him: he stops short, takes his picture there, and walks back.
    at_stage("shuffle")
    b.teleport(round(st()["x"] - 100), D10)
    b.eval(f"{S}.lastMishap = null")
    stopped = wait_js(b, f"{K}.state().stage === 'aim'", 8)
    gap = st()["x"] - her(b)["x"]
    ok &= check(stopped and 38 <= gap <= 47 and not b.eval(f"{S}.lastMishap"), "he never backs into her standing: he stops short and takes his picture", gap)
    ok &= check(wait_js(b, f"{K}.state().stage === 'walk'", 5), "then walks back", st())
    # And ahead of him, walking back: he stops and raises the camera.
    at_stage("walk")
    b.teleport(round(st()["x"] + 80), D10)
    ok &= check(wait_js(b, f"{K}.state().stage === 'raise'", 5) and st()["x"] < her(b)["x"] - 30 and not b.eval(f"{S}.lastMishap"),
                "nor walks into her: he raises the camera where he is", (st(), her(b)["x"]))
    # Run into from each side: the bounce, and he stands until she is gone.
    for side, key in ((1, "left"), (-1, "right")):
        b.wait_for(f"{S}.mode === 'play'", timeout=12)
        at_stage("shuffle")
        b.teleport(round(st()["x"] + side * 75), D10)
        b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
        b.key(key, True)
        hit = wait_js(b, f"!!{S}.lastMishap", 3)
        b.key(key, False)
        x = st()["x"]
        wait(0.6)
        ok &= check(hit and b.eval(f"{S}.lastMishap?.id") == "10f" and st()["struck"] and abs(st()["x"] - x) < 0.5,
                    f"run into from {'the front' if side > 0 else 'behind'}: the bounce (10f), he stands still", (b.eval(f"{S}.lastMishap"), st()))
        # (Back at her checkpoint she is far off, and he stands still as everyone far off does: on as she comes again.)
        b.wait_for(f"{S}.mode === 'play' && !{S}.respawning", timeout=12)
        b.teleport(round(exact_x(94.6)), D10)
        ok &= check(wait_js(b, f"!{K}.state().struck", 2), "and on once she is gone", st())
    # A hop over him from each side, while he shuffles and while he walks.
    for stage in ("shuffle", "walk"):
        for side, key in ((1, "left"), (-1, "right")):
            b.wait_for(f"{S}.mode === 'play'", timeout=12)
            at_stage(stage)
            b.teleport(round(st()["x"] + side * 110), D10)
            b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
            b.key(key, True)
            wait_js(b, f"Math.abs({S}.player.x - {K}.state().x) < 62", 3)
            b.key("space", True)
            wait(0.4)
            b.key("space", False)
            over = wait_js(b, f"({S}.player.x - {K}.state().x) * {side} < -30", 2)
            b.key(key, False)
            ok &= check(over and not b.eval(f"{S}.lastMishap"), f"a hop over him, he {stage}ing, from {'the front' if side > 0 else 'behind'}", b.eval(f"{S}.lastMishap"))
    # Her dash through him: he nearly topples, then on as he was.
    b.eval(f"{S}.save.verbs.push('dash')")
    for stage in ("shuffle", "walk"):
        b.wait_for(f"{S}.mode === 'play'", timeout=12)
        at_stage(stage)
        b.eval(f"{S}.save.tangerines = 5; {S}.lastMishap = null; {S}.safeUntil = 0")
        b.teleport(round(st()["x"] + 120), D10)
        b.key("left", True)
        wait_js(b, f"{S}.player.x - {K}.state().x < 66", 3)
        b.tap("d")
        toppled = wait_js(b, f"{K}.state().stage === 'topple'", 1.5)
        free = not st()["blocking"]
        past = wait_js(b, f"{S}.player.x < {K}.state().x - 30", 2)
        b.key("left", False)
        ok &= check(toppled and free and past and not b.eval(f"{S}.lastMishap"), f"her dash through him, he {stage}ing: he nearly topples", (toppled, free, past, st()))
        ok &= check(wait_js(b, f"{K}.state().stage === '{stage}'", 4), "and on as he was", st())
    # A tangerine thrown at him from either side: it bounces up off him, he drops the camera and catches it, eats it, the camera
    # up again. (The user, 2026-12-13: not up into his hand from the floor.)
    for side in (1, -1):
        b.wait_for(f"{S}.mode === 'play'", timeout=12)
        at_stage("shuffle", lo=X0 + 100)
        b.teleport(round(st()["x"] + side * 60), D10)
        b.eval(f"{S}.save.tangerines = 3; {S}.lastMishap = null; {S}.player.setFlipX({str(side > 0).lower()})")
        b.tap("f")
        where = "the front" if side > 0 else "behind"
        ok &= check(wait_js(b, f"{K}.state().stage === 'take'", 3) and not st()["blocking"], f"a tangerine thrown at him from {where}: it bounces off him, the camera down", st())
        ys, end = [], now() + 1.5
        while now() < end and not st()["eating"]:
            ys.append(D10 - b.eval(f"{K}.fruit?.img.y ?? {D10}"))
            wait(1 / 60)
        ok &= check(st()["eating"] and max(ys) > 45, "up in an arc and into his hand: he eats it", (round(max(ys)), st()))
        ok &= check(wait_js(b, f"{K}.state().stage === 'shuffle' && {K}.state().blocking", 12), "then the camera up again, and on backwards", st())
    # One lying at his feet he does not notice.
    at_stage("walk")
    b.teleport(round(X1 + 130), D10)
    b.eval(f"{S}.loose.make({{ x: {round(X1 - 70)}, y: {D10 - 6}, route: 'inside' }}, true)")
    n = b.eval(f"{S}.loose.all.length")
    ok &= check(not wait_js(b, f"{K}.state().stage === 'take'", 6) and b.eval(f"{S}.loose.all.length") == n, "one on the floor he walks past", (n, st()))
    return ok


def scenario_region4__stairfan(b):
    """The fan waiting on the aft stairs (the user, 2026-12-14, 10BH; 2026-12-15, 11BY; src/world/stairfan.js): he sits on the flight from deck 10, his
    mug empty; up at their foot: no way, no rope and no sign, her shrug; her dash and a tangerine by him are nothing to him. Once she has been on deck
    11 he is on the next flight, this one open both ways; once on deck 12, on neither."""
    S = "window.__ship"
    K, K11 = mover("blk_fan_c"), mover("blk_fan_c11")
    st = lambda k=K: b.eval(f"{k}.state()")
    ropes = lambda: b.eval(f"{S}.progress.blockDrawings.filter(d => d.id.startsWith('fans')).length")
    b.open("?reset&play&at=fan10&did=bb1&tangerines=infinite", start=None)
    wait(0.5)
    ok = check(st()["on"] and st()["visible"] and not st(K11)["visible"] and ropes() == 0, "he sits on deck 10's stairs, no rope across them", (st(), st(K11), ropes()))
    seen = set()
    # (Three looks at each of his pictures, a whole round and a bit.)
    for _ in range(90):
        wait(1 / 30)
        seen.add(st()["frame"])
    ok &= check(seen == set(range(12)), "his sigh, whole", sorted(seen))
    b.shot("region4-stairfan")
    foot = b.eval(f"{K}.def.x")
    b.teleport(foot, floor_y(10))
    wait(0.4)
    b.eval(f"{S}.lastBlocked = null")
    b.key("up", True)
    wait(0.3)
    b.key("up", False)
    ok &= check(b.eval(f"{S}.mode") == "play" and b.state()["y"] == floor_y(10) and b.eval(f"{S}.lastBlocked?.shrug") and b.eval(f"{S}.lastBlocked.text") == "",
                "up at their foot: no way, a shrug", b.eval(f"{S}.lastBlocked"))
    wait(1.5)
    b.eval(f"{S}.save.verbs.push('dash'); 1")
    b.tap("d")
    wait(1.0)
    b.tap("f")
    wait(1.0)
    ok &= check(st()["on"] and not b.eval(f"!!{S}.lastMishap"), "her dash and a tangerine beside him: nothing", st())
    # On deck 11 (region 6): he has moved up a flight, and the one below is open.
    foot11 = b.eval(f"{K11}.def.x")
    b.teleport(foot11 - 60, floor_y(11))
    wait(0.5)
    ok &= check(6 in save_list(b, "regions") and not st()["visible"] and st(K11)["visible"], "on deck 11: he sits on the flight up to deck 12", (st(), st(K11)))
    b.teleport(foot11, floor_y(11))
    wait(0.3)
    b.eval(f"{S}.lastBlocked = null")
    b.key("up", True)
    wait(0.3)
    b.key("up", False)
    ok &= check(b.eval(f"{S}.mode") == "play" and b.state()["y"] == floor_y(11) and b.eval(f"{S}.lastBlocked?.shrug"), "up at its foot: no way, a shrug", b.eval(f"{S}.lastBlocked"))
    wait(1.5)
    b.hold("down", 1.0)
    ok &= check(b.state()["y"] > floor_y(11) + 20, "down the stairs to deck 10: open", b.state())
    b.teleport(foot, floor_y(10))
    wait(0.4)
    b.hold("up", 1.0)
    ok &= check(b.state()["y"] < floor_y(10) - 20, "and up them from deck 10", b.state())
    b.teleport(foot11, floor_y(11))
    b.eval(f"{S}.save.regions.push(8); {S}.world.refresh(); {S}.progress.refresh(); 1")
    wait(0.3)
    ok &= check(not st()["visible"] and not st(K11)["visible"], "region 8: he is off the stairs", (st(), st(K11)))
    b.hold("up", 1.0)
    ok &= check(b.state()["y"] < floor_y(11) - 20, "and she goes up to deck 12", b.state())
    return ok


def scenario_region4__cart(b):
    """Deck 10's cart at 118 m, right under deck 11's towel war (the user, 2026-12-14: "a partial invisible wall ... One time it even
    bounced me"): every jump that clears it goes over clean, both ways, from any take-off; the two ladies over the ceiling never
    reach her, and a tangerine thrown up under them is not theirs either."""
    S = "window.__ship"
    D10 = floor_y(10)
    b.open("?reset&play&at=hall10&cards=all&tangerines=infinite", start=None)
    wait(0.5)
    x = b.eval(f"{S}.world.solids.find(t => t.id === 'haz_cart_10_118').zone.x")
    ok, bad = True, []
    for way, key in ((1, "right"), (-1, "left")):
        for off in range(22, 70, 6):
            b.eval(f"{S}.lastMishap = null")
            b.teleport(x - way * (off + 50), D10)
            b.key(key, True)
            hold_until(b, [], lambda s: (s["x"] - x) * way > -off, 2)
            b.key("space", True)
            wait(0.35)
            b.key("space", False)
            s = hold_until(b, [], lambda s: (s["x"] - x) * way > 60 or s["mode"] != "play", 2)
            b.key(key, False)
            if s["mode"] != "play" or (s["x"] - x) * way < 60 or b.eval(f"!!{S}.lastMishap"):
                bad.append((key, off, s["mode"], round(s["x"] - x), b.eval(f"{S}.lastMishap?.id")))
                hold_until(b, [], lambda s: s["mode"] == "play" and not b.eval(f"{S}.respawning"), 12)
            wait(0.3)
    ok &= check(not bad, "sixteen jumps over the cart, both ways: all clear, nobody hits her", bad)
    T = f"{S}.world.towelWar"
    b.teleport(round(b.eval(f"{T}.def.x")) - 40, D10)
    wait(0.5)
    seen = []
    b.key("right", True)
    for _ in range(3):
        b.key("space", True)
        wait(0.35)
        b.key("space", False)
        seen.append(b.eval(f"[{T}.dent !== null, {T}.through]"))
        wait(0.6)
    b.key("right", False)
    ok &= check(not b.eval(f"!!{S}.lastMishap") and not any(any(q) for q in seen), "jumping along under the two ladies: nothing of theirs", (seen, b.state()))
    return ok


def scenario_region9__lamp(b):
    """Deck 10's lamp at the officers' corridor (10BB, L7, the Refinement session, 2026-12-14): down the forward stairs from deck 12
    with Cagney's lamp her last, through the glass door her card opens, past the white crew door at 72 m: it is lit; run into
    the officer who tosses his cap, she comes back there, in play, clear of him; at the bridge's door that one takes over."""
    S = "window.__ship"
    D10 = floor_y(10)
    mine = lambda: b.eval(f"{S}.save.lastCheckpoint")
    b.open("?reset&play&at=technical&did=horn,wedding,cake_done&cards=all", start=None)
    wait(0.5)
    b.eval(f"{S}.reachCheckpoint('cp_technical')")
    (x10, _), (x11, _) = flight_feet("stairs-forward-10-11")
    b.teleport(x10 + 24, floor_y(12))
    wait(0.3)
    down = stairs_to(b, 11, at=x10) and stairs_to(b, 10, at=x11)
    ok = check(down and mine() == "cp_technical", "down the forward stairs to deck 10: Cagney's lamp is still her last", (b.state(), mine()))
    ok &= check(use_door(b, 10, 74, 1), "the glass door at 74 m opens")
    hold_until(b, "left", lambda s: s["x"] < exact_x(72) - 14, 4)
    ok &= check(mine() == "cp_10_officers", "past the white crew door at 72 m: its lamp is lit", mine())
    b.shot("region9-lamp")
    b.eval(f"{S}.lastMishap = null")
    hold_until(b, "left", lambda s: b.eval(f"!!{S}.lastMishap"), 15)
    ok &= check(b.eval(f"!!{S}.lastMishap"), "run into the officer", b.eval(f"{S}.lastMishap"))
    wait_js(b, f"!{S}.respawning && {S}.mode === 'play'", 15)
    s = b.state()
    ok &= check(abs(s["x"] - exact_x(72)) < 10 and s["y"] == D10, "she comes back at that lamp", s)
    b.eval(f"{S}.lastMishap = null")
    wait(12)
    ok &= check(not b.eval(f"!!{S}.lastMishap"), "standing there twelve seconds, nothing of his reaches her", b.eval(f"{S}.lastMishap"))
    b.teleport(exact_x(44.5), D10)
    hold_until(b, "left", lambda s: s["x"] < exact_x(43) - 80, 4)
    ok &= check(mine() == "cp_bridge", "at the bridge's door, that lamp takes over", mine())
    return ok


def scenario_region9__spalamp(b):
    """Deck 11's lamp inside the spa (L8, 11DV; the user, 2026-12-15): down the forward stairs from deck 12 with Cagney's lamp her
    last (she never passes the gym's), in at the spa's glass door, its leaf clear of the cooler and of the lamp's door; past the
    lamp it is lit; the sauna's steam puts her back there, in play, and nothing reaches her there."""
    S, D11 = "window.__ship", floor_y(11)
    mine = lambda: b.eval(f"{S}.save.lastCheckpoint")
    b.open("?reset&play&at=technical&did=horn,wedding,cake_done&cards=all", start=None)
    wait(0.5)
    b.eval(f"{S}.reachCheckpoint('cp_technical')")
    b.teleport(flight_feet("stairs-forward-11-12")[1][0], floor_y(12))
    wait(0.3)
    ok = check(stairs_to(b, 11) and mine() == "cp_technical", "down the forward stairs to deck 11: Cagney's lamp is still her last", (b.state(), mine()))
    b.teleport(exact_x(74) + 16, D11)
    b.tap("e")
    wait(0.5)
    ok &= check(b.eval(f"{S}.bulkheads.find(d => d.id === 'spa-door').open"), "the spa's glass door opens")
    at = b.eval(f"""(() => {{ const o = {{}}; for (const q of {S}.worldLayer.list) {{ const f = q.frame?.name; if (!q.getBounds || q.y !== {D11}) continue; const r = q.getBounds();
        if (r.right > {exact_x(71.5)} && r.left < {exact_x(74)} && /^(water-dispenser|door-crew|door-deck)/.test(f)) o[f.replace(/-(lt|ajar)$/, '')] = [r.left, r.right]; }} return o; }})()""")
    ok &= check(len(at) == 3 and at["door-crew"][1] < at["water-dispenser"][0] and at["water-dispenser"][1] < at["door-deck"][0],
                "the lamp's door, the cooler and the open leaf clear of each other", at)
    ok &= check(walk_to(b, 11, 71.4, limit=10) == "" and mine() == "cp_spa", "past the lamp inside the spa: it is lit", mine())
    b.shot("region9-spalamp")
    b.teleport(exact_x(66), D11)            # (past the man with the elastic band: `region9.band`)
    r = walk_to(b, 11, 51.7, limit=30)
    ok &= check(r == "" or r.startswith("hit: 17"), "on to the sauna's stove", r)
    ok &= check(wait_js(b, f"{S}.lastMishap?.id === '17'", 8), "the steam has her", b.eval(f"{S}.lastMishap"))
    wait(2)
    wait_js(b, f"!{S}.respawning && {S}.mode === 'play'", 15)
    s = b.state()
    ok &= check(abs(s["x"] - 3946) < 10 and s["y"] == D11, "she comes back at the lamp", s)
    b.eval(f"{S}.lastMishap = null")
    wait(12)
    return ok & check(not b.eval(f"!!{S}.lastMishap"), "standing there twelve seconds, nothing reaches her", b.eval(f"{S}.lastMishap"))


def scenario_region9__band(b):
    """Deck 11's aerobics studio made over and the man with the elastic band in it (the user, 2026-12-17: 11EF, 11EJ; src/world/band.js): the room as approved; his round,
    low and high; low hopped, high crawled under, from either side; run into, held at the waist and slung back the way she came, onto her bottom (48), back at the lamp; her
    dash through it, he taking no notice; a tangerine eaten, her way free meanwhile; nothing of it from outside; gone with the catch."""
    S, D11 = "window.__ship", floor_y(11)
    Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_band_11')"
    st = lambda: b.eval(f"{Q}.state()")
    x = lambda: b.eval(f"{S}.player.x")
    hit = lambda: b.eval(f"{S}.lastMishap?.id")

    def until(f, limit=8):
        t0 = now()
        while now() - t0 < limit:
            if f():
                return True
            b.advance(0.02)
        return False

    def stand(px):
        wait_js(b, f"{S}.mode === 'play' && !{S}.respawning && !{S}.isSafe()", 15)
        wait(0.4)                           # (stopped first: moved on the run she is back where she ran)
        b.eval(f"{S}.lastMishap = null")
        b.teleport(px, D11)
        wait(1.1)                           # (the second's grace after she is hers again)

    def caught(key, start, side):
        stand(start)
        b.key(key, True)
        got = until(lambda: hit(), 5)
        b.key(key, False)
        good = check(got and hit() == "48", f"run into it from {side}: 48", hit())
        good &= check(until(lambda: (st()["gag"] or {}).get("slung"), 3), "held at the waist, then slung back")
        far = x()
        good &= check(until(lambda: (st()["gag"] or {}).get("sat"), 2), "onto her bottom")
        back = x()
        good &= check((far > 3846 > back) if key == "right" else (far < 3787 and back > 3862), "over the way she came, clear of him", (far, back))
        until(lambda: st()["gag"] is None and b.eval(f"{S}.mode === 'play' && !{S}.respawning"), 8)
        return good & check(abs(x() - 3946) < 10, "back at the studio's lamp", x())

    b.open("?reset&play&at=aerobics11&cards=all&tangerines=infinite", start=None)
    wait(0.8)
    b.eval(f"{S}.reachCheckpoint('cp_spa')")
    has = b.eval(f"""(() => {{ const o = {{}}; for (const q of {S}.worldLayer.list) {{ const f = String(q.frame?.name); if (q.y === {D11} && q.x > 3600 && q.x < 4030 && /^(yoga-rack|gym-shelf|water-dispenser|gym-bottle|dumbbells)/.test(f)) o[f] = q.x; }} return o; }})()""")
    ok = check(has == {"yoga-rack-lt": 3657, "gym-shelf-lt": 3889, "water-dispenser-lt": 3975}, "the mats, the shelf and the cooler where approved, nothing on the floor", has)
    ok &= check(b.eval(f"{S}.textures.exists('aerobics-room') && {S}.worldLayer.list.some(q => q.texture?.key === 'aerobics-room' && q.x === 3600)"), "the room's picture behind them")
    stand(3740)
    ok &= check(until(lambda: st()["low"]) and until(lambda: st()["high"]) and until(lambda: st()["low"]), "low, high, low again")
    # Hopped while it is low, both ways.
    for key, start, off, end in (("right", 3690, 3764, 3900), ("left", 3930, 3864, 3700)):
        stand(start)
        until(lambda: st()["high"]); until(lambda: st()["low"])
        b.key(key, True)
        until(lambda: (x() - off) * (1 if key == "right" else -1) >= 0, 3)
        b.key("space", True)
        until(lambda: (x() - end) * (1 if key == "right" else -1) >= 0 or hit(), 3)
        b.key("space", False); b.key(key, False)
        ok &= check(not hit(), f"hopped low, going {key}", (x(), hit()))
        wait(0.5)
    # Under it on hands and knees while it is high, both ways.
    for key, start, end in (("right", 3758, 3866), ("left", 3872, 3762)):
        stand(start)
        until(lambda: st()["low"]); until(lambda: st()["high"])
        b.key("down", True)
        wait(0.1)
        b.key(key, True)
        until(lambda: (x() - end) * (1 if key == "right" else -1) >= 0 or hit(), 4)
        b.key(key, False); b.key("down", False)
        ok &= check(not hit(), f"crawled under, going {key}", (x(), hit()))
        wait(0.5)
    ok &= caught("right", 3700, "forward")
    ok &= caught("left", 3925, "aft")
    b.shot("region9-band")
    # Her dash, through it, his round going on.
    stand(3690)
    b.key("right", True)
    until(lambda: x() > 3750, 3)
    b.tap("d", 0.05)
    until(lambda: x() > 3880 or hit(), 3)
    b.key("right", False)
    ok &= check(not hit() and not st()["gag"], "her dash is through it", (x(), hit()))
    # A tangerine: he eats it, the band down, she walks past.
    stand(3734)
    b.tap("right", 0.03)
    b.tap("f", 0.05)
    ok &= check(until(lambda: st()["eating"], 3), "a tangerine thrown to him: he eats it")
    b.key("right", True)
    until(lambda: x() > 3880 or hit(), 4)
    b.key("right", False)
    ok &= check(not hit() and st()["eating"], "her way free while he eats", (x(), hit()))
    ok &= check(until(lambda: not st()["eating"], 12), "then on with his round")
    stand(3930)
    b.tap("o")
    wait(1.5)
    seen = b.eval(f"(q => [q.people[0].sprite.alpha, q.far.alpha, q.near.alpha])({Q})")
    ok &= check(seen == [0, 0, 0], "nothing of him or his band on the hull from outside", seen)
    b.tap("o")
    wait(1.5)
    b.eval(f"{S}.progress.setFlag('catch')")
    wait(0.5)
    b.eval(f"{S}.lastMishap = null")
    b.teleport(3700, D11)
    b.key("right", True)
    until(lambda: x() > 3880 or hit(), 4)
    b.key("right", False)
    return ok & check(st()["gone"] and not hit(), "after the catch he is gone, the way free", (st()["gone"], hit()))


def scenario_region9__barbell(b):
    """Deck 11's gym made over and the man with the barbell across her way (the user, 2026-12-17: 11EK, 11EQ, 11ET; src/world/barbell.js): the room as approved, its crew door in the
    middle of the panelling, its glass doors opening out of it; his round; run under while it is up, hopped in two while it rests, from either side; run into, up with it and down
    onto her bottom, her seat on the floor's own row (49), back at the lamp; her cry has him snatch it up; a tangerine eaten with one hand, her way free; nothing of him from outside;
    gone with the catch. And every sit of hers on the floor's row (`tools/check_sits.py`)."""
    from PIL import Image
    from check_sits import seat_row
    S, D11, K = "window.__ship", floor_y(11), mover("haz_barbell_11")
    X = 5300
    st = lambda: b.eval(f"{K}.state()")
    x = lambda: b.eval(f"{S}.player.x")
    hit = lambda: b.eval(f"{S}.lastMishap?.id")

    def until(f, limit=8):
        t0 = now()
        while now() - t0 < limit:
            if f():
                return True
            b.advance(1 / 60)
        return False

    def stand(px):
        wait_js(b, f"{S}.mode === 'play' && !{S}.respawning && !{S}.isSafe()", 15)
        wait(0.4)
        b.eval(f"{S}.lastMishap = null")
        b.teleport(px, D11)
        wait(1.1)

    def at_start(mode):
        until(lambda: st()["mode"] != mode)
        return until(lambda: st()["mode"] == mode)

    def door_aft():
        b.eval(f"{S}.setBulkheadOpen({S}.bulkheads.find(k => k.id === 'part-door-11-102'), true); 1")

    b.open("?reset&play&at=barbell11&did=bb1&tangerines=infinite", start=None)
    wait(0.8)
    ok = check(b.eval(f"{S}.save.lastCheckpoint") == "cp_gym" and not hit(), "the start beside him, the gym's lamp counted as passed")
    has = b.eval(f"""(() => {{ const o = {{}}; for (const q of {S}.worldLayer.list) {{ const f = String(q.frame?.name); if (q.y === {D11} && q.x > 4416 && q.x < 5376 && /^(gym-stack|dumbbell-rack|weight-bench|exercise-bike)/.test(f)) o[f] = q.x; }} return o; }})()""")
    ok &= check(has == {"exercise-bike-lt": 4838, "gym-stack-lt": 4927, "dumbbell-rack-lt": 5214}, "one bike, the silver machine, the dumbbells where the bench was, no bench", has)
    ok &= check(b.eval(f"{S}.worldLayer.list.some(q => q.texture?.key === 'gym-room' && q.x === 4416)") and b.eval(f"{S}.checkpoints.find(c => c.id === 'cp_gym').x") == 4443, "the room's picture, the crew door in the middle of its panelling")
    ok &= check(b.eval(f"['part-door-11-82', 'part-door-11-102'].map(i => {S}.bulkheads.find(k => k.id === i).swing)") == [-1, 1], "both glass doors open out of the gym")
    # Under it while it is up, over it while it rests.
    for key, s in (("right", 1), ("left", -1)):
        stand(X - s * 72)
        door_aft()
        at_start("held")
        b.key(key, True)
        until(lambda: (x() - X) * s > 58 or hit(), 3)
        b.key(key, False)
        ok &= check(not hit() and (x() - X) * s > 50, f"under it, going {key}", (x(), hit()))
        stand(X - (74 if s > 0 else -100))            # (clear of the blue ball's roll)
        door_aft()
        at_start("low")
        b.key(key, True)
        until(lambda: (x() - X) * s >= -72, 2)
        b.key("space", True)
        until(lambda: not b.eval(f"{S}.grounded"), 1); until(lambda: b.eval(f"{S}.grounded"), 2)
        b.key("space", False); b.advance(0.03); b.key("space", True)
        until(lambda: (x() - X) * s > 60 or hit(), 2)
        b.key("space", False); b.key(key, False)
        ok &= check(not hit() and (x() - X) * s > 55, f"over it in two hops, going {key}", (x(), hit()))
        stand(X - (74 if s > 0 else -100))            # (clear of the blue ball's roll)
        door_aft()
        at_start("low")
        b.key(key, True)
        wait(0.55)
        b.key(key, False)
        ok &= check(not hit() and 50 < (X - x()) * s < 64, f"its plates stop her, going {key}", (x(), hit()))
    # Into it, from either side.
    for key, s in (("right", 1), ("left", -1)):
        stand(X - s * 66)
        until(lambda: st()["mode"] == "up" and st()["pic"][1] >= 1)
        b.key(key, True)
        until(hit, 3)
        b.key(key, False)
        ok &= check(hit() == "49", f"run into it, going {key}: 49", hit())
        top = []
        until(lambda: (top.append(st()["gag"]["y"]) or st()["mode"] == "drop"), 5)
        ok &= check(min(top) < D11 - 4, "off her feet with it", min(top))
        ok &= check(until(lambda: st()["gag"]["sat"], 3), "down again she lets go")
        rows = set()

        def seat():
            g = st()["gag"]
            if not g or not g["dazed"]:
                return False
            im, j = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA"), json.loads((ROOT / "assets/sprites/her.json").read_text(encoding="utf8"))
            c, f = j["cell"], int(g["frame"])
            n = im.width // c
            rows.add(g["y"] - D11 + seat_row(im.crop((f % n * c, f // n * c, f % n * c + c, f // n * c + c))) - c + 1)
            return len(rows) and g["sheet"] == "her"
        until(seat, 3)
        ok &= check(rows == {0}, "sat with her seat on the floor's own row", rows)
        if s > 0:
            b.shot("region9-barbell")
        until(lambda: st()["gag"] is None and b.eval(f"{S}.mode === 'play' && !{S}.respawning"), 8)
        ok &= check(abs(x() - 4443) < 10, "back at the gym's lamp", x())
    # Standing under it as it comes down.
    stand(X + 6)
    ok &= check(until(hit, 8) and hit() == "49", "stood under it, it has her on its way", hit())
    until(lambda: st()["gag"] is None and b.eval(f"{S}.mode === 'play' && !{S}.respawning"), 10)
    # Her cry.
    stand(X - 74)
    at_start("low")
    b.key("right", True)
    b.tap("d", 0.05)
    ok &= check(until(lambda: st()["mode"] == "snatch", 1), "her cry: he snatches it up", st()["mode"])
    until(lambda: x() > X + 55 or hit(), 3)
    b.key("right", False)
    ok &= check(not hit(), "and her dash is through", (x(), hit()))
    wait(1)                                 # (out of her dash, stopped, before she is moved)
    # A tangerine.
    stand(X - 74)
    b.tap("right", 0.03)
    b.tap("f", 0.05)
    ok &= check(until(lambda: st()["mode"] == "eat", 5), "a tangerine: the bar in one hand, he eats")
    b.key("right", True)
    until(lambda: x() > X + 55 or hit(), 3)
    b.key("right", False)
    ok &= check(not hit() and st()["mode"] == "eat", "her way free while he eats", (x(), hit()))
    ok &= check(until(lambda: st()["mode"] == "low", 8) and not st()["fruit"], "then on with his round")
    b.tap("o")
    wait(1.5)
    ok &= check(b.eval(f"{K}.pic.alpha") == 0, "nothing of him on the hull from outside")
    b.tap("o")
    wait(1.5)
    b.eval(f"{S}.progress.setFlag('catch')")
    wait(0.5)
    b.eval(f"{S}.lastMishap = null")
    b.teleport(X - 70, D11)
    b.key("right", True)
    until(lambda: x() > X + 55 or hit(), 4)
    b.key("right", False)
    return ok & check(st()["gone"] and not hit(), "after the catch he is gone, the way free", (st()["gone"], hit()))


def scenario_region9__cap(b):
    """Deck 10's officer who tosses his cap (10AT, the Refinement session, 2026-12-13; src/world/capofficer.js), 54 to 70 m: he strolls,
    stops, takes the cap off and tosses it: once he catches it on his head, the next time he drops it, by turns, whatever she does; it
    rolls off ahead of him on its side: her trip (25a), he stands until she is gone, then picks it up; one hop clears the cap and
    him, from either side; run into he bounces her (10f), he never walks into her standing; her dash: he salutes; a tangerine he
    catches in the cap and eats, from either side; on the rolling cap it stops it, on him after the cap it only bounces; a load: his back."""
    S = "window.__ship"
    K = mover("haz_capofficer_10")
    D10 = floor_y(10)
    X0, X1, MID = exact_x(54), exact_x(70), exact_x(62)
    st = lambda: b.eval(f"{K}.state()")

    def put(dx, stage="stroll", way=1, walk=9e9, throws=0, face=None):
        """He at 62 m facing `way`, she `dx` px from him; he strolls `walk` ms; `throws` so far (1: the next he drops)."""
        b.wait_for(f"{S}.mode === 'play' && !{S}.respawning", timeout=15)
        b.eval(f"(k => {{ const p = k.people[0]; k.cap = null; k.struck = 0; k.through = false; k.criedUntil = 0; k.throws = {throws};"
               f" p.x = {MID}; p.dir = {way}; k.go('{stage}', {S}.time.now); k.walkFor = {walk}; }})({K})")
        b.eval(f"{S}.loose.all.slice().forEach(t => {S}.loose.remove(t))")
        b.teleport(round(MID + dx), D10)
        b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0; {S}.player.setFlipX({str((dx if face is None else face) > 0).lower()})")

    def rolling(way=1):
        """The cap just off him and rolling, she well out of its way."""
        put(360 * way, stage="ready", way=way, throws=1)
        return wait_js(b, f"{K}.state().cap?.state === 'roll'", 3)

    # (`stay`: a bump puts her back on the spot, as the user played it; at her lamp, far off, he stands still.)
    b.open("?reset&play&stay&at=officers10&cards=all", start=None)
    wait(0.5)
    k = st()
    ok = check(k and k["stage"] in ("stroll", "stop", "off", "ready", "toss", "on") and k["visible"] and k["blocking"], "the officer on his round, in her way", k)
    ok &= check(b.eval(f"!{S}.world.people.byId.amb_officer_10"), "the one who was only background is gone")
    # His throws, whatever she does: caught, dropped, caught, dropped (the user, 2026-12-13: "I watched him and watched him and watched
    # him, he never dropped it again"; "I also followed him, jumped around him"; "Make him drop it every second time").
    for what in ("standing by him", "following him and jumping round him"):
        put(-70)
        b.eval(f"{K}.walkFor = 1000")
        turns, was, xs, key, end = [], None, [], None, now() + 100
        while now() < end and len(turns) < 4:
            k, h = st(), her(b)
            if k["stage"] != was and k["stage"] in ("toss", "miss"):
                turns.append(k["stage"])
            was = k["stage"]
            xs.append(k["x"])
            if what != "standing by him":
                dx = h["x"] - k["x"]
                want = None if h["mode"] != "play" else "left" if dx > 80 else "right" if dx < -80 else key or "left"
                if want != key:
                    if key:
                        b.key(key, False)
                    if want:
                        b.key(want, True)
                    key = want
                if h["mode"] == "play" and h["down"] and 34 < abs(dx) < 60:
                    b.key("space", True)
                    wait(0.3)
                    b.key("space", False)
            wait(0.05)
        if key:
            b.key(key, False)
        ok &= check(turns == ["toss", "miss"] * 2, f"she {what}: he catches it, drops it, catches it, drops it", turns)
        ok &= check(min(xs) >= X0 - 0.5 and max(xs) <= X1 + 0.5, "on 54 to 70 m, not past", (min(xs) - X0, max(xs) - X1))
    # He drops it, she running at him: over it she goes.
    put(430, stage="stop", throws=1)
    b.key("left", True)
    wait_js(b, f"{K}.state().cap?.state === 'roll'", 2)
    gap = her(b)["x"] - st()["cap"]["x"]
    hit = wait_js(b, f"!!{S}.lastMishap", 3)
    b.key("left", False)
    ok &= check(gap > 60 and hit and b.eval(f"{S}.lastMishap?.id") == "25a", "the cap rolls at her, with time for a hop: run into, she trips over it (25a)", (round(gap), b.eval(f"{S}.lastMishap")))
    x = st()["x"]
    wait(0.8)
    ok &= check(st()["struck"] and abs(st()["x"] - x) < 0.5 and st()["cap"]["state"] == "lying", "the cap stops there, he stands", st())
    b.shot("region9-cap")
    b.wait_for(f"{S}.mode === 'play' && !{S}.respawning", timeout=15)
    b.teleport(round(MID + 300), D10)
    ok &= check(wait_js(b, f"{K}.state().stage === 'pickup'", 4) and wait_js(b, f"{K}.state().stage === 'stroll' && !{K}.state().cap", 6), "she gone, he picks it up and walks on", st())
    # One hop over the cap and him, from either side.
    for side, key in ((1, "left"), (-1, "right")):
        put(side * 430, stage="stop", way=side, throws=1)
        b.key(key, True)
        wait_js(b, f"{K}.state().cap && ({S}.player.x - {K}.state().cap.x) * {side} <= 60", 6)
        b.key("space", True)
        wait(0.4)
        b.key("space", False)
        over = wait_js(b, f"({S}.player.x - {K}.state().x) * {side} < -40", 3)
        b.key(key, False)
        ok &= check(over and not b.eval(f"{S}.lastMishap"), f"a hop over the cap and him from {'aft' if side > 0 else 'forward'}", b.eval(f"{S}.lastMishap"))
        ok &= check(wait_js(b, f"{K}.state().stage === 'pickup'", 5), "and he has his cap again", st())
    # Run into, and she standing in his way.
    put(80)
    b.key("left", True)
    hit = wait_js(b, f"!!{S}.lastMishap", 3)
    b.key("left", False)
    ok &= check(hit and b.eval(f"{S}.lastMishap?.id") == "10f" and st()["struck"], "run into, he bounces her (10f)", b.eval(f"{S}.lastMishap"))
    # Run into in the middle of something, he finishes it (the user, 2026-12-15: "he was in the middle of throwing up his cap, and he
    # just froze mid action"): the cap comes down on his head; dropped, he is after it while she sits behind him; she between
    # him and it, he waits; strolling, he stands on both feet.
    def caught(what, throws, side):
        """She runs into him a third of a second into `what`, from ahead of him (`side` 1) or behind."""
        put(side * 200, stage="stroll" if what == "stroll" else "ready", throws=throws)
        wait_js(b, f"{K}.state().stage === '{what}'", 2)
        wait(0.35)
        b.eval(f"(k => {{ const S = {S}, p = k.people[0]; k.graceUntil = k.bouncedAt = 0; S.player.body.reset(p.x + {side * 16}, {D10});"
               f" S.player.setFlipX({str(side > 0).lower()}); S.player.body.setVelocityX({-side * 140}); }})({K})")
        return wait_js(b, f"{S}.lastMishap?.id === '10f'", 0.3)
    down = f"{S}.mode !== 'play' && !{S}.respawning"
    hit = caught("toss", 0, -1)
    ok &= check(hit and wait_js(b, f"{K}.state().stage === 'on'", 1.5) and b.eval(down) and b.eval(f"!{K}.capImg.visible"),
                "run into as he tosses it: the cap comes down on his head all the same", st())
    hit = caught("miss", 1, -1)
    at = st()["x"]
    ok &= check(hit and wait_js(b, f"{K}.state().x > {at} + 40", 1.9) and b.eval(down), "as he drops it, she behind him: he is after it while she sits", (at, st()))
    hit = caught("miss", 1, 1)
    at = st()["x"]
    rolls = wait_js(b, f"{K}.state().cap?.x > {at} + 60", 1.6)
    ok &= check(hit and rolls and b.eval(down) and abs(st()["x"] - at) < 0.5, "she in front of him: the cap rolls by, he waits", (at, st()))
    hit = caught("stroll", 0, -1)
    wait(0.5)
    ok &= check(hit and b.eval(down) and b.eval(f"(p => p.sprite.frame.name == p.meta.stand)({K}.people[0])"), "strolling: he stands on both feet", st())
    put(90)
    ok &= check(wait_js(b, f"{K}.state().dir === -1", 3) and MID + 90 - st()["x"] > 36 and not b.eval(f"{S}.lastMishap"), "she standing in his way: he turns back", st())
    # Her dash.
    b.eval(f"{S}.save.verbs.push('dash'); {S}.save.tangerines = 5")
    put(130)
    b.key("left", True)
    wait_js(b, f"{S}.player.x - {K}.state().x < 70", 3)
    b.tap("d")
    salutes = wait_js(b, f"{K}.state().stage === 'salute'", 1.5)
    free = not st()["blocking"]
    past = wait_js(b, f"{S}.player.x < {K}.state().x - 30", 2)
    b.key("left", False)
    ok &= check(salutes and free and past and not b.eval(f"{S}.lastMishap"), "her dash through him: he salutes", (salutes, free, past, st()))
    ok &= check(wait_js(b, f"{K}.state().stage === 'stroll' && {K}.state().blocking", 4), "and on with his round", st())
    # A tangerine caught in his cap and eaten, from either side.
    for dx in (75, -75):
        put(dx)
        b.tap("f")
        took = wait_js(b, f"{K}.state().stage === 'take'", 2)
        k = st()
        ok &= check(took and not k["blocking"] and k["dir"] == (1 if dx > 0 else -1), f"a tangerine from {'ahead' if dx > 0 else 'behind'}: turned to it, his cap off to catch it", k)
        ok &= check(wait_js(b, f"{K}.state().eating", 4) and wait_js(b, f"{K}.state().stage === 'stroll' && {K}.state().blocking", 9), "he eats it, and on", st())
    # While the cap is off him: on the cap it stops it, on him it only bounces; it is hers again each time.
    ok &= check(rolling(), "the cap rolling, she stopped", st())
    b.eval(f"(k => {{ const t = {S}.loose.throw(k.cap.x + 34, {D10} - 14, -160, -20); }})({K})")
    left = js(b, f"{K}.cap.far * (1 - {K}.roll({K}.cap.t))")
    ok &= check(wait_js(b, f"{K}.state().cap?.state === 'tip'", 0.5) and left > 30 and b.eval(f"{S}.loose.all.length") == 1, "a tangerine on the rolling cap stops it there, and bounces off", (left, st()))
    ok &= check(rolling(), "rolling again", st())
    wait_js(b, f"{K}.state().x > {MID} + 20", 2)
    b.eval(f"(k => {{ {S}.loose.throw(k.people[0].x - 40, {D10} - 24, 260, -20); }})({K})")
    ok &= check(wait_js(b, f"({S}.loose.all[0]?.img.body.velocity.x ?? 0) < -20", 1) and st()["stage"] == "chase", "one on him, after his cap: it bounces back off him, he runs on", st())
    ok &= check(wait_js(b, f"{K}.state().stage === 'stroll'", 7) and b.eval(f"{S}.loose.all.length") == 1, "and it is left for her", b.eval(f"{S}.loose.all.length"))
    # She between him and his cap, standing: he waits a moment, then goes round her, and no bump.
    ok &= check(rolling(), "rolling once more", st())
    wait_js(b, f"{K}.state().cap.x > {K}.state().x + 60", 2)
    b.teleport(round(st()["x"] + 38), D10)
    b.eval(f"{S}.lastMishap = null")
    x = her(b)["x"]
    ok &= check(wait_js(b, f"{K}.state().stage === 'pickup'", 6) and abs(her(b)["x"] - x) < 1 and not b.eval(f"{S}.lastMishap"), "she standing between him and his cap: he waits, then round her to it", (st(), her(b)["x"] - x))
    # A load near him: his back, out of her way.
    put(160)
    b.eval(f"window.__ship.world.carryBox.take('tea')")
    b.key("left", True)
    ok &= check(wait_js(b, f"{K}.state().stage === 'back' && !{K}.state().blocking", 3), "with a load he turns his back and lets her by, no cap", st())
    ok &= check(wait_js(b, f"{S}.player.x < {K}.state().x - 30", 4) and b.eval(f"!!window.__ship.world.carry") and not b.eval(f"{S}.lastMishap"), "and she is past with it")
    b.key("left", False)
    return ok


def scenario_region4__hide(b):
    """Deck 10's girl at hide-and-seek (10AL, the Refinement session, 2026-12-13; src/world/hidegirl.js), behind the atrium
    gallery's last two columns: her braid out, a peek; Bumbusik past her column, she tiptoes along behind her; stopped, she
    crouches; turned round to, a finger to her lips (the shush); at the other column in behind it; and back the same way.
    Her dash: a start, and to the nearer column. A tangerine going by: she looks, it rolls on. Never a hit, never held."""
    S = "window.__ship"
    W = f"{S}.world"
    K = mover("amb_hidegirl_10")
    D10 = floor_y(10)
    st = lambda: b.eval(f"{K}.state()")
    b.open("?reset&play&at=hide10", start=None)
    wait(0.5)
    L, R = b.eval(f"{K}.def.cols")
    k = st()
    ok = check(k["visible"] and k["stage"] in ("hide", "peek") and k["at"] == 0 and k["face"] == 1, "behind the forward column, her face away from her", k)
    ok &= check(b.eval(f"{S}.DEPTH.decor") < k["depth"] < b.eval(f"{S}.DEPTH.decor") + 0.02, "behind the columns, in front of the wall", k["depth"])
    ok &= check(wait_js(b, f"{K}.state().stage === 'peek' && {K}.state().x < {L} - 14", 6), "she peeks round it on Bumbusik's side", st())
    ok &= check(wait_js(b, f"{K}.state().stage === 'hide' && Math.abs({K}.state().x - {L - 10}) < 1", 5), "and back in, her braid out", st())
    # Past her column: along behind her.
    b.key("right", True)
    out = wait_js(b, f"{K}.state().stage === 'follow'", 4)
    ok &= check(out and her(b)["x"] > L + 30, "Bumbusik past the column: she slips out after her", (st(), her(b)["x"]))
    wait_js(b, f"{S}.player.x > {L + 105}", 3)
    b.key("right", False)
    wait(0.9)
    ok &= check(st()["stage"] == "follow" and abs(her(b)["x"] - st()["x"] - 30) < 4, "Bumbusik stopped: she stops 30 px behind her, crouched", (st(), her(b)["x"]))
    # Turned round: a finger to her lips, the shush.
    b.tap("left", 0.05)
    wait(0.3)
    ok &= check(st()["stage"] == "hush", "Bumbusik turned round to her: a finger to her lips", st())
    x = st()["x"]
    wait(0.8)
    ok &= check(st()["stage"] == "hush" and st()["x"] == x, "she stands still", st())
    # Back through her: she keeps behind her, the other way, in behind the forward column.
    b.key("left", True)
    back = wait_js(b, f"{K}.state().stage === 'follow' && {K}.state().face === -1", 4)
    wait_js(b, f"{S}.player.x < {L - 60}", 4)
    b.key("left", False)
    ok &= check(back and not b.eval(f"{S}.lastMishap"), "Bumbusik back through her: behind her the other way, nobody hit", st())
    ok &= check(wait_js(b, f"{K}.state().stage !== 'follow' && {K}.state().at === 0 && Math.abs({K}.state().x - {L}) < 18", 4), "and in behind the forward column", st())
    def comes(x):
        """Bumbusik to x, forward of the forward column, from out of the picture: the girl is at that column then."""
        b.teleport(L - 420, D10)
        wait(0.4)
        b.teleport(x, D10)
        b.eval(f"{S}.lastMishap = null")
        wait(0.1)

    # All the way to the aft column.
    b.key("right", True)
    wait_js(b, f"{S}.player.x > {R - 4}", 6)
    b.key("right", False)
    ok &= check(wait_js(b, f"{K}.state().stage === 'hide' && {K}.state().at === 1", 4), "with her to the aft column, in behind it", st())
    ok &= check(abs(st()["x"] - R) < 12, "hidden there", (st()["x"], R))
    # Her dash, the girl in the open behind her: a start, and to the nearer column.
    b.eval(f"{S}.save.verbs.push('dash'); {S}.save.tangerines = 5")
    comes(L - 90)
    b.key("right", True)
    wait_js(b, f"{K}.state().stage === 'follow' && {K}.state().x > {L + 6}", 4)
    b.tap("d")
    b.key("right", False)
    ok &= check(wait_js(b, f"{K}.state().stage === 'start'", 1), "her dash: a start", st())
    ok &= check(wait_js(b, f"{K}.state().stage === 'scurry'", 2), "and she scurries", st())
    ok &= check(wait_js(b, f"['hide', 'peek'].includes({K}.state().stage)", 3), "to a column", st())
    # Hidden, a dash past her only ducks her in.
    comes(L - 110)
    wait_js(b, f"{K}.state().stage === 'peek'", 8)
    b.key("right", True)
    b.tap("d")
    wait(0.35)
    b.key("right", False)
    ok &= check(st()["stage"] in ("hide", "peek") and st()["at"] == 0 and st()["x"] > L - 12, "hidden, her dash past only ducks her in", st())
    # A tangerine rolling by: she looks after it, and it rolls on.
    comes(L - 95)
    wait(0.3)
    b.eval(f"{S}.save.tangerines = 3; {S}.player.setFlipX(false)")
    n = b.eval(f"{S}.loose.all.length")
    b.tap("f")
    ok &= check(wait_js(b, f"{K}.state().stage === 'look'", 3), "a tangerine going by: she looks down after it", st())
    ok &= check(wait_js(b, f"{K}.state().stage === 'hide'", 5) and b.eval(f"{S}.loose.all.length") == n + 1, "it rolls on, hers to pick up", (st(), b.eval(f"{S}.loose.all.length")))
    ok &= check(not b.eval(f"{S}.lastMishap"), "and nothing of it ever touched her", b.eval(f"{S}.lastMishap"))
    return ok


def scenario_region4__sheet(b):
    """Deck 10's bedmaker shaking out a sheet in her doorway (10F, the Refinement session, 2026-12-12; src/world/bedsheet.js):
    the cabin behind her gone, its door open; under the sheet as it starts to fall she is caught (43): the drape, the ghost
    dragging it off, the word over her going with it, then her checkpoint; never within 1 m of the doorway, nor forward of
    the sheet's tip; across it lying flat she passes; in her dash it is gathered into its bundle and she startles; with the
    tea it is gathered and held, behind her; a tangerine into it is bundled up and tossed into the cabin."""
    S = "window.__ship"
    W = f"{S}.world"
    K = mover("haz_bedsheet_10")
    D10 = floor_y(10)
    DOOR = round(exact_x(163.6))
    st = lambda: b.eval(f"{K}.state_()")
    b.open("?reset&play&at=sheet10")
    wait(0.6)
    ok = check(js(b, f"(q => !!q && q.def.x === {DOOR})({K})") and not js(b, f"!!{W}.rooms.makeup10")
               and js(b, f"{W}.things.some(t => t.id === 'amb_makeup_door')"),
               "the bedmaker in her doorway at 163.6 m, its door open, no cabin behind it", js(b, f"{K}?.def"))

    def round_from(f0):
        """Waits for the loop's frame f0."""
        return wait_js(b, f"{K}.state_().state === 'loop' && {K}.state_().f === {f0}", 6)

    def stands(m, rounds=1.0):
        """She stands at m (metres) through `rounds` of the loop: the mishap, if any."""
        b.wait_for(f"{S}.mode === 'play'", timeout=20)
        round_from(9)                          # (the arch up: the catch is tested at 12, as it starts to fall)
        b.teleport(round(exact_x(m)), D10)
        b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
        end = now() + 2.9 * rounds
        while now() < end:
            wait(0.1)
            if js(b, f"{S}.lastMishap?.id ?? null"):
                break
        return js(b, f"{S}.lastMishap?.id ?? null")

    # Under it as it starts to fall: caught, at the middle place, her hidden sprite under the ghost, then back at a lamp.
    b.eval(f"{S}.reachCheckpoint('cp_hall_10a')")
    hit = stands(161.8)
    ok &= check(hit == "43" and st()["place"] == "136", "under the sheet as it falls: caught (43), at the middle place", (hit, st()))
    x0, xs = her(b)["x"], []
    end = now() + 4
    while now() < end and st()["state"] == "catch":
        xs.append(her(b)["x"]); wait(0.1)
    ok &= check(bool(xs) and min(xs) < x0 - 20, "the word over her goes with the ghost (her hidden sprite under it)", (x0, min(xs or [0])))
    ok &= check(b.wait_for(f"{S}.mode === 'play'", timeout=12) is not False and st()["state"] == "loop", "then her checkpoint; the sheet shaken again", st())
    # Not within 1 m of the doorway, nor forward of the sheet's tip.
    ok &= check(stands(163.0) is None, "within 1 m of the doorway: never caught (she is in front of the held end)")
    ok &= check(stands(159.8) is None, "forward of the sheet's tip: never caught")
    # Across it lying flat: from the frame it lands, a run through.
    b.teleport(round(exact_x(160.0)), D10)
    round_from(15)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
    b.key("right", True)
    hold_until(b, "right", lambda q: q["x"] > exact_x(165.0), timeout=3)
    b.key("right", False)
    ok &= check(not js(b, f"{S}.lastMishap?.id ?? null"), "across it lying flat: through", her(b)["x"])
    # Her dash: the sheet gathered into its bundle, her startle as Bumbusik passes, no hit.
    b.eval(f"{S}.save.verbs.push('dash'); {S}.save.tangerines = 5; {S}.lastMishap = null")
    b.teleport(round(exact_x(158.6)), D10)
    round_from(6)
    b.key("right", True)
    wait(0.1)
    b.tap("d")
    seen, end = set(), now() + 2.5
    while now() < end:
        seen.add(st()["state"]); wait(1 / 30)
    b.key("right", False)
    ok &= check({"gather", "held", "startle"} <= seen and not js(b, f"{S}.lastMishap?.id ?? null"),
                "her dash: the sheet into its bundle, her startle, no hit", seen)
    # With the tea: gathered and held, behind her, no hit.
    b.wait_for(f"{K}.state_().state === 'loop'", timeout=6)
    b.eval(f"{W}.carryBox.start('tea'); {S}.lastMishap = null")
    b.teleport(round(exact_x(157.4)), D10)
    round_from(8)
    b.key("right", True)
    seen, depths, end = set(), set(), now() + 6
    while now() < end and her(b)["x"] < exact_x(166.0):
        k = st(); seen.add(k["state"]); depths.add(k["depth"] < js(b, f"{S}.player.depth")); wait(0.1)
    b.key("right", False)
    ok &= check("held" in seen and "catch" not in seen and depths == {True} and not js(b, f"{S}.lastMishap?.id ?? null"),
                "with the tea: the bundle held, behind her, no hit", (seen, depths))
    b.eval(f"{W}.carryBox.drop()")
    # A tangerine into the sheet while it is out: bundled up, tossed into the cabin.
    b.teleport(round(exact_x(160.0)), D10)
    b.eval(f"{S}.save.tangerines = 3; {S}.player.setFlipX(false)")
    round_from(5)
    b.tap("f")
    ok &= check(wait_js(b, f"{K}.state_().state === 'toss'", 4), "a tangerine into the sheet: bundled up, tossed into the cabin", st())
    return ok


def scenario_region6__buffet(b):
    """The Garden Café's buffet (the user, 2026-12-14, 11AN; src/world/buffet.js): a minute and a half of its six on the move, out of step, nobody through
    anybody, the stalls one to a person; walking they hold her back and she hops them, at a stall she passes in front; a load and her dash go through;
    a tangerine turns one; the four diners' loops."""
    S, K, D11 = "window.__ship", mover("haz_queue"), floor_y(11)
    b.open("?reset&play&at=cafe11&tangerines=infinite", start=None)
    wait(0.8)
    b.teleport(exact_x(171), D11)
    st = lambda: b.eval(f"{K}.state()")
    x0, x1 = b.eval(f"[{K}.def.x0, {K}.def.x1]")
    log = []
    for _ in range(900):
        wait(0.1)
        log.append(st())
    near = [abs(p["x"] - q["x"]) for f in log for i, p in enumerate(f) for q in f[i + 1:] if p["at"] == q["at"] == "walk"]
    ok = check(min(near) >= 44, "no two walkers nearer than about a metre", min(near))
    ok &= check(all(len({p["stall"] for p in f if p["at"] == "stall"}) == sum(p["at"] == "stall" for p in f) for f in log), "never two at one stall")
    share = [sum(f[i]["at"] == "stall" for f in log) / len(log) for i in range(6)]
    ok &= check(all(v > 0.05 for v in share), "each of them stops at stalls", [round(v, 2) for v in share])
    ok &= check(all(any(f[i]["reaching"] for f in log) for i in range(6)), "and reaches at them")
    ok &= check(all(any(f[i]["at"] == "behind" for f in log) and any(f[i]["x"] > x1 - 60 for f in log) for i in range(6)), "and goes the whole way round")
    ok &= check(all(a[i]["x"] <= c[i]["x"] or a[i]["x"] > x1 - 4 for a, c in zip(log, log[1:]) for i in range(6)), "always aft, gone only behind the screen")
    ok &= check(all(p["shown"] or p["x"] in (x0, x1) for f in log for p in f), "out of sight only at a screen's middle")

    def someone(how, lo=0, hi=1e9):
        """Waits for one of them so (`how` a test of their state), their x in [lo, hi]; who."""
        end = now() + 40
        while now() < end:
            for p in st():
                if how(p) and lo < p["x"] < hi:
                    return p
            wait(0.05)
        return None

    # Run into, a walker holds her at his side, no hit.
    p = someone(lambda p: p["blocking"], x0 + 60, x1 - 220)
    b.eval(f"{K}.people.forEach(p => {{ p.stops = []; }}); 1")          # (no stop at a stall meanwhile)
    b.teleport(p["x"] + 60, D11)
    b.hold("left", 1.0)
    # (By whoever is ahead of her: another may have come between meanwhile.)
    s, line = b.state(), [q["x"] for q in st() if q["blocking"]]
    ok &= check(s["mode"] == "play" and any(10 < s["x"] - x < 26 for x in line), "walking, they hold her back: no hit", (s["x"], line))
    b.shot("region6-buffet")
    # At a stall they are passed in front of.
    p = someone(lambda p: p["at"] == "stall", x0 + 150)
    b.eval(f"{K}.people.forEach(p => {{ if (p.id !== '{p['id']}') {K}.hide(p, 60000); else p.left = 6000; }}); 1")
    b.teleport(p["x"] - 70, D11)
    s = hold_until(b, "right", lambda q: q["x"] > p["x"] + 60, timeout=2.5)
    ok &= check(s["x"] > p["x"] + 60 and s["mode"] == "play", "at a stall she runs by in front of them", (s, p))
    # With the cone: the walkers she comes to turn aside and she walks through the line.
    b.open("?reset&play&at=cafe11&tangerines=infinite&did=kid_fed", start=None)
    wait(0.8)
    b.teleport(exact_x(172.4), D11)
    b.eval(f"{S}.world.carryBox.take('canister'); 1")
    asides, end, t0 = set(), now() + 30, now()
    b.key("right", True)
    while now() < end and b.state()["x"] < x1 + 60:
        wait(0.05)
        asides |= {p["id"] for p in st() if p["aside"]}
    b.key("right", False)
    ok &= check(b.state()["x"] >= x1 + 60 and carrying(b) == "canister" and len(asides) >= 1, "with the canister they turn aside and let her by", (round(now() - t0, 1), asides))
    b.eval(f"{S}.world.carryBox.drop(); 1")
    # A tangerine turns the one it reaches; she passes meanwhile.
    b.eval(f"{S}.progress.learn('throw'); 1")
    p = someone(lambda p: p["blocking"], x0 + 220, x1 - 120)
    b.teleport(p["x"] - 70, D11)
    b.eval(f"{S}.player.setFlipX(false); 1")
    wait(0.2)
    b.tap("f")
    ok &= check(wait_js(b, f"{K}.people.some(p => {S}.time.now < (p.turnedUntil ?? 0))", 2), "a tangerine turns the one it reaches")
    # The diners (each moves while she is near: the two by Washie's door, the two at the other end).
    got = {}
    for m, pair in ((165.5, ("amb_diner_boy", "amb_diner_dieter")), (190.5, ("amb_diner_man", "amb_diner_lady"))):
        b.teleport(exact_x(m), D11)
        for _ in range(110):
            wait(0.05)
            for k in pair:
                got.setdefault(k, set()).add(b.eval(f"{mover(k)}.img.frame.name"))
    ok &= check(all(len(v) > 6 for v in got.values()), "the four diners, each at their own loop", {k: len(v) for k, v in got.items()})
    return ok


def scenario_region6__washie(b):
    """Washie by the Garden Café's forward door (plan-the-rest §7g, the user, 2026-12-14; src/world/washie.js): the first meeting with free hands, in from the
    pool deck, from aft, over him in a jump; not with a load nor as she blinks after a respawn; never again held; the duet by stopping and by E, ended by a key; the glass
    door's E is the door's; her dash sung louder; a tangerine washed and back, the count the same; his song over her idles, only after."""
    S, W, K, D11 = "window.__ship", "window.__ship.world", mover("npc_washie"), floor_y(11)
    st = lambda: b.eval(f"{K}.now()")
    flag = lambda: b.eval(f"{W}.progress.has('washie')")
    ALL = "Washie, washie, happy, happy!"
    sung = lambda: b.eval("window.__sfx.counts.washie || 0")        # (how often his song was asked for aloud)
    b.open("?reset&play&at=washie11", start=None)
    he, door = b.eval(f"[{K}.def.x, {S}.bulkheads.find(k => k.id === 'deck-door-11-160').x]")
    M = he / 48 - 10                                        # (his place, m; 161.8)

    def in_by(key="right"):
        """Holding the way, E at the door as she comes to it."""
        if abs(b.state()["x"] - door) < 24 and not b.eval(f"{S}.bulkheads.find(k => k.id === 'deck-door-11-160').open"): b.tap("e")

    def fresh(more="", m=None):
        b.open("?reset&play&at=washie11&tangerines=infinite" + more, start=None)
        wait(0.8)
        if m is not None:
            b.teleport(exact_x(m), D11)
            wait(0.3)

    # His lines as she comes, then the meeting: her held spot, how long, the whole line twice.
    # (From out of his song's reach.)
    fresh(m=154.5)
    b.eval(f"{S}.idleAt = 1e12; 1")
    ok = check(st()["state"] == "sing" and not flag(), "he sings alone", st())
    b.key("right", True)
    said, t0, t1, both = [], None, None, False
    end = now() + 8
    while now() < end:
        wait(1 / 60)
        in_by()
        q, mode = st(), b.eval(f"{S}.mode")
        if q["says"] and q["says"] not in said: said.append(q["says"])
        if mode == "scripted" and t0 is None: t0, x = now(), b.state()["x"]
        both |= q["says"] == ALL and b.eval(f"{S}.alert.visible && {S}.alert.text") == ALL
        if t0 and mode == "play": t1 = now(); break
    b.shot("region6-washie")
    ok &= check(said == ["Washie, washie!", "Happy, happy!", ALL] and both, "his two lines, then the whole line over both their heads", said)
    ok &= check(t1 and t1 - t0 < 4.7 and flag(), "she is held once, 4.4 s and the steps to her spot", (t1 and round(t1 - t0, 2)))
    ok &= check(sung() == 1, "aloud once, the two together (not by himself as she comes in to be met)", sung())
    s = hold_until(b, "right", lambda q: q["x"] > he + 8, timeout=1.5)
    ok &= check(s["x"] > he + 8 and s["mode"] == "play", "and runs on in front of him", s)
    b.key("right", False)
    # His lines go on over and over while she is near, and stop as she goes.
    b.teleport(he + 150, D11)
    turns, was, end = [], None, now() + 8
    while now() < end:
        wait(0.05)
        q = st()["says"]
        if q and q != was: turns.append(q)
        was = q
    ok &= check(len(turns) >= 6 and turns[:4] in (["Washie, washie!", "Happy, happy!"] * 2, ["Happy, happy!", "Washie, washie!"] * 2), "his two lines, over and over", turns)
    ok &= check(sung() == 1, "only the bubbles while she stays near", sung())
    b.teleport(he + 420, D11)
    wait(1.5)
    ok &= check(st()["says"] is None, "and silent once she is gone", st())
    b.teleport(he + 200, D11)
    wait(6)
    ok &= check(sung() == 2, "aloud once as she comes near again", sung())
    b.teleport(he + 420, D11)
    wait(0.5)
    # Behind the pool deck's shut door he is not heard; as it opens he sings.
    b.eval(f"{S}.setBulkheadOpen({S}.bulkheads.find(k => k.id === 'deck-door-11-160'), false); 1")
    b.teleport(door - 60, D11)
    wait(3)
    n = sung()
    b.eval(f"{S}.setBulkheadOpen({S}.bulkheads.find(k => k.id === 'deck-door-11-160'), true); 1")
    wait(0.2)
    ok &= check((n, sung()) == (2, 3), "not behind the shut door: as it opens", (n, sung()))
    b.eval(f"{S}.setBulkheadOpen({S}.bulkheads.find(k => k.id === 'deck-door-11-160'), false); 1")
    # The pool deck's door by her: E opens the door, not the duet.
    b.teleport(door + 20, D11)
    wait(1.4)
    ok &= check(st()["state"] == "sing", "standing at the door starts no duet", st())
    b.tap("e")
    wait(0.5)
    ok &= check(st()["state"] == "sing" and b.eval(f"{S}.bulkheads.find(k => k.id === 'deck-door-11-160').open"), "E there opens the door", st())
    ok &= check(b.eval(f"{S}.bulkheads.find(k => k.id === 'deck-door-11-160').swing") == -1, "away from him, out onto the deck")
    # A second coming does not hold her; stopping by him is the duet again, a key ends it; E too.
    b.teleport(he + 150, D11)
    wait(0.5)
    s = hold_until(b, "left", lambda q: q["x"] < he + 12 or q["mode"] != "play", timeout=4)
    ok &= check(s["mode"] == "play", "the second time he does not hold her", s)
    n = sung()
    ok &= check(wait_js(b, f"{K}.now().state === 'duet'", 2.5), "she stops beside him: the duet again", st())
    ok &= check(sung() == n + 1, "aloud", (n, sung()))
    wait(0.4)
    b.hold("left", 0.2)
    ok &= check(b.eval(f"{S}.mode") == "play" and st()["state"] == "sing" and b.eval(f"{K}.voice === null"), "any key ends it, and the song", st())
    b.teleport(he - 45, D11)
    wait(0.3)
    b.tap("e")
    wait(0.1)
    ok &= check(st()["state"] == "duet", "E beside him: the duet", st())
    b.wait_for(f"{S}.mode === 'play'", timeout=5)
    # A tangerine thrown to him, washed and back: one fewer, then the same again.
    b.eval(f"{S}.progress.learn('throw'); {S}.idleAt = 1e12; 1")
    b.teleport(he + 110, D11)
    b.eval(f"{S}.player.setFlipX(true); 1")
    wait(0.5)
    n = b.eval(f"{S}.save.tangerines")
    b.tap("f")
    ok &= check(wait_js(b, f"{K}.now().state === 'wash'", 2), "a tangerine thrown to him: he washes it", st())
    wait(0.6)
    b.shot("region6-washie-wash")
    ok &= check(wait_js(b, f"{S}.save.tangerines === {n + 1}", 4) and wait_js(b, f"{K}.now().state === 'sing'", 2), "and tosses it back (here they never run out: one more)", (n, b.eval(f"{S}.save.tangerines")))
    # Her dash by him: he sings it louder.
    b.eval(f"{S}.progress.learn('dash'); {S}.save.verbs.includes('dash') || {S}.save.verbs.push('dash'); 1")
    b.teleport(he + 130, D11)
    wait(0.8)
    b.key("left", True)
    wait(0.2)
    b.tap("d")
    ok &= check(wait_js(b, f"{K}.now().state === 'loud' && {K}.now().says === '{ALL}'", 1) and b.eval(f"{S}.mode") == "play", "her dash: the whole line at once, and nobody held", st())
    b.key("left", False)

    # From aft (by the lifts, through the buffet): at his spot all the same, forward of him, she turned to him.
    fresh(m=M + 5)
    b.key("left", True)
    end = now() + 8
    while now() < end and not st()["state"] == "scene":
        wait(0.1)
    b.key("left", False)
    at = [b.state()["x"]]
    wait(1.3)
    ok &= check(st()["state"] == "scene" and abs(b.state()["x"] - (he - 50)) < 2 and not b.eval(f"{S}.player.flipX"), "from aft: to the same spot, facing him", (at, b.state()["x"]))
    b.wait_for(f"{S}.mode === 'play'", timeout=5)
    # Over his line in a jump: taken as she lands.
    fresh(m=M + 2.87)
    b.key("left", True)
    wait(0.12)
    b.key("space", True)
    wait(0.3)
    b.key("space", False)
    ok &= check(wait_js(b, f"{K}.now().state === 'scene'", 2), "a jump by him: taken as she lands", (b.state()["x"], st()))
    b.key("left", False)
    b.wait_for(f"{S}.mode === 'play'", timeout=6)
    # With the canister: no scene, no hold, her pace the same.
    fresh()
    b.eval(f"{W}.carryBox.take('canister'); 1")
    b.teleport(he + 170, D11)
    wait(0.4)
    t0 = now()
    s = hold_until(b, "left", lambda q: q["x"] < he - 16, timeout=6)
    ok &= check(s["mode"] == "play" and not flag() and carrying(b) == "canister", "her hands full: no scene", (round(now() - t0, 2), s))
    # Blinking after a respawn beside him: not until the blink is over.
    fresh()
    b.eval(f"{S}.reachCheckpoint('cp_garden'); {S}.spawnAt({{x: {he - 56}, y: {D11}, route: 'inside'}}); {S}.safeUntil = {S}.time.now + 1500; 1")
    wait(0.8)
    was = st()["state"]
    ok &= check(was == "sing" and wait_js(b, f"{K}.now().state === 'scene'", 2), "not while she blinks after a respawn; then", (was, st()))
    b.wait_for(f"{S}.mode === 'play'", timeout=5)
    # His song over her idles: only after him.
    hum = "\u266a washie, washie\u2026"
    b.teleport(he + 440, D11)
    wait(0.3)
    heard = b.eval(f"(() => {{ const s = {S}, said = []; const say = s.world.say.bind(s.world); s.world.say = t => said.push(t); const r = Math.random; Math.random = () => 0.1;"
                   f"const one = on => {{ s.idle = null; s.idleAt = 0; s.lastIdle = null; if (!on) s.save.flags = s.save.flags.filter(f => f !== 'washie'); s.standStill(s.time.now + 1e6, 0); s.idle = null; }};"
                   f"one(true); const a = said.length; one(false); Math.random = r; s.world.say = say; return [a, said.length - a, said[0]]; }})()")
    ok &= check(heard == [1, 0, hum], "his song over her idles once she has met him, never before", heard)
    return ok


def scenario_region6__waitress(b):
    """The Sports Bar's waitress (the user, 2026-12-15, 11BY, 11CG, 11CM; src/world/barwaitress.js): the bar closed, mugs from the crate to the counter, her hands
    empty back, passable at both; walking she bounces Bumbusik, a hop clears her; dashed at she looks back, the mugs wobbling, from behind the mugs alone; a
    tangerine stopped and passed back; a cone gets by. The bar open: behind the counter, no one on the floor."""
    S, D11 = "window.__ship", floor_y(11)
    K = mover("haz_barwaitress_11")
    st = lambda: b.eval(f"{K}.state()")
    hit = lambda: b.eval(f"!!{S}.lastMishap")

    def at(m, q="", settle=1.2):
        b.open("?reset&play&at=bar11&did=bb1,bb5&tangerines=infinite" + q, start=None)
        wait(0.6)
        b.teleport(exact_x(m), D11)
        wait(settle)

    def walking(mugs, a, z):
        return wait_js(b, f"(() => {{ const k = {K}.state(); return k.stage === 'walk' && !k.act && k.mugs === {'true' if mugs else 'false'} && k.x > {exact_x(a)} && k.x < {exact_x(z)}; }})()", 28)

    at(202.8)
    seen = set()
    ok, way = True, {}
    for _ in range(30 * 16):
        wait(1 / 30)
        s = st()
        seen.add((s["stage"], s["mugs"]))
        ok &= s["blocking"] == (s["stage"] == "walk")
        if s["stage"] == "walk":
            way[s["mugs"]] = s["dir"]
    ok = check(ok and seen == {("walk", True), ("walk", False), ("hands", True), ("hands", False)} and way == {True: -1, False: 1} and not hit(),
               "her round: mugs to the counter, empty hands back, in the way only walking", (sorted(seen), way))
    for mugs in (True, False):
        for front in (True, False):
            at(202.8)
            ok &= walking(mugs, 204.9, 206.3)
            s = st()
            side = s["dir"] if front else -s["dir"]
            b.teleport(s["x"] + side * 62, D11)
            go = "left" if side > 0 else "right"
            b.key(go, True)
            wait(0.1)
            b.tap("d")
            acts = set()
            for _ in range(40):
                wait(1 / 30)
                s = st()
                if s["act"]:
                    acts.add(s["act"]["kind"])
            b.key(go, False)
            want = {"look"} if front else {"wobble"} if mugs else set()
            ok &= check(acts == want and not hit(), f"dashed {'at' if front else 'from behind'}, {'the mugs' if mugs else 'her hands empty'}: {want or 'on she walks'}", acts)
    at(203.0)
    walking(True, 205.5, 206.6)
    b.key("right", True)
    ok &= check(wait_js(b, f"{S}.lastMishap?.what === 'passenger'", 4) and st()["struck"], "run into: the bounce, and she stands", st())
    b.key("right", False)
    at(203.0)
    walking(True, 205.5, 206.4)
    b.key("right", True)
    wait_js(b, f"{K}.state().x - {S}.player.x < 56", 4)
    b.key("space", True)
    wait(0.45)
    b.key("space", False)
    wait(0.5)
    b.key("right", False)
    ok &= check(b.state()["x"] > st()["x"] and not hit(), "a hop clears her", (b.state()["x"], st()["x"]))
    for mugs, m in ((True, 203.4), (False, 208.6)):
        at(m)
        walking(mugs, 205.3, 206.4)
        if not mugs:
            b.tap("left")
        n = b.eval(f"{S}.loose.all.length")
        b.tap("f")
        got = wait_js(b, f"{K}.state().act?.kind === 'kick' && {K}.state().act.k >= 6", 4)
        s = st()
        ok &= check(got and s["act"]["ball"] and abs(abs(s["act"]["ball"][0] - s["x"]) - (10 if mugs else 12)) <= 1 and not s["blocking"], "a tangerine: under her foot, she out of the way", s)
        if mugs:
            b.shot("region6-waitress-kick")
        ok &= check(wait_js(b, f"!{K}.state().act?.ball && ({S}.loose.all.length > {n} || {S}.save.tangerines > 0)", 3), "and passed back", b.eval(f"{S}.loose.all.length"))
    at(209.0)
    b.eval(f"{S}.world.carryBox.take('cone')")
    hold_until(b, "left", lambda s: s["x"] < exact_x(202.8), 6)
    ok &= check(carrying(b) == "cone" and not hit() and b.state()["x"] < exact_x(203.2), "the kid's cone gets by her", carrying(b))
    at(203.2, "&regions=1,2,3,4,5,6,7,8")
    bar = b.eval(f"{mover('sportsbar')}.state()")
    ok &= check(not st()["visible"] and bar["open"] and bar["waitress"] is not False, "the bar open: she is behind the counter", (st()["visible"], bar))
    b.hold("right", 1.6)
    ok &= check(b.state()["x"] > exact_x(206.5) and not hit(), "and no one in the way", b.state()["x"])
    b.shot("region6-waitress-open")
    return ok


def scenario_region6__hatpair(b):
    """The couple at the Great Outdoors' last table and the sun hat (the user, 2026-12-15: 11DH; src/world/hatpair.js): the whole round, her chair back with her and in
    again, the hat on him and back; passed in front either way and in a jump, at every stage of it; neither the dash nor a tangerine does anything to them."""
    S, D11, X = "window.__ship", floor_y(11), exact_x(241)
    K = mover("amb_hat_pair")
    st = lambda: b.eval(f"{K}.state()")
    hit = lambda: b.eval(f"!!{S}.lastMishap")
    her = lambda: b.state()["x"]
    b.open("?reset&play&at=hatpair11&did=bb1,bb5&tangerines=infinite", start=None)
    steps = b.eval(f"{K}.meta.steps")
    total = sum(s[2] for s in steps) / 1000
    ok = check(20 < total < 25 and abs(her() - exact_x(238.6)) < 4, "the start place, and a round's length", (her(), total))
    old = b.eval(f"{S}.worldLayer.list.filter(o => /^(sundae|iced-coffee|lemonade|parasol-w|parasol-bg)/.test(o.frame?.name ?? '') && Math.abs(o.x - {X}) < 60 && Math.abs(o.y - {D11}) < 60).length")
    tall = b.eval(f"{S}.worldLayer.list.filter(o => /^parasol-tall/.test(o.frame?.name ?? '') && Math.abs(o.x - {X}) < 4).length")
    people = b.eval(f"{S}.world.people.list.filter(p => /^amb_go_h/.test(p.id)).length")
    ok &= check(old == 0 and tall == 1 and people == 0, "the taller umbrella, a bare table, the old pair gone", (old, tall, people))
    seen, chair, body = set(), set(), set()
    for _ in range(int((total + 1) * 30)):
        wait(1 / 30)
        s = st()
        seen.add(s["step"])
        chair.add(s["chair"])
        body.add(s["body"])
        ok &= s["chair"] == steps[s["step"]][1] and s["frame"] == steps[s["step"]][0]
    ok = check(ok and len(seen) == len(steps) and len(body) == 16, "the whole round and his breathing", (len(seen), len(steps), len(body)))
    ok &= check(min(chair) == -8 and max(chair) == 0, "her chair back with her and in again", sorted(chair))
    # Past them both ways, in a jump, in the dash: at a different moment of the round each time.
    for what, side, go in (("walking", -1, "right"), ("walking", 1, "left"), ("jumping", -1, "right"), ("dashing", -1, "right"), ("dashing", 1, "left")):
        b.teleport(X + side * 90, D11)
        wait(2.1)
        b.key(go, True)
        wait(0.1)
        before = st()["step"]
        if what == "jumping":
            b.tap("space")
        if what == "dashing":
            b.tap("d")
        wait(1.0)
        b.key(go, False)
        n = (st()["step"] - before) % len(steps)
        ok &= check((her() - X) * side < -20 and not hit() and n <= 14, f"{what} past to the {go}: nothing stops her, their round goes on", (her() - X, hit(), n))
    b.teleport(X - 80, D11)
    wait(0.5)
    b.hold("right", 0.05)
    b.tap("f")
    wait(0.2)
    n = b.eval(f"{S}.loose.all.length") if b.eval(f"!!{S}.loose.all") else 1
    wait(1.5)
    ok &= check(n == 1 and not hit(), "a tangerine thrown at them goes on its way", n)
    return ok


def scenario_region6__reader(b):
    """The Great Outdoors' reader (the user, 2026-12-15: 11CS, 11CV, 11CZ with a cover; src/world/reader11.js): reading, her tablet shut and laid down, up with her
    chair pushed back, stretching, down again; passable sitting, the bounce up, a hop clears her; a dash past her reading is looked after either way, at her
    stretching drops her into her chair; a tangerine in the air she catches up and eats, reading or on the floor she lets it be; a load keeps her down; she does not
    get up into Bumbusik."""
    S, D11, X = "window.__ship", floor_y(11), exact_x(236.5)
    K = mover("haz_reader_11")
    st = lambda: b.eval(f"{K}.state()")
    hit = lambda: b.eval(f"!!{S}.lastMishap")
    her = lambda: b.state()["x"]
    wash = lambda: round(b.eval(f"{K}.people[0].washK ?? 0"), 2)

    def at(dx, settle=0.4):
        b.open("?reset&play&at=reader11&did=bb1,bb5&tangerines=infinite", start=None)
        b.teleport(X + dx, D11)
        wait(settle)

    def stage(what, more="true", secs=14):
        return wait_js(b, f"(k => k.stage === '{what}' && {more})({K}.state())", secs)

    at(-110)
    seen, ok = {}, True
    stage("read")
    for _ in range(30 * 12):
        wait(1 / 30)
        s = st()
        e = seen.setdefault(s["stage"], {"way": set(), "chair": set(), "wash": set()})
        e["way"].add(s["blocking"])
        e["chair"].add(s["chair"])
        e["wash"].add(wash())
        ok &= s["blocking"] == (s["stage"] in ("rise", "up", "sit") and s["at"] >= 22)
    ok = check(ok and set(seen) == {"read", "shut", "rise", "up", "sit"} and not hit(), "her round, in the way only off her chair", {k: v["way"] for k, v in seen.items()})
    ok &= check(seen["read"]["chair"] == {0} and seen["up"]["chair"] == {-17} and 0 in seen["sit"]["chair"], "her chair goes back with her and in again", {k: v["chair"] for k, v in seen.items()})
    ok &= check(seen["shut"]["wash"] == {0.12} and 0 in seen["up"]["wash"], "washed 12% sitting, in her colours up", {k: v["wash"] for k, v in seen.items()})
    for side, go in ((-1, "right"), (1, "left")):
        at(side * 90)
        stage("read")
        b.hold(go, 1.1)
        ok &= check((her() - X) * side < -20 and not hit(), f"passed sitting, to the {go}", her() - X)
        at(side * 90)
        stage("up")
        b.key(go, True)
        ok &= check(wait_js(b, f"{S}.lastMishap?.what === 'passenger'", 2) and st()["struck"], f"run into up, to the {go}: the bounce, and she stands", st())
        b.key(go, False)
        at(side * 140)
        stage("read")
        b.key(go, True)
        wait_js(b, f"Math.abs({S}.player.x - {X}) < 75", 3)
        b.tap("d")
        ok &= check(stage("look", f"k.clip === '{'look' if side < 0 else 'lookback'}'", 1) and not hit(), f"dashed past reading, to the {go}: looked after", st())
        b.key(go, False)
        ok &= check(stage("read", "true", 3), "and she reads on", st())
        at(side * 140)
        stage("up")
        b.key(go, True)
        wait_js(b, f"Math.abs({S}.player.x - {X}) < 75", 3)
        b.tap("d")
        ok &= check(stage("drop", "!k.blocking", 1) and not hit(), f"at her stretch, to the {go}: she drops into her chair", st())
        b.key(go, False)
        ok &= check(stage("read", "k.chair === 0", 6), "and back to her tablet", st())
    at(-120)
    stage("up", "k.at >= 28")
    b.key("right", True)
    wait_js(b, f"{X} - {S}.player.x < 62", 3)
    b.key("space", True)
    wait(0.4)
    b.key("space", False)
    wait(0.5)
    b.key("right", False)
    ok &= check(her() > X + 10 and not hit(), "a hop clears her", her() - X)
    at(-82)
    stage("read")
    b.tap("f")
    wait(1)
    ok &= check(not st()["eating"] and not st()["fruit"] and b.eval(f"{S}.loose.all.length") == 1, "a tangerine at her reading: by her", st())
    for side, lob in ((-1, False), (1, False), (-1, True)):
        at(side * (150 if lob else 82))
        if side > 0:
            b.tap("left")
        stage("up", "k.clip === 'tab'")
        if lob:
            b.key("up", True)
        b.tap("f")
        if lob:
            b.key("up", False)
        got = stage("eat", "k.eating && !k.blocking && k.fruit", 3)
        kinds = set()
        for _ in range(30 * 6):
            wait(1 / 30)
            f = st()["fruit"]
            if f:
                kinds.add(f[2])
        ok &= check(got and kinds == {"tangerine", "tangerine-bit1", "tangerine-bit2"} and not st()["fruit"] and not hit(), f"caught {'from a lob' if lob else 'from a throw'}, eaten in three bites", kinds)
        if lob:
            b.shot("region6-reader-fed")
    ok &= check(stage("read", "k.chair === 0 && !k.eating", 6), "then she reads on", st())
    at(150)
    stage("up")
    b.eval(f"{S}.world.carryBox.take('cone')")
    hold_until(b, "left", lambda s: s["x"] < X - 60, 4)
    ok &= check(carrying(b) == "cone" and not hit() and her() < X - 50, "a cone gets by: she sits down for it", (carrying(b), st()))
    at(0)
    end = now() + 8
    stages = set()
    while now() < end:
        stages.add(st()["stage"])
        wait(0.1)
    ok &= check(stages <= {"read", "shut"} and stages == {"read"} and not hit(), "Bumbusik standing at her chair: she stays sitting", stages)
    return ok


def scenario_region6__carpenter(b):
    """The carpenter on the midship stairs, deck 11 up to deck 12 (the user, 2026-12-14, 11AI; src/world/carpenter.js): his whole round on the
    stairs, the hole behind the panel, the rope's WALL REPAIR; she is kept down; neither her dash nor a tangerine is anything to him, nor he
    to it; after the horn he is gone with the hole, and the stairs go up."""
    S, K, D11 = "window.__ship", mover("blk_carpenter"), floor_y(11)
    st = lambda: b.eval(f"{K}.state()")
    b.open("?reset&play&at=carpenter11&tangerines=infinite", start=None)
    wait(0.8)
    ok = check(st()["on"] and st()["hole"], "he is on the stairs, the hole behind his panel", st())
    # The panel in the middle of the hall's last panel of cloth, and of that cloth; the picture that hangs there down (the user's K1, 2026-12-17).
    art = f"{S}.world.hallArt['midship-11-4']"
    at = js(b, f"(m => [m.hole[0] - {exact_x(102)}, m.hole[0] + 32 - {exact_x(102)}, {S}.cache.json.get('halls').panels[4]])({K}.meta)")
    tint = js(b, f"(o => {{ const c = document.createElement('canvas'), f = o.frame; c.width = 80; c.height = 96; const g = c.getContext('2d'); g.drawImage(f.source.image, f.cutX, f.cutY, 80, 96, 0, 0, 80, 96); return [...g.getImageData(52, 36, 1, 1).data]; }})({K}.panel)")
    ok &= check(at[0] - at[2][0] == at[2][0] + at[2][1] - at[1] and tint[0] - tint[2] < 70, "the panel of the hall's own cloth, in the middle of it", (at, tint))
    ok &= check(not b.eval(f"{art}.visible"), "the picture there is down while he works")
    steps, seen, end = b.eval(f"{K}.meta.steps.length"), set(), now() + 7
    while now() < end:
        wait(1 / 30)
        seen.add(st()["step"])
    ok &= check(len(seen) == steps, "his whole round in 6.2 s", (len(seen), steps))
    s = climb(b, "stairs-midship-11-12", 0.6)
    ok &= check(s["y"] == D11 and "WALL REPAIR" in blocked(b), "she is kept down: wall repair", (s, blocked(b)))
    wait(1)

    # A lob up past him, with him there and without: the same way, px for px.
    def lob():
        # (Her run to the left over before she is set down: a throw takes her speed with it.)
        b.teleport(exact_x(109), D11)
        b.hold("left", 0.1)
        wait(0.6)
        b.eval(f"{S}.player.x = {exact_x(108.6)}; {S}.player.body.reset({exact_x(108.6)}, {S}.player.y); 1")
        wait(0.2)
        b.eval(f"{S}.loose.all.slice().forEach(t => {S}.loose.claim(t).destroy()); 1")
        b.key("up", True)
        b.tap("f")
        b.key("up", False)
        way = []
        for _ in range(80):
            wait(1 / 60)
            way.append(b.eval(f"(t => t ? [Math.round(t.img.x), Math.round(t.img.y)] : null)({S}.loose.all.at(-1))"))
        return [q for q in way if q]
    one = lob()
    b.eval(f"window.__him = {K}; {S}.world.movers = {S}.world.movers.filter(m => m !== window.__him)")
    two = lob()
    # (From its first moment out of her hand, which is seen a frame sooner or later.)
    apart = min(max(abs(p[0] - q[0]) + abs(p[1] - q[1]) for p, q in zip(one[a:a + 60], two[c:c + 60])) for a in range(3) for c in range(3))
    ok &= check(min(q[0] for q in one) < exact_x(105) and apart <= 2, "a tangerine flies by him as if he were not there", (apart, one[::12]))
    b.open("?reset&play&at=carpenter11&did=horn", start=None)
    wait(0.8)
    ok &= check(not st()["on"] and not st()["hole"], "after the horn: nobody there, the wall whole", st())
    ok &= check(b.eval(f"{S}.world.hallArt['midship-11-4'].visible"), "and the picture hung there again")
    s = climb(b, "stairs-midship-11-12", 4)
    ok &= check(s["y"] == floor_y(12), "and the stairs go up to deck 12", s)
    return ok


def scenario_region4__sofa(b):
    """The sofa stuck on the midship stairs, deck 10 up to the pool deck (the user, 2026-12-13, 10X to 10AD; src/world/sofa.js): the
    two men's round, the sofa rocking with the heaves, no rope and no sign; she at the foot and up: a shrug, no way up; gone
    once region 6 is hers, the stairs open."""
    S = "window.__ship"
    K = mover("blk_sofa")
    D10 = floor_y(10)
    b.open("?reset&play&at=sofa10&did=bb1", start=None)
    wait(0.8)
    st = lambda: b.eval(f"{K}.state()")
    ok = check(st()["on"], "the sofa and its two men are on the stairs", st())
    seen, rock, end = set(), 0, now() + 7
    while now() < end:
        wait(1 / 30)
        s = st()
        seen.add((s["young"], s["old"]))
        rock = max(rock, s["rock"])
    ok &= check({y for y, _ in seen} == {"heave", "wipe"} and {o for _, o in seen} == {"raise", "scratch", "point"}, "their round: heaves, a wipe; scratching, pointing", sorted(seen))
    ok &= check(("wipe", "point") in seen and rock == 2, "he listens while the old hand points; the sofa rocks 2 px", rock)
    ropes = b.eval(f"{S}.progress.blockDrawings.filter(d => d.id === 'sofa').length")
    ok &= check(ropes == 0, "no rope, no sign", ropes)
    hold_until(b, "left", lambda s: s["x"] <= 5446, 5)
    wait(0.2)
    b.eval(f"{S}.lastBlocked = null")
    b.key("up", True)
    wait(0.15)
    b.key("up", False)
    q = b.eval(f"{S}.lastBlocked")
    ok &= check(bool(q) and q["shrug"] and q["text"] == "" and b.eval(f"{S}.mode") == "play", "up at their foot: a shrug alone, no way up", q)
    said = b.eval(f"!!{S}.alert?.visible")
    ok &= check(not said, "no padlock over her", said)
    wait(1.2)
    # Her dash beside them: the cry reaches every mover, and it is nothing to them.
    b.eval(f"{S}.save.verbs.push('dash'); {S}.save.tangerines = 3; 1")
    b.tap("d")
    wait(1.2)
    ok &= check(b.eval(f"{S}.save.tangerines") == 2 and st()["on"], "her dash beside them: nothing to them, the round goes on", b.eval(f"{S}.save.tangerines"))
    b.teleport(5440, D10)
    wait(0.5)
    b.eval(f"{S}.save.regions.push(6); {S}.world.refresh(); {S}.progress.refresh(); 1")
    wait(0.3)
    left = b.eval(f"{K}.items.filter(i => i.visible).length + {K}.items.filter(i => {S}.highlight.rest.get(i)?.over.visible).length")
    ok &= check(not st()["on"] and left == 0, "region 6 hers: gone, their wash with them", left)
    b.key("up", True)
    wait(0.5)
    b.key("up", False)
    ok &= check(b.eval(f"{S}.mode") == "stairs" or her(b)["y"] < D10, "and the stairs are open", (b.eval(f"{S}.mode"), her(b)["y"]))
    return ok


def scenario_region4__towelart(b):
    """Deck 10's aft end: the linen cart and the towel animals she folds at it (the plan's row S, the user, 2026-12-13, 10T to
    10W; src/world/towelart.js): E, her back to us folding, round with the animal in her hands, to the last cabin's door, a hand
    takes it in, a heart; the seven in order and round again; a secret, its chime with the first heart, once; a tangerine tossed
    back to her each time, counted as found; one animal until her next respawn; nothing with a load in her hands."""
    S = "window.__ship"
    F = f"{S}.world.story"
    b.open("?reset&play&at=towels10&did=bb1", start=None)
    wait(0.8)
    cart = b.eval(f"(() => {{ const c = {S}.world.things.find(t => t.id === 'towelcart_10'); return c && {{ x: c.x }}; }})()")
    ok = check(bool(cart), "the linen cart is there", cart and cart.get("x"))
    chimes = lambda: b.eval("window.__sfx.counts.secret || 0")
    c0 = chimes()
    b.eval(f"window.__hearts = 0; const st = {F}, was = st.heart; st.heart = function (...a) {{ window.__hearts++; return was.apply(this, a); }}; 1")

    def fold():
        """She walks to the cart by the keys, E; what was seen of it until she is hers again and the door is shut."""
        hold_until(b, "right", lambda s: s["x"] >= round(exact_x(241.05)) - 14, 4)
        wait(0.2)
        b.tap("e")
        seen, back, face, end = [], False, None, now() + 9
        while now() < end:
            wait(1 / 30)
            q = b.eval(f"(() => {{ const q = {F}.folding; return q && {{ stage: q.stage, animal: q.animal, img: !!q.img?.scene }}; }})()")
            if not q:
                if b.eval(f"{S}.mode === 'play'"):
                    break
                continue
            if not seen or seen[-1][1] != q["stage"]:
                seen.append((q["animal"], q["stage"]))
            if q["stage"] == "fold":
                back = back or (b.eval(f"{S}.player.anims.currentAnim?.key") == "her-towel-fold" and not q["img"])
            if q["stage"] == "show":
                face = b.eval(f"{S}.player.flipX")
        return seen, back, face

    names = b.eval("import('./src/config.js').then(c => { window.__towels = Object.keys(c.TOWELS.animals); }), 1") and (wait(0.3) or b.eval("window.__towels"))
    got = []
    found = lambda: b.eval(f"{F}.foundRows()[0]")
    used = f"(c => c.used && c.items[0].visible)({S}.world.things.find(t => t.id === 'towelcart_10'))"
    t0, f0 = b.state()["tangerines"], found()
    for n in range(8):
        seen, back, face = fold()
        got.append(seen[0][0] if seen else None)
        if n == 0:
            wait(1)
            if hint_up(b):                      # (her first tangerine: the throw's plate)
                b.tap("escape"); wait(0.5)
            ok &= check(b.state()["tangerines"] == t0 + 1 and found()[1] == f0[1] + 1 and found()[2] is None,
                        "a tangerine back, counted as found, of no number", (b.state()["tangerines"], found()))
            wait(0.5)
            ok &= check(fold()[0] == [] and b.eval(used), "a second E: nothing until her next respawn, the cart still there", b.eval(used))
            ok &= check(b.eval(f"{S}.highlight.state()") in (None, []) , "and no pulse at it", b.eval(f"{S}.highlight.state()"))
        b.eval(f"{S}.world.respawned()")
        if n == 0:
            ok &= check([s for _, s in seen if s != "step"] == ["fold", "show", "walk", "give"], "she folds, shows it, walks to the door, gives it", seen)
            ok &= check(back, "folding with her back to us, the animal not seen", back)
            ok &= check(face is True, "then turned to the door with it", face)
            ok &= check("sec_towelart" in save_list(b, "seen") and chimes() == c0 + 1, "a secret: the chime with the first heart, recorded",
                        (save_list(b, "seen"), chimes() - c0))
    ok &= check(got == names + names[:1], "the seven in their order, then the first again", got)
    ok &= check(b.eval("window.__hearts") == 8 and b.state()["tangerines"] == t0 + 8, "a heart and a tangerine each time",
                (b.eval("window.__hearts"), b.state()["tangerines"]))
    ok &= check(chimes() == c0 + 1, "after the first, no chime", chimes() - c0)
    b.eval(f"{S}.world.carryBox.take('lunch')")
    hold_until(b, "right", lambda s: s["x"] >= round(exact_x(241.05)) - 14, 4)
    wait(0.2)
    b.tap("e")
    wait(0.3)
    ok &= check(not b.eval(f"!!{F}.folding") and b.eval(f"{S}.mode === 'play'"), "nothing with a load in her hands", b.eval(f"{S}.mode"))
    return ok


def scenario_region4__goggles(b):
    """Deck 10 aft's two brothers in swim goggles (row 66, the Refinement session, 2026-12-12; src/world/goggles.js): they take
    turns between their doors at 227.6 and 231.6 m (armbands A to B, snorkel B to A, armbands B to A, snorkel A to B), one
    out at a time, each door ajar as one comes out or goes in, the next out 0.5 s after the last is in; run into, the kids'
    tag (27); her dash: through him, he startles (1 px lower), no hit; a tangerine lying on his way, or thrown and reaching him,
    he scoops up on the run and takes in, gone."""
    S = "window.__ship"
    K = mover("haz_goggles_10")
    D10 = floor_y(10)
    A, B = round(exact_x(227.6)), round(exact_x(231.6))
    st = lambda: b.eval(f"{K}.state()")
    b.open("?reset&play&at=goggles10")
    wait(0.6)
    b.eval(f"{S}.reachCheckpoint('cp_hall_10a')")
    ok = check(st() is not None, "the two kids are there", st())
    # Their round, watched from forward of it: whose leg, which way, one out at a time, the gap from one in to the next out.
    legs, both, inAt, gaps, doors, end = [], False, None, [], set(), now() + 16
    while now() < end and len(legs) < 6:
        wait(1 / 30)
        k = st()
        both = both or all(k["visible"])
        if k["stage"] == "in" and inAt is None:
            inAt = now()
        if k["stage"] == "run" and (not legs or legs[-1][0] != k["leg"]):
            legs.append((k["leg"], k["who"], k["from"], k["to"]))
            if inAt is not None:
                gaps.append(round(now() - inAt, 2))
                inAt = None
        if k["stage"] == "turn":
            doors.add((k["to"], k["to"] in k["ajar"]))
    order = [(w, f, t) for _, w, f, t in legs[:4]]
    first = [i for i in range(4) if order[i:] + order[:i] == [("goggles_arm", A, B), ("goggles_sno", B, A), ("goggles_arm", B, A), ("goggles_sno", A, B)]]
    ok &= check(len(order) == 4 and len(first) == 1, "their round: armbands A to B, snorkel B to A, armbands B to A, snorkel A to B", order)
    ok &= check(not both, "one out at a time", both)
    ok &= check(gaps and all(0.4 <= g <= 0.65 for g in gaps), "the next one out 0.5 s after the last is in", gaps)
    ok &= check(doors and all(on for _, on in doors), "his door ajar as he goes in", sorted(doors))

    def ahead_of(gap):
        """She is `gap` px ahead of the one running, on his way."""
        b.wait_for(f"{K}.state().stage === 'run' && Math.abs({K}.state().x - {K}.state().from) < 20", timeout=10)
        k = st()
        b.teleport(round(k["x"] + k["dir"] * gap), D10)
        b.eval(f"{S}.player.setFlipX({str(k['dir'] > 0).lower()}); {S}.lastMishap = null; {S}.safeUntil = 0")
        return k

    # Run into her standing: the kids' tag (27).
    ahead_of(70)
    hit = wait_js(b, f"!!{S}.lastMishap", 4)
    ok &= check(hit and b.eval(f"{S}.lastMishap?.id") == "27", "run into: the kids' tag (27)", b.eval(f"{S}.lastMishap?.id"))
    b.wait_for(f"{S}.mode === 'play'", timeout=12)
    # Her dash at the one running: through him, he startles (1 px lower), no hit.
    b.eval(f"{S}.save.verbs.push('dash'); {S}.save.tangerines = 5")
    b.teleport(round(exact_x(222.5)), D10)
    wait(0.5)
    k = ahead_of(110)
    key = "left" if k["dir"] > 0 else "right"
    b.key(key, True)
    tapped, startled, low, end = False, False, False, now() + 3
    while now() < end:
        wait(1 / 30)
        if not tapped and abs(st()["x"] - her(b)["x"]) < 70:
            b.tap("d")
            tapped = True
        s = st()
        startled = startled or s["startle"]
        low = low or (s["startle"] and s["y"] == D10 + 1)
        if tapped and (her(b)["x"] - s["x"]) * k["dir"] < -30:
            break
    b.key(key, False)
    ok &= check(tapped and startled and low and not b.eval(f"{S}.lastMishap"), "her dash: through him, he startles 1 px lower, no hit",
                (tapped, startled, low, b.eval(f"{S}.lastMishap?.id")))
    ok &= check(wait_js(b, f"!{K}.state().startle && {K}.state().stage !== 'open'", 4), "then he runs on", st())
    # A tangerine lying on his way: scooped up on the run, carried in, gone.
    b.wait_for(f"!{S}.lungeSafe() && {S}.mode === 'play'", timeout=6)
    b.teleport(round(exact_x(222.0)), D10)
    b.wait_for(f"{K}.state().stage === 'open'", timeout=10)
    k = st()
    fx = k["from"] + (1 if k["to"] > k["from"] else -1) * 110
    n0 = b.eval(f"{S}.loose.all.length")
    b.eval(f"{S}.loose.make({{ x: {fx}, y: {D10 - 4}, route: 'inside' }}, true)")
    ok &= check(wait_js(b, f"{K}.state().scoop", 6), "a tangerine on his way: he scoops it up on the run", st())
    ok &= check(wait_js(b, f"{K}.state().carrying && {K}.state().stage === 'run'", 2), "it is in his hand as he runs on", st())
    ok &= check(wait_js(b, f"{K}.state().stage === 'in'", 6) and not st()["fruit"] and b.eval(f"{S}.loose.all.length") == n0,
                "carried in: gone", (st(), b.eval(f"{S}.loose.all.length"), n0))
    # One thrown at him that reaches him (the user, 2026-12-12, 10R): it drops to his hand, scooped up on the run, carried in.
    b.eval(f"{S}.save.tangerines = 3")
    k = ahead_of(90)
    wait(0.1)
    b.tap("f")
    ok &= check(wait_js(b, f"{K}.state().scoop", 2), "a tangerine thrown at him: it reaches him, he scoops it up on the run", st())
    ok &= check(wait_js(b, f"{K}.state().carrying && {K}.state().stage === 'run'", 2), "in his hand as he runs on", st())
    ok &= check(wait_js(b, f"{K}.state().stage === 'in'", 6) and not st()["fruit"] and b.eval(f"{S}.loose.all.length") == n0,
                "carried in: gone", (st(), b.eval(f"{S}.loose.all.length"), n0))
    return ok


def scenario_region4__golfer(b):
    """Deck 9's golfer in the midship stairs' lobby (part 11's deck 9, item 6, the user, 2026-12-12; src/world/golfer.js): his
    round (the putt, the ball into the cup at 105.8 m, his walk to it, the ball picked out, back, the ball at his feet again);
    run into, he bounces her (10f); a hop clears him; the ball rolling under her foot, her slip (1); her dash through him, his
    juggle; a load near, his back to her and out of her way; a tangerine reaching him at his spot (thrown from either side,
    in the air too): it drops at his putter's head beside his ball; he putts his ball, then the tangerine, never bending for
    it (the user: "He could putt the ball and the tangerine one after the other"); it rolls short of the cup and lies
    there, hers to pick up, he in her way the whole time; then he fetches his ball."""
    S = "window.__ship"
    W = f"{S}.world"
    K = f"{W}.movers.find(m => m.def?.id === 'haz_golfer_9')"
    D9 = floor_y(9)
    st = lambda: b.eval(f"{K}.state()")
    # (Held at address at his spot; the run-ups from his aft side: the glass doors at 102 m are 1.4 m forward of him.)
    freeze = lambda: b.eval(f"(q => {{ q.phase = 'address'; q.k = -1e9; q.ballState = 'rest'; delete q.jug; q.criedUntil = 0;"
                            f" const p = q.people[0]; p.x = q.home; p.dir = 1; }})({K})")
    b.open("?reset&play&at=golfer9")
    wait(0.6)
    ok = check(js(b, f"(q => !!q && q.def.x0 === {round(exact_x(103.4))} && q.def.x1 === {round(exact_x(105.8))})({K})"),
               "his line: at 103.4 m, his cup at 105.8 m", js(b, f"(q => q && [q.def.x0, q.def.x1])({K})"))
    # His round, she standing aft of the stairs' spot.
    seen, end = [], now() + 16
    while now() < end:
        k = st()
        if not seen or seen[-1] != (k["phase"], k["ball"]):
            seen.append((k["phase"], k["ball"]))
        if len(seen) > 4 and seen[-1] == ("address", "rest"):
            break
        wait(0.1)
    want = [("putt", "rolling"), ("watch", "in"), ("walkOut", "in"), ("pick", "held"), ("walkBack", "held"), ("address", "rest")]
    ok &= check(all(w in seen for w in want), "his round: putted in, walked to the cup, picked out, back, the ball at his feet", seen)
    # Run into: he bounces her (10f).
    freeze()
    x = st()["x"]
    b.teleport(x + 90, D9)
    wait(0.4)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
    b.key("left", True)
    hit, end = None, now() + 3
    while now() < end and not hit:
        wait(1 / 30)
        hit = js(b, f"{S}.lastMishap?.id ?? null")
    b.key("left", False)
    ok &= check(hit == "10f", "run into him: he bounces her (10f)", hit)
    # A hop over him.
    b.wait_for(f"{S}.mode === 'play'", timeout=15)
    wait(2.0)
    freeze()
    b.teleport(x - 75, D9)
    wait(0.4)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
    b.key("right", True)
    hold_until(b, "right", lambda q: q["x"] > x - 50, timeout=2)
    b.key("right", True)
    b.key("space", True)
    wait(0.3)
    b.key("space", False)
    wait(0.5)
    b.key("right", False)
    s = her(b)
    ok &= check(s["x"] > x + 10 and s["mode"] == "play" and not b.eval(f"{S}.lastMishap"), "a hop clears him", (s["x"] - x, s["mode"]))
    # His ball rolling under her foot: her slip (1).
    freeze()
    cup = st()["cupX"]
    b.teleport(cup + 30, D9)
    wait(0.4)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0; {S}.player.setFlipX(true)")
    b.eval(f"(q => {{ q.phase = 'putt'; q.k = 0; q.struck = false; }})({K})")
    ok &= check(wait_js(b, f"{K}.state().ball === 'rolling'", 3), "putted: the ball rolls", st())
    b.key("left", True)
    hit, end = None, now() + 3
    while now() < end and not hit:
        wait(1 / 30)
        hit = js(b, f"{S}.lastMishap?.id ?? null")
    b.key("left", False)
    ok &= check(hit == "1", "running onto his rolling ball: her slip (1)", hit)
    b.wait_for(f"{S}.mode === 'play'", timeout=15)
    wait(2.0)
    # Her dash: through him, his juggle.
    freeze()
    b.eval(f"{S}.save.verbs.push('dash'); {S}.save.tangerines = 5; {S}.lastMishap = null; {S}.safeUntil = 0")
    b.teleport(x + 110, D9)
    wait(0.4)
    b.key("left", True)
    juggled, tapped, end = False, False, now() + 3
    while now() < end:
        wait(1 / 30)
        s = her(b)
        if not tapped and s["x"] - x < 70:
            b.tap("d")
            tapped = True
        juggled = juggled or st()["juggling"]
        if s["x"] < x - 30:
            break
    b.key("left", False)
    s = her(b)
    ok &= check(tapped and juggled and s["x"] < x and not b.eval(f"{S}.lastMishap"), "her dash: through him, and he juggles his putter",
                (tapped, juggled, s["x"] - x))
    ok &= check(wait_js(b, f"!{K}.state().juggling", 3), "his juggle played through, then on", st())
    # A load near: his back to her, out of her way.
    freeze()
    b.teleport(x + 50, D9)
    wait(0.3)
    b.eval(f"{W}.carryBox.take('lunch')")
    wait(0.3)
    k = st()
    ok &= check(k["aside"] and not k["blocking"], "a load within 62 px: his back to her, out of her way", k)
    b.eval(f"{W}.carryBox.drop()")
    wait(0.5)
    # A tangerine thrown to his feet: he bends for it, sets it down, putts it short of the cup; it lies there, hers.
    freeze()
    b.teleport(x - 45, D9)
    wait(0.4)
    b.eval(f"{S}.save.tangerines = 3; {S}.player.setFlipX(false)")
    b.tap("f")
    ok &= check(wait_js(b, f"{K}.state().fruit !== null", 5), "a tangerine thrown to him: his", st())
    b.eval(f"{K}.k = 0")             # (his round on again from address)
    states, phases, blocked, order, end = [], set(), True, [], now() + 14
    while now() < end:
        k = st()
        if k["fruit"] and (not states or states[-1] != k["fruit"]):
            states.append(k["fruit"])
        if k["fruit"]:
            phases.add(k["phase"])
        if k["ball"] == "rolling" and "ball" not in order:
            order.append("ball")
        if k["fruit"] == "rolling" and "fruit" not in order:
            order.append("fruit")
        blocked &= k["blocking"]
        if k["fruit"] is None and states:
            break
        wait(0.05)
    lying = js(b, f"{S}.loose.all.filter(t => t.resting && t.route === 'inside' && Math.abs(t.img.y - {D9}) < 12).map(t => Math.round(t.img.x))")
    ok &= check([q for q in states if q != "falling"][:2] == ["lying", "rolling"] and order == ["ball", "fruit"] and blocked
                and "pick" not in phases, "it lies at his putter's head; he putts his ball, then it, never bending; in her way throughout",
                (states, order, sorted(phases), blocked))
    ok &= check(any(x + 24 < t < st()["cupX"] for t in lying), "it lies short of his cup, loose", (lying, st()["cupX"]))
    # Thrown from aft, at him in the air (the user's screenshot, 2026-12-12: it hung in the air where it reached him): down
    # to the floor first.
    freeze()
    b.teleport(x + 100, D9)          # (aft of where it will roll to: in its way she would slip on it, as she should)
    wait(0.4)
    b.eval(f"{S}.save.tangerines = 3; {S}.player.setFlipX(true)")
    b.tap("f")
    ok &= check(wait_js(b, f"{K}.state().fruit !== null", 5), "thrown at him from aft: his", st())
    b.eval(f"{K}.k = 0")
    ys, end = [], now() + 8
    while now() < end and st()["fruit"] in ("falling", "lying"):
        ys.append(js(b, f"{K}.fruit?.img.y"))
        wait(1 / 30)
    ok &= check(bool(ys) and abs(ys[-1] - js(b, f"{K}.fruitY()")) < 1.5 and st()["fruit"] == "rolling",
                "it dropped to his putter's head before he putted it", (ys[:3], ys[-3:], st()["fruit"]))
    b.wait_for(f"{K}.state().fruit === null", timeout=12)
    lying = js(b, f"{S}.loose.all.filter(t => t.resting && t.route === 'inside' && Math.abs(t.img.y - {D9}) < 12).map(t => Math.round(t.img.x))")
    freeze()                        # (held at his spot while she walks over it: on his way to the cup he would bounce her)
    n = b.eval(f"{S}.save.tangerines")
    t = min(t for t in lying if t > x + 24)
    b.teleport(t + 40, D9)
    wait(0.3)
    hold_until(b, "left", lambda q: q["x"] < t - 4, timeout=3)
    ok &= check(b.eval(f"{S}.save.tangerines") == n + len([q for q in lying if q > t - 4]), "hers again: walked over, picked up",
                (n, b.eval(f"{S}.save.tangerines"), lying, her(b), js(b, f"{S}.lastMishap?.id ?? null")))
    b.teleport(x + 200, D9)
    wait(0.3)
    b.eval(f"(q => {{ q.phase = 'watch'; q.k = 0; q.ballState = 'in'; }})({K})")
    ok &= check(wait_js(b, f"{K}.state().phase === 'address' && {K}.state().ball === 'rest'", 15), "then his ball fetched, back at his feet", st())
    return ok

def scenario_region4__wind(b):
    """The shaft's fan, its gusts and its four spiders (the user, 2026-12-07; src/world/shaftwind.js): the fan slow in the calm and
    fast in the gust; in the gust she is slid back, unless she had stopped at a joint and holds no way; the spiders up from the tell
    until a moment after it, hanging in the calm; crawled into, or down on her where she stopped under it, one is in her hair (42),
    and her checkpoint, the spider back on its thread; none of it in the outside view."""
    S, W = "window.__ship", "window.__ship.world.shaftWind"
    fresh = lambda: (b.open("?reset&play&at=linen&did=bb4,cart_linen"), wait(0.6))
    fresh()
    d = js(b, f"{S}.world.data.duct")
    q = lambda: b.eval(f"(() => {{ const w = {W}, s = {S}; return {{ p: w.phase()[0], held: w.held, x: s.player.x, pic: s.player.texture.key,"
                       f" fan: +w.fan.frame.name, down: w.spiders.map(k => k.down) }}; }})()")

    def at(x, t, flip="true"):
        """Her there on hands and knees, `t` s into the round (the spiders as they are then)."""
        b.eval(f"(w => {{ w.was = true; w.t = 0.1; w.gusted = true; w.spiders.forEach(k => {{ k.down = 0; }}); }})({W});"
               f" {S}.spawnAt({{ x: {x}, y: {d['lower']}, route: 'duct' }})"); wait(0.4)
        b.eval(f"(w => {{ w.held = null; w.t = {t}; w.gusted = true; w.spiders.forEach(k => {{ k.down = {0 if t < 1.5 or t > 4.2 else 1}; }});"
               f" {S}.player.body.reset({x}, {d['lower']}); {S}.player.setFlipX({flip}); }})({W})")
        wait(0.05)

    joint = d["joints"][8]           # (well clear of the spiders)
    at(joint + 60, 2.5)
    s = q()
    ok = check(len(d["spiders"]) == 4 and s["down"] == [1] * 4 and s["fan"] < 8, "in the calm: four spiders hanging, the fan slow", s)
    at(joint + 60, 3.95); wait(0.5)
    s = q()
    ok &= check(s["p"] == "tell" and max(s["down"]) == 0, "the tell: they are up out of the way", s)
    # Crawling as it blows; stopped between two joints.
    for key, what in (("left", "crawling"), (None, "stopped between two joints")):
        at(joint + 60 if not key else joint + 30, 4.75)
        if key:
            b.key(key, True)
        wait(0.2)
        x, s = q()["x"], q()
        ok &= check(s["held"] == "slide" and s["pic"] == "her-shaft" and s["fan"] >= 8, f"{what} in the gust: it has her, the fan fast", s)
        wait(1.0)
        if key:
            b.key(key, False)
        ok &= check(70 < q()["x"] - x < 150, "slid back about two metres", (x, q()["x"]))
    # Stopped at a joint she holds; with a way held she does not.
    at(joint + 24, 4.7); wait(1.1)
    s = q()
    ok &= check(s["held"] == "grip" and abs(s["x"] - joint - 18) <= 2 and s["pic"] == "her-shaft", "stopped at a joint she holds on to it", s)
    at(joint + 24, 4.7); wait(0.4)
    b.hold(["left"], 0.5)
    ok &= check(q()["held"] == "slide" and q()["x"] > joint + 40, "a way held, and it slides her", q())
    # After it: up a moment, then down again.
    at(joint + 60, 0.5); wait(0.8)
    ups = q()["down"]
    wait(1.6)
    ok &= check(max(ups) == 0 and min(q()["down"]) == 1, "up until a moment after the gust, then down", (ups, q()["down"]))
    # One in her hair: crawled into, from either side; down on her head, on her back; her legs under it, nothing.
    sp = d["spiders"][3]

    def crawl_into():
        at(sp + 90, 2.0)
        b.key("left", True); wait_js(b, f"!!{W}.gag", 2); b.key("left", False)

    ok &= both(b, "crawled into a spider", crawl_into, "42", None, fresh=fresh)
    ok &= check(js(b, f"!{W}.gag && {W}.spiders.every(k => !k.taken) && !{W}.spiders.some(k => k.img.visible)"), "after it the spider is its thread's again")
    for dx, what in ((28, "over her head"), (4, "over her back")):
        ok &= mishap_hit(b, f"stopped with one {what}, it comes down", 0, lambda: at(sp + dx, 1.2), "42", None, fresh=fresh)
    fresh()
    at(sp - 20, 1.2); wait(2.0)
    ok &= check(b.state()["mode"] == "play" and q()["down"][3] == 1, "only her legs under it: nothing", (b.state(), q()))
    b.tap("o"); wait(1.5)
    ok &= check(js(b, f"!{W}.fan.visible && !{W}.spiders.some(k => k.img.visible)"), "none of it in the outside view")
    return ok


def scenario_region4__crawlstop(b):
    """What stops her standing stops her on hands and knees (found 2026-12-14: ↓ right against a thing made her body twice as wide
    inside it, and she crawled through carts, crates, the steward's trolley): each kind of thing, from both sides, ↓ right against
    it and a little short of it; a locked one-way end from its shut side. The forts and the pinata are still crawled under."""
    S = MS
    ok = True
    def fresh():
        b.open("?reset&play", start=None)
        wait(0.2)
        b.eval(f"{S}.progress.learn('crawl')")
    def crawl(l, r, y, route, side, short):
        b.teleport(l - 32 if side > 0 else r + 32, y, route)
        wait(0.25)
        key, gap = ("right", lambda: l - b.eval(f"{S}.player.x")) if side > 0 else ("left", lambda: b.eval(f"{S}.player.x") - r)
        b.key(key, True)
        if short:
            for _ in range(30):
                wait(1 / 60)
                if gap() < 16:
                    break
        else:
            wait(0.4)
        b.key("down", True)
        near, crawled = gap(), False
        for _ in range(16):
            wait(0.05)
            near, crawled = min(near, gap()), crawled or b.eval(f"!!{S}.crawling")
        b.key("down", False)
        b.key(key, False)
        return crawled, near
    box = lambda what, i: b.eval(f"(t => [t.zone.body.left, t.zone.body.right, t.zone.body.bottom, t.route || 'inside'])({what}.find(t => t.id === '{i}'))")
    fresh()
    W = f"{S}.world"
    for what, i in ((f"{W}.solids", "haz_cart_4_90"), (f"{W}.solids", "haz_bag_5"), (f"{W}.solids", "haz_tarp_7_stack"), (f"{W}.solids", "blk_lampbar"),
                    (f"{W}.pushables", "cart_steward"), (f"{W}.pushables", "cart_linen"), (f"{W}.breakables", "haz_luggage_4"), (f"{W}.breakables", "haz_crates_11"),
                    (f"{S}.bulkheads", "part-door-11-40")):
        z = box(what, i)
        sides = (1, -1)
        got = [crawl(*z, side, short) for side in sides for short in (False, True)]
        ok &= check(all(c and near > 0 for c, near in got), f"{i} is not crawled through", [(c, round(near, 1)) for c, near in got])
    fresh()
    z = b.eval(f"(t => [t.zone.body.left, t.zone.body.right, t.zone.body.bottom, 'inside'])({S}.progress.barriers.find(t => t.id === 'end-wall-9-aft'))")
    got = [crawl(*z, -1, short) for short in (False, True)]
    ok &= check(all(c and near > 0 for c, near in got), "nor a one-way end from its shut side", got)
    for i in ("haz_fort_9", "haz_fort_7"):
        for side in (1, -1):
            l, r, y, route = box(f"{W}.lows", i)
            b.teleport(l - 32 if side > 0 else r + 32, y, route)
            wait(0.25)
            key = "right" if side > 0 else "left"
            b.key(key, True)
            wait(0.4)
            at = b.eval(f"{S}.player.x")
            b.key("down", True)
            through = wait_js(b, f"{S}.player.x > {r + 10}" if side > 0 else f"{S}.player.x < {l - 10}", 4)
            b.key("down", False)
            b.key(key, False)
            ok &= check((at < l if side > 0 else at > r) and through, f"{i}: standing it stops her, on hands and knees she is through it", at)
    return ok


def scenario_region4__crawl(b):
    """Her crawl (made again, the user, 2026-12-07): its planted hands, knees and shoes on one floor line in every frame;
    stopped, she brings the step to its end and rests on all fours; back down the shaft she stops short of the slope's
    flange, and where the slide set her down she does not turn round; in the drop out of it the decks round her are dimmed
    from the first moment, under her until she is through the ceiling, deck 9's balconies not drawn over her."""
    import numpy as np
    from PIL import Image
    S = "window.__ship"
    root = Path(__file__).resolve().parent.parent / "assets" / "sprites"
    meta = json.loads((root / "her.json").read_text(encoding="utf-8"))
    sheet, cell, cols = np.array(Image.open(root / "her.png").convert("RGBA"))[..., 3] > 0, meta["cell"], meta["cols"]
    frames = [sheet[i // cols * cell:(i // cols + 1) * cell, i % cols * cell:(i % cols + 1) * cell] for i in meta["anims"]["crawl"]]
    floor, tops = [int(f[-1].sum()) for f in frames], [int(np.nonzero(f.any(axis=1))[0].min()) for f in frames]
    ok = check(min(floor) >= 25 and max(tops) - min(tops) <= 1, "hands, knees and shoes on the floor's line in every frame, her head level",
               (floor, tops))
    b.open("?reset&play&at=linen&did=bb4,cart_linen"); wait(0.8)
    b.key("down", True); wait(0.3)
    rests = []
    for t, way in ((0.13, "left"), (0.18, "right"), (0.24, "left"), (0.3, "right"), (0.36, "left")):
        b.key(way, True); wait(t); b.key(way, False); wait(0.35)
        rests.append(b.eval(f"[{S}.player.anims.currentFrame.index, {S}.player.anims.isPlaying]"))
    b.key("down", False)
    ok &= check(all(r == [1, False] for r in rests), "stopped anywhere in her step, she rests on all fours", rests)
    d = js(b, f"{S}.world.data.duct")
    b.hold(["left"], 1.0); b.hold(["right"], 0.25); wait(0.2)
    b.key("left", True); wait(0.05); b.key("space", True); wait(0.5); b.key("space", False); b.key("left", False); wait(0.6)
    # In, frame by frame: the ship round her is dark throughout (the room's dim, then the shaft's dark: a frame with neither was
    # "a white screen flash", the user, 2026-12-07), and no balcony lights up over it.
    b.key("down", True); wait(0.2)
    b.key("left", True)
    seen = []
    while len(seen) < 60 and not (seen and seen[-1][3] == "scripted"):
        wait(1 / 60)
        seen.append(js(b, f"(s => {{ const w = s.world, r = s.rooms.find(q => q.route === 'linen'); return [s.route, r.dim.visible || (w.shaft.dark.visible"
                          f" && w.shaft.dark.alpha >= 0.88), Math.max(...s.shellSlopes.filter(e => e.balcony).map(e => e.gfx.alpha)), s.mode]; }})({S})"))
    b.key("down", False)
    ok &= check(any(q[0] == "duct" for q in seen) and all(q[1] for q in seen), "into the shaft, never a frame with the ship lit round her", seen)
    ok &= check(all(q[2] == 0 for q in seen if q[0] == "duct"), "and no balcony lit over its dark", seen)
    wait_js(b, f"{S}.mode === 'scripted'", 3)
    b.key("left", False)
    wait_js(b, f"{S}.mode === 'play'", 4)
    x = b.state()["x"]
    b.hold(["right"], 0.5)
    ok &= check(b.state()["x"] == x and b.eval(f"{S}.player.flipX"), "at the slope's foot, →: she stays as she is, facing forward", (x, b.state()))
    b.hold(["left"], 1.0)
    b.hold(["right"], 2.0)
    s = b.state()
    ok &= check(d["slopeFoot"] - 37 <= s["x"] <= d["slopeFoot"] - 33 and not b.eval(f"{S}.player.flipX"), "back to it she stops short of the flange",
                (s["x"], d["slopeFoot"]))
    # The drop.
    b.eval(f"{S}.spawnAt({{ x: {d['exitX'] + 40}, y: {d['lower']}, route: 'duct' }}); {S}.world.shaftWind.t = 0"); wait(0.8)      # (clear of the last spider)
    b.key("left", True)
    wait_js(b, f"{S}.mode === 'scripted'", 3)
    b.key("left", False)
    seen = []
    while b.eval(f"{S}.mode") == "scripted" and len(seen) < 90:
        seen.append(js(b, f"[{S}.player.y, {S}.deckDim.shown, {S}.deckDim.outer.depth < {S}.player.depth, "
                          f"Math.max(...{S}.shellSlopes.filter(e => e.balcony && e.deck === 9).map(e => e.gfx.alpha))]"))
        wait(1 / 60)
    through = d["lower"] + 61
    seen = seen[1:]
    ok &= check(len(seen) > 15 and all(q[1] == 1 for q in seen), "dropping out, the decks round her dimmed all the way", seen[:2])
    ok &= check(all(q[2] and q[3] == 0 for q in seen if q[0] < through - 20), "under her, and no balcony over her, until she is through the ceiling",
                [q for q in seen if q[0] < through - 20 and not (q[2] and q[3] == 0)][:3])
    wait(0.3)
    ok &= check(js(b, f"[{S}.deckDim.outer.depth > {S}.player.depth, !!{S}.dimHeld, {S}.mode]") == [True, False, "play"], "and then as anywhere on the decks", b.state())
    return ok


def scenario_region5__balloons(b):
    """The party's balloons drifted across deck 8's corridor by its door (part 11's item 14): among them she wades at half
    her speed, the one beside her rolls aside, a hop onto them pops one and nothing happens to her; with every one popped
    she walks as anywhere; after the catch they are gone and do not slow her."""
    S = "window.__ship"
    M = f"{S}.world.movers.find(m => m.balloons)"

    def walk(frames=30):
        b.teleport(exact_x(69.0), D8, "inside"); wait(0.4)
        b.key("right", True)
        xs, wading, rolled = [], 0, 0
        for _ in range(frames):
            wait(1 / 15)
            xs.append(b.state()["x"])
            wading += bool(b.eval(f"{S}.wading"))
            rolled = max(rolled, b.eval(f"Math.max(...{M}.balloons.map(q => Math.abs(q.off)))") or 0)
        b.key("right", False)
        steps = [xs[i + 1] - xs[i] for i in range(len(xs) - 1)]
        return steps, wading, rolled

    b.open("?reset&play&at=party8")
    n = b.eval(f"{M}.balloons.length")
    ok = check(n == 11, "eleven balloons on deck 8's floor by the party's door", n)
    steps, wading, rolled = walk()
    fast, slow = max(steps), min(s for s in steps if s > 0)
    ok &= check(wading > 5 and slow * 2 <= fast + 1, "among them she wades at half her speed", (steps, wading))
    ok &= check(rolled >= 3, "the ones beside her roll aside", rolled)
    # A hop onto them pops the one under her, and nothing happens to her.
    b.teleport(exact_x(69.2), D8, "inside"); wait(0.4)
    b.key("right", True); b.tap("space", 0.15); wait(0.9); b.key("right", False)
    popped = b.eval(f"{M}.balloons.filter(q => q.popped).length")
    ok &= check(popped == 1 and b.state()["mode"] == "play", "a hop onto them pops one, and she plays on", (popped, b.state()))
    # Every one popped: she walks as anywhere.
    b.eval(f"{M}.balloons.forEach(q => q.popped || {M}.pop(q))"); wait(0.3)
    steps, wading, _ = walk()
    ok &= check(wading == 0, "with every one popped she is not slowed there", (steps, wading))
    # A respawn: they lie on the floor again where they lay at first (the user, 2026-12-06: "22. Respawn").
    b.eval(f"{S}.respawn()")
    wait_js(b, f"{S}.mode === 'play' && !{S}.respawning", 6); wait(0.3)
    back = b.eval(f"{M}.balloons.filter(q => !q.popped && q.img.visible && q.img.x === q.x).length")
    ok &= check(back == n, "after a respawn every popped one lies where it lay at first", back)
    # In the shaft over them, those in front of her are under its dark (the user, 2026-12-07); on deck 8 in front of her again.
    d = js(b, f"{S}.world.data.duct")
    deep = f"{M}.balloons.filter(q => q.front).map(q => Math.sign(q.img.depth - {S}.world.shaft.dark.depth))"
    b.eval(f"{S}.spawnAt({{ x: {d['exitX'] + 330}, y: {d['lower']}, route: 'duct' }})"); wait(0.8)
    ok &= check(set(js(b, deep)) == {-1}, "seen from the shaft, none over its dark", js(b, deep))
    b.teleport(exact_x(69.0), D8, "inside"); wait(0.8)
    ok &= check(js(b, f"{M}.balloons.filter(q => q.front).every(q => q.img.depth > {S}.player.depth)"), "on deck 8 in front of her again", js(b, deep))
    # After the catch: gone, and the walk home is not slowed.
    b.open("?reset&play&at=party8&did=catch")
    wait(0.5)
    shown = b.eval(f"{M}.balloons.filter(q => q.img.visible).length")
    steps, wading, _ = walk()
    ok &= check(shown == 0 and wading == 0, "after the catch they are gone and do not slow her", (shown, wading))
    return ok


def scenario_region5__conga(b):
    """Deck 8 forward's conga line (row 52, the user, 2026-12-09): three kids dance to and fro along 56.8 to 64.5 m. Walking
    into the last kid from behind she takes its shoulders and goes with the line (held, scripted) to the stretch's end, lets
    go with a dizzy shake and is hers again. Head-on the leader snakes round short of her and the line walks away her way;
    she takes the tail and is carried on. A tangerine at the leader: the three share it, their backs turned. Gone with the
    catch."""
    S = "window.__ship"
    C = f"{S}.world.movers.find(m => m.constructor.name === 'Conga')"
    b.open("?reset&play&at=party8")
    b.eval(f"{S}.scareContact = () => false")
    ok = check(js(b, f"{C}.kids.length") == 3 and js(b, f"{C}.kids.every(k => k.visible)"), "three kids dance in the corridor")

    def line_until(cond, limit=30):
        t0 = now()
        while now() - t0 < limit:
            if js(b, f"(c => {{ const s = c.state_(); return {cond}; }})({C})"):
                return True
            wait(0.1)
        return False

    def ride(label):
        r = wait_js(b, f"{C}.she === 'on' && {S}.mode === 'scripted'", 6)
        r = check(r, f"{label}: she takes the last kid's shoulders and goes with the line", js(b, f"{C}.state_()"))
        r &= check(wait_js(b, f"{C}.she === 'shake'", 12), f"{label}: at the stretch's end she lets go, a dizzy shake")
        r &= check(wait_js(b, f"{C}.she === null && {S}.mode === 'play'", 4), f"{label}: then she is hers again")
        return r
    # From behind: the line heading forward, she walks into its tail.
    b.teleport(exact_x(67.0), D8, "inside"); wait(0.3)
    ok &= check(line_until(f"s.dir < 0 && !s.turn && s.x > {exact_x(62)} && s.x < {exact_x(63.5)}"), "the line heads forward")
    b.key("left", True)
    ok &= ride("from behind")
    b.key("left", False)
    # Head-on: the line coming aft at her.
    b.teleport(exact_x(67.0), D8, "inside"); wait(0.3)
    ok &= check(line_until(f"s.dir > 0 && !s.turn && s.x < {exact_x(58.5)}"), "the line heads aft")
    b.key("left", True)
    # (Where the leader begins his turn: she runs on into the turning kids and is held at their side, as designed.)
    began = None
    t0 = now()
    while now() - t0 < 8 and not js(b, f"{C}.she"):
        st = js(b, f"{C}.state_()")
        if st["turn"] and st["dir"] > 0 and began is None:
            began = b.state()["x"] - st["x"]
        wait(0.02)
    ok &= check(began is not None and began >= 30, "head-on the leader begins his turn short of her", began)
    ok &= ride("head-on")
    b.key("left", False)
    # A tangerine at the leader's feet: the line stops and the three share it, backs to us.
    wait(4.5)
    ok &= check(line_until("s.state === 'dance' && !s.turn && !s.she"), "dancing again")
    lx = js(b, f"{C}.x")
    b.eval(f"{S}.loose.throw({lx}, {D8} - 30, 0, 0, false)")
    ok &= check(wait_js(b, f"{C}.state === 'share'", 3), "the leader catches a tangerine: they stop and share it")
    backs = js(b, f"{C}.kids.every((k, i) => k.frame.name === {C}.meta['conga_' + ['bowtie', 'yellow', 'dungarees'][i]].back)")
    ok &= check(backs, "their backs turned while they share")
    ok &= check(wait_js(b, f"{C}.state === 'dance'", 5), "then they dance on")
    # In her dash she passes through them (people-rules 29; the user, 2026-12-09: "We just pass them"): head-on, the
    # leader does not turn for her, she is neither held nor taken into the line, and comes out past the tail.
    b.open("?reset&play&at=party8&cards=all&tangerines=infinite")
    b.eval(f"{S}.scareContact = () => false")
    b.teleport(exact_x(53.5), D8, "inside"); wait(0.3)
    ok &= check(line_until(f"s.dir < 0 && !s.turn && s.x > {exact_x(58.5)} && s.x < {exact_x(60)}"), "the line heads forward, at her")
    b.key("right", True); wait(0.1)
    b.tap("d")
    met = False
    t0 = now()
    while now() - t0 < 1.4:
        st = js(b, f"{C}.state_()")
        met |= bool(js(b, f"{C}.she")) or (st["turn"] and st["dir"] < 0 and abs(b.state()["x"] - st["x"]) < 60)
        wait(0.02)
    b.key("right", False)
    st = js(b, f"{C}.state_()")
    ok &= check(not met and b.state()["x"] > js(b, f"{C}.at(36)[0]") + 10 and js(b, f"{S}.mode") == "play",
                "her dash passes straight through them: no turn for her, not held, not in the line",
                (b.state()["x"], js(b, f"{C}.at(36)[0]"), st))
    # After the catch: gone.
    b.open("?reset&play&at=party8&did=catch")
    wait(0.5)
    ok &= check(not js(b, f"{C}.kids.some(k => k.visible)"), "after the catch the conga line is gone")
    return ok


def scenario_region5__choir(b):
    """Deck 8 forward's choir door (the user, 2026-12-09; src/world/choir.js): the plain cabin door at 35.3 m. Notes come out
    of it while she is near; E and she leans in at its edge on her side, facing it (her `listen`, its last frame held), the
    choir looped; any key of play and she is hers again, the key acting, the singing stopped."""
    S = "window.__ship"
    C = f"{S}.world.choirs[0]"
    door = round(exact_x(35.27))
    b.open("?reset&play&at=choir8")
    b.eval(f"{S}.scareContact = () => false")
    ok = check(js(b, f"{C}.doorX") == door, "the choir is the corridor's own cabin door at 35.3 m", js(b, f"{C}.doorX"))
    n0 = js(b, f"{C}.n")
    wait(2.0)
    ok &= check(js(b, f"{C}.n") > n0, "notes come out of the door while she is near")
    last = js(b, f"{S}.cache.json.get('her-meta').anims.listen.slice(-1)[0]")

    def listens(side, label):
        b.teleport(door + side * 12, D8, "inside"); wait(0.4)
        b.tap("e")
        r = check(wait_js(b, f"{C}.listening && {S}.player.frame.name === {last}", 3),
                  f"{label}: E, she leans in and holds her listening pose", js(b, f"[{C}.listening, {S}.player.frame.name]"))
        r &= check(js(b, f"Math.round({S}.player.x)") == door + side * 24 and js(b, f"{S}.player.flipX") == (side > 0),
                   f"{label}: at the door's edge on her side, facing it", js(b, f"[{S}.player.x, {S}.player.flipX]"))
        if js(b, "window.__sfx.running"):
            r &= check(wait_js(b, "window.__sfx.looping.includes('assets/sound/choir.mp3')", 3), f"{label}: the choir sings")
        wait(1.0)
        r &= check(js(b, f"{C}.listening && {S}.mode === 'scripted'"), f"{label}: she listens on until a key")
        return r
    ok &= listens(-1, "from forward")
    x0 = js(b, f"{S}.player.x")
    b.key("left", True); wait(0.4); b.key("left", False)
    ok &= check(not js(b, f"{C}.listening") and js(b, f"{S}.mode") == "play" and js(b, f"{S}.player.x") < x0 - 20,
                "a move key: she walks off at once", js(b, f"[{S}.player.x, {S}.mode]"))
    ok &= check(js(b, "window.__sfx.looping.length") == 0, "the singing stops with it")
    ok &= listens(1, "from aft")
    b.tap("space"); wait(0.1)
    ok &= check(not js(b, f"{C}.listening") and js(b, f"{S}.player.body.velocity.y") < 0, "Space: she jumps, the listening over")
    return ok


def scenario_region5__bags(b):
    """Deck 8's lady with the bags in the atrium (the user, 2026-12-09; `fed: 'bag'`, `BAGS`, src/world/hazards.js
    `bagging`): a walker in her lane over 84.2 to 90.4 m who bounces her (10f); a tangerine thrown at her bounces into
    her red bag: in her way until it is in the bag, then passable and washed 20% (her own level, `wash`) while she sets
    the bags down, looks, searches the red one, looks and picks them up; then on her walk, in her way again."""
    S, W = "window.__ship", "window.__ship.world"
    L, Q = f"{W}.people.byId['haz_bagslady_8_1']", f"{W}.movers.find(m => m.def && m.def.id === 'haz_bagslady_8')"
    y = D8
    b.open("?reset&play&at=party8&tangerines=infinite")
    ok = check(js(b, f"(q => !!q && q.def.fed === 'bag' && q.def.x0 === {round(exact_x(84.2))} && q.def.x1 === {round(exact_x(90.4))})({Q})"),
               "her line over 84.2 to 90.4 m, a tangerine into her bag", js(b, f"(q => q && [q.def.x0, q.def.x1, q.def.fed])({Q})"))
    # She waits at 86 m facing aft; a tangerine thrown from 85 px forward of her.
    x = round(exact_x(86.0))
    b.eval(f"(q => {{ const p = q.people[0]; p.x = {x}; q.dir = 1; q.waitUntil = {S}.time.now + 1e9; }})({Q})")
    b.eval(f"{S}.spawnAt({{x: {x - 85}, y: {y}, route: 'inside'}})")
    wait(0.4)
    b.key("right", True); b.advance(2 / 60); b.key("right", False)
    wait(0.2)
    ok &= check(js(b, f"{L}.blocking") is True, "walking or waiting she is in her way")
    b.tap("f")
    ok &= check(wait_js(b, f"!!{L}.bag", 3), "the tangerine reaches her: she takes it into her bag")
    ok &= check(js(b, f"!!{L}.bag?.img && {L}.blocking") is True, "while it flies into the bag she is still in her way")
    ok &= check(wait_js(b, f"!!{L}.bag && !{L}.bag.img", 2), "it is in the bag (and gone)")
    ok &= check(js(b, f"{L}.blocking") is False, "from then she is passable")
    ok &= check(js(b, f"{S}.highlight.figureLevel({L}).k") == 0.2, "out of her way she is washed 20%, her own level",
                js(b, f"{S}.highlight.figureLevel({L}).k"))
    seen = set()
    meta = f"{L}.meta.anims"
    clips = {c: js(b, f"{meta}['{c}']") for c in ("bagsdown", "bagslook", "bagssearch")}
    ok &= check(all(clips.values()), "her three clips are in the people's sheet", {c: bool(v) for c, v in clips.items()})
    t0 = now()
    while js(b, f"!!{L}.bag") and now() - t0 < 10:
        f = js(b, f"{L}.sprite.frame.name")
        seen |= {c for c, fr in clips.items() if fr and f in fr}
        wait(0.1)
    ok &= check(seen == set(clips), "the bags down, the look and her hand in the bag are all played", sorted(seen))
    ok &= check(not js(b, f"!!{L}.bag") and js(b, f"{L}.blocking") is True and js(b, f"{L}.sprite.frame.name") == js(b, f"{L}.meta.stand"),
                "then the bags up, in her hands, and in her way again", js(b, f"[{L}.blocking, {L}.sprite.frame.name]"))
    # Run into while the fruit is still in the air: 10f; a moment later through her.
    def run_in(after):
        # (Back by her, her last sequence run out: a line holds still while she is far away, her checkpoint after a hit.)
        b.wait_for(f"{S}.mode === 'play'", timeout=15)
        b.eval(f"{S}.spawnAt({{x: {x - 35}, y: {y}, route: 'inside'}})")
        b.wait_for(f"!{L}.bag", timeout=10)
        wait(1.5)
        b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
        b.eval(f"(q => {{ const p = q.people[0], img = {S}.add.image(p.x - 6, {y} - 30, 'tangerine'); "
               f"p.bag = {{ t0: {S}.time.now, img, x0: img.x, y0: img.y }}; }})({Q})")
        wait(after)
        b.key("right", True)
        t1, hit = now(), None
        while now() - t1 < 2.5 and not hit and js(b, f"{S}.player.x") < x + 40:
            wait(1 / 60)
            hit = js(b, f"{S}.lastMishap?.id ?? null")
        b.key("right", False)
        return hit
    ok &= check(run_in(0.0) == "10f", "run into her as the fruit flies: she bounces her (10f)")
    ok &= check(run_in(0.5) is None, "once it is in her bag: through her")
    return ok


def scenario_region5(b):
    """Region 5 (docs/build-plan.md, step 5): deck 8 forward, a breather: out of the duct's grille,
    the party's door, the cabin with the sea in its window, her own cabin (a checkpoint, the fifth
    book on the bed, read there), the swan's cart, the lobby door that opens from inside, and the
    forward stairs on up to deck 11 past the officers' lobbies."""
    enter_region5(b)
    ok = True
    W = "window.__ship.world"
    thing = lambda tid: f"{W}.things.find(t => t.id === '{tid}')"
    duct = js(b, f"{W}.data.duct")
    b.teleport(duct["dropX"], D8)
    wait(0.5)
    ok &= check(js(b, f"{thing('shaft_exit_hang')}.items[0].visible") and js(b, f"{thing('shaft_exit_hole')}.items[0].visible"),
                "the grille she dropped out of hangs open by the slot it left in the ceiling")
    b.shot("region5-grille")
    # The party.
    px = js(b, f"{thing('amb_party')}.x")
    b.teleport(px - 60, D8)
    wait(1.2)
    ok &= check(person(b, "amb_birthday")["on"], "the birthday girl dances at the door with the balloons")
    ok &= check(js(b, f"{W}.story.noteAt > 0"), "its music comes out into the corridor")
    b.shot("region5-party")
    # The lobby's door opens from the corridor.
    ok &= check(use_door(b, 8, 74, -1), "the lobby's door opens from the corridor")
    # The cabin with the sea in its window: E, in, and a bounce on its bed, seen
    # through the door (2026-11-18; on deck 10 midships since 2026-12-03, the user's).
    sx = js(b, f"{thing('amb_peek_sea')}.x")
    b.teleport(sx + 16, D10)
    wait(2.5)
    ok &= check(b.state()["mode"] == "play", "standing at the open cabin does nothing by itself", b.state())
    b.tap("e")
    wait(1.3)
    b.shot("region5-sea")
    ok &= check(b.state()["mode"] == "scripted" and b.eval("window.__ship.player.isCropped") and b.state()["y"] < D10 - 15,
                "E: she is in, bouncing on its bed, seen only through the door", b.state())
    ok &= check(wait_js(b, "window.__ship.mode === 'play'", 6) and b.state()["y"] == D10 and not b.eval("window.__ship.player.isCropped"),
                "and back out in the corridor", b.state())
    ok &= check("sec_peek_sea" in save_list(b, "seen"), "a find of hers", save_list(b, "seen"))
    # Her own cabin: a checkpoint at its door; the basket; the fifth book on the bed, read there.
    cabin = b.eval("window.__ship.rooms.find(r => r.route === 'cabin').door")
    b.teleport(cabin - 30, D8)
    b.hold("right", 0.4)
    ok &= check("cp_8206" in save_list(b, "activated"), "her cabin's door: a checkpoint", save_list(b, "activated"))
    b.teleport(cabin, D8)
    b.tap("e")
    wait(1.0)
    ok &= check(route(b) == "cabin", "into cabin 8206", route(b))
    x0 = cabin - 59
    # (On the desk's top since 2026-11-22, §4 2.4: at 118 px, where the basket's 104 is out of her reach.)
    b.teleport(x0 + 118, D8, "cabin")
    wait(0.4)
    ok &= check(b.state()["tangerines"] == 2, "two tangerines on the desk", b.state())
    b.teleport(x0 + 186, D8, "cabin")
    wait(0.3)
    b.shot("region5-bed")
    b.tap("e")
    wait(0.4)
    ok &= check(js(b, "window.__ship.save.books['5']") == "held", "the fifth book, on her bed")
    # (Her bed is a place to read, as the Library's armchairs, the user, 2026-11-21: E on it, standing or bouncing.)
    L = "window.__ship.world.library"
    b.teleport(x0 + 186, D8 - 32, "cabin")
    wait(2.2)
    ok &= check(b.state()["mode"] == "scripted" and not js(b, f"!!{L}.reading"), "standing still on the bed, she bounces", b.state())
    b.tap("e")
    wait_js(b, f"!!{L}.choosing", 3)
    ok &= check(js(b, f"{L}.readingPic.frame.name") == "bed-3" and "5" in js(b, f"JSON.stringify({L}.choosing.books)"),
                "E: she sits up against the pillows, her books in a row", js(b, f"JSON.stringify({L}.choosing.books)"))
    b.shot("region5-reading")
    b.tap("e")
    wait_js(b, f"!{L}.choosing && window.__ship.uiLayer.list.some(o => o.texture && o.texture.key === 'page-5')", 3)
    wait(0.6)
    b.tap("e")
    wait_js(b, f"!!{L}.choosing", 3)
    b.tap("escape")
    wait_js(b, f"!{L}.reading && window.__ship.mode === 'play'", 3)
    ok &= check(5 in save_list(b, "read") and b.state()["mode"] == "play", "its page read, and she stands up on the bed", (save_list(b, "read"), b.state()))
    wait(5.4)                   # (no bounce for 4 s after she gets up, then the bed's own second of stillness)
    ok &= check(b.state()["mode"] == "scripted" and not js(b, f"!!{L}.reading"), "after that the bed is for bouncing again", b.state())
    # With the towel round her hair (after the shower): the bed's clip with it (the user, 2026-11-23: it went from her hair).
    b.eval("window.__ship.setTowel(true)")
    b.tap("e")
    wait_js(b, f"!!{L}.choosing", 3)
    ok &= check(js(b, f"{L}.readingPic.frame.name") == "bed-towel-3", "with the towel on: she sits with it on", js(b, f"{L}.readingPic.frame.name"))
    b.tap("escape")
    wait_js(b, f"!{L}.reading && window.__ship.mode === 'play'", 3)
    ok &= check(js(b, "window.__ship.player.texture.key") == "her-towel", "and stands up in it", js(b, "window.__ship.player.texture.key"))
    b.eval("window.__ship.setTowel(false)")
    b.tap("left")
    wait(0.4)
    b.teleport(cabin, D8, "cabin")
    b.tap("e")
    wait(1.0)
    ok &= check(route(b) == "inside", "and out again", route(b))
    # The swan's cart.
    ok &= check(js(b, f"{thing('prop_swan_cart_swan')}.items[0].visible"), "a steward's cart with a towel swan on it")
    b.teleport(exact_x(31.5), D8)
    wait(0.4)
    b.shot("region5-swan")
    # The forward stairs on up: the officers' lobbies stay shut, deck 11 opens.
    (x0, y0), _ = flight_feet("stairs-forward-8-9")
    b.teleport(x0, y0)
    s = hold_until(b, "up", lambda s: s["y"] == D11 and s["mode"] == "play", 12)
    ok &= check(s["y"] == D11 and 6 in save_list(b, "regions"), "up the forward stairs, past decks 9 and 10, to deck 11: region 6", s)
    (x9, y9), _ = flight_feet("stairs-forward-9-10")
    b.teleport(x9, y9)
    wait(0.3)
    ok &= check(not use_door(b, 9, 74, 1) and "Officer" in alert(b), "deck 9's forward lobby: its doors want the Officer's card", alert(b))
    return ok


def scenario_region6(b):
    """Region 6 (docs/build-plan.md, step 6): Lido, deck 11 from the forward lobby aft and deck 10's
    hallway under the pool: the socks and a wall jump, near-catch 5 from the water and the pool
    draining, the hatch, the trays and their door, the kid (a fright, the dash, the cone), the wet
    patch and its deck chair, the buffet queue, the soft serve machine's swirl, the gull, the
    canister from the cold room, the table with her husband and the sixth book, the cone for
    herself, the hot tub, the chess set, the crates."""
    enter_region6(b)
    ok = True
    W, S = "window.__ship.world", "window.__ship"
    thing = lambda tid: f"{W}.things.find(t => t.id === '{tid}')"
    who = lambda pid: f"{W}.people.byId['{pid}']"
    L = js(b, f"{W}.data.lido")
    pool1, pool2 = L["pools"]
    # The forward lobby, the gym.
    cp = js(b, f"{S}.checkpoints.find(c => c.id === 'cp_gym').x")
    b.teleport(cp - 30, D11)
    b.hold("right", 0.4)
    ok &= check("cp_gym" in save_list(b, "activated"), "the gym's crew door: a checkpoint")
    ok &= check(person(b, "amb_treadmill")["on"] and b.eval(f"!{mover('haz_barbell_11')}.gone"), "the gym's two: a runner on a treadmill, the man with the barbell (`region9.barbell`)")
    s = climb(b, "stairs-midship-11-12", 0.6)
    ok &= check(s["y"] == D11 and "WALL REPAIR" in blocked(b) and b.eval(f"{mover('blk_carpenter')}.state().on"), "the midship flight up: wall repair, and the carpenter", blocked(b))
    ok &= check(js(b, f"{S}.progress.blockLifted('sofa')") and not b.eval(f"{mover('blk_sofa')}.state().on"),
                "the stuck sofa is gone from the midship flight below")
    b.shot("region6-carpenter")
    wait(0.6)
    b.teleport(exact_x(89.19) - 8, D11)
    wait(0.3)
    b.shot("region6-socks")
    b.tap("e")
    wait(0.3)
    ok &= check("socks" in save_list(b, "verbs"), "the grip socks, on the free treadmill's belt")
    ok &= check("socks" in b.eval("window.__ship.hud.state().tools"), "their picture at the HUD's top right (close-ups skipped)",
                b.eval("window.__ship.hud.state().tools"))
    wait(3.2)
    # The chess set.
    b.teleport(L["chessX"] - 20, D11)
    wait(0.3)
    px = js(b, f"{W}.story.pawn.x")
    b.tap("e")
    # (She pushes the black pawn forward one square; the white king falls flat behind the knight; then the chime. The
    # user, 2026-12-05.)
    ok &= check(wait_js(b, f"{W}.story.pawn.x === {px} - 20 && {W}.story.king.frame.name > 0", 3) and "sec_chess" not in save_list(b, "seen"),
                "the giant chess set: she pushes the pawn forward a square, the king starts to fall, no chime yet",
                (js(b, f"{W}.story.pawn.x"), px, js(b, f"{W}.story.king.frame.name")))
    ok &= check(wait_js(b, f"{S}.mode === 'play'", 3) and "sec_chess" in save_list(b, "seen") and js(b, f"{W}.story.king.frame.name") == 8,
                "the king lies flat, then the chime", js(b, f"{W}.story.king.frame.name"))
    b.shot("region6-chess")
    b.tap("e")
    wait(0.5)
    ok &= check(js(b, f"{W}.story.pawn.x") == px - 20 and b.state()["mode"] == "play", "once only: E has nothing more there")
    # Near-catch 5: she comes to him swimming; the kid in the hot tub; the pool drains with her in it.
    ok &= check(person(b, "npc_kid_tub")["on"] and not person(b, "npc_kid")["on"], "the kid is in the hot tub, his cap over its rim")
    # (The pool's scene remade, 2026-11-24, docs/pool-remake-log.md.)
    tubpic = f"{W}.mapPiece('hot-tub', {L['tubX']}, {D11})"
    v = js(b, f"[{who('npc_kid_tub')}.sprite.depth, {tubpic}.depth, {W}.story.tubFront.depth, {W}.story.tubFront.visible, {who('npc_kid_tub')}.sprite.y]")
    ok &= check(v[1] < v[0] < v[2] and v[3] and v[4] > D11 + 15, "he is in it: before its far rim and its water, behind its near wall, right down", v)
    hx = js(b, f"{W}.data.hatchPool.x")
    v = js(b, f"[{W}.pool.shut.obj.visible, {W}.pool.back.obj.visible, {W}.pool.drain.obj.visible, {W}.pool.shut.obj.depth, {S}.DEPTH.poolTank, {S}.DEPTH.poolWater, {W}.story.lever.frame.name]")
    ok &= check(v[0] and not v[1] and v[2] and v[4] < v[3] < v[5] and v[6] == 0,
                "the hatch (shut) and the drain's grate lie on the tank's floor under the water; the lever is armed", v)
    ok &= check(0 < pool1["x1"] - hx < 200 and pool1["x0"] < L["drainX"] < pool1["x1"], "the hatch within view of the aft rim, the grate in the tank", (hx, L["drainX"], pool1))
    v = js(b, f"[{W}.pool.shut.obj.alpha, {W}.pool.drain.obj.alpha, {W}.pool.shutWash.obj.alpha, {W}.pool.drainWash.obj.alpha, {W}.pool.shutWash.obj.visible, {W}.pool.drainWash.obj.visible]")
    ok &= check(v[:2] == [1, 1] and min(v[2:4]) > 0.6 and v[4] and v[5], "under the water both are washed out toward the floor's tiles, not seen through", v)
    line = f"{W}.movers.find(m => m.def && m.def.id === 'haz_line_10a')"
    b.teleport(pool1["x1"] - 230, D11)
    wait(0.5)
    ok &= check(js(b, f"{line}.items.every(i => !i.visible)"), "from deck 11 the laundry line of the balcony under the pool is not shown")
    b.teleport(pool1["x1"] - 230, D11)
    wait(0.8)
    ok &= check(b.state()["mode"] == "swim", "the first pool fills the deck: she swims", b.state())
    # (From the water it is watched, the user, 2026-11-25: it starts where Bumbot and the hot tub behind him are both in
    # the picture; she stops there, comes up out of the water, calls, and is not moved until he is gone.)
    hold_until(b, "right", lambda s: s["mode"] == "scripted", 6)
    b.key("right", False)
    cat = f"{W}.story.poolCat.sprite"
    anim = f"({S}.player.anims.currentAnim && {S}.player.anims.currentAnim.key)"
    x0 = b.state()["x"]
    v = js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.right, {cat}.x, {W}.story.tubAft]")
    ok &= check(v[0] <= v[2] - 24 and v[3] + 12 <= v[1] and x0 < pool1["x1"] - 60,
                "it starts with Bumbot and the whole hot tub behind him in the picture, she well short of the rim", (v, x0))
    ok &= check(js(b, f"{cat}.anims.currentAnim.key") == "bumbot-fish", "he fishes on as she stops", js(b, f"{cat}.anims.currentAnim.key"))
    ok &= check(wait_js(b, f"{S}.swimUp >= 1", 2) and b.state()["y"] == js(b, f"{S}.pool.bottom"),
                "she comes upright, kneeling on the pool's floor, her head out of the water", b.state())
    ok &= check(wait_js(b, f"{anim} === 'her-swim-cry'", 1), "and calls, a hand by her mouth")
    ok &= check(wait_js(b, f"{S}.bubbleUntil > {S}.time.now && {cat}.anims.currentAnim.key === 'bumbot-sit'", 1), "her cry over her; he sits up from his fishing")
    b.shot("region6-call")
    ok &= check(wait_js(b, f"{who('npc_kid_tub')}.sprite.y < {D11 - 5}", 5), "the kid stands up in the hot tub")
    ok &= check(js(b, f"{anim}") == "her-swim-tread", "she watches, bobbing where she is", js(b, f"{anim}"))
    b.shot("region6-beat")
    ok &= check(wait_js(b, f"{cat}.visible && {cat}.depth < {S}.DEPTH.swimmer && {cat}.y > {D11 + 8} && {cat}.x < {pool1['x1']}", 5),
                "squirted into the pool, Bumbot paddles back for the rim, his legs under the water")
    ok &= check(js(b, f"{cat}.x") >= x0 + 36, "he came down in front of her, clear of her arms", (js(b, f"{cat}.x"), x0))
    ok &= check(wait_js(b, f"{W}.story.lever.frame.name > 0 && Math.abs({cat}.x - {L['leverX']}) < 40 && {cat}.y < {D11 - 20}", 6),
                "out, shaken dry, and up onto the lever's grip: it goes over under him")
    b.shot("region6-lever")
    ok &= check(wait_js(b, f"{S}.save.flags.includes('bb5')", 14), "near-catch 5: thrown across the hot tub, he is gone aft", flags(b))
    last = js(b, f"{W}.story.leverLay.frames") - 1
    ok &= check("drain" in flags(b) and js(b, f"{W}.story.lever.frame.name") == last, "the drain's lever is thrown")
    ok &= check(wait_js(b, f"{S}.pools.length === 3 && {S}.pools[0].y > {D11 + 8}", 4), "the water sinks", js(b, f"{S}.pools.map(p => p.y)"))
    ok &= check(js(b, f"{W}.pool.puddles.obj.alpha") == 0, "no puddles yet: they show only as the last of it goes", js(b, f"{W}.pool.puddles.obj.alpha"))
    st = b.state()
    ok &= check(st["mode"] == "swim" and st["x"] == x0 and js(b, f"{S}.swimUp") == 1 and js(b, f"{anim}") == "her-swim-tread",
                "she is hers again where she stopped, still upright in the water as it starts to sink", (st, x0))
    ok &= check(wait_js(b, f"{S}.mode === 'play' && {S}.player.y === {D11 + 32}", 8), "the water gone, she stands in the empty tank", b.state())
    wait(0.2)
    ok &= check(js(b, f"{S}.herDropPx()") == 6, "her picture 5 px lower there, on the floor's strip of tiles", js(b, f"{S}.herDropPx()"))
    # (Her feet find the floor while the last of the water is still going.)
    ok &= check(wait_js(b, f"!{W}.pool.shutWash.obj.visible && !{W}.pool.drainWash.obj.visible && {W}.pool.shut.obj.alpha === 1", 5), "the last water gone, the hatch and the grate are clear")
    b.shot("region6-drained")
    ok &= check(not person(b, "npc_kid_tub")["on"] and person(b, "npc_kid")["on"], "the kid has left the hot tub for the aft pool deck")
    # The hatch in the tank's floor; deck 10's hallway: the trays outside a "Do Not Disturb" door.
    b.teleport(hx - 40, D11 + 32)
    wait(0.3)
    hold_until(b, "right", lambda s: abs(s["x"] - hx) < 12, 3)
    wait(0.2)
    ok &= check("thing:hatch_pool" in js(b, f"JSON.stringify({S}.highlight.state())"), "at the hatch it pulses", js(b, f"JSON.stringify({S}.highlight.state())"))
    b.tap("e")
    ok &= check(wait_js(b, f"{W}.pool.back.obj.visible && !{W}.pool.shut.obj.visible && {S}.save.flags.includes('pool_hatch')", 3),
                "E: she heaves its lid up against the tank's wall")
    ok &= check(wait_js(b, f"{S}.player.isCropped && {S}.player.y > {D11 + 40} && {W}.pool.lip.obj.depth > {S}.player.depth && {W}.pool.back.obj.depth < {S}.player.depth", 4),
                "and goes down its ladder: before the lid, behind the hatch's near edge")
    b.shot("region6-hatch")
    s = hold_until(b, [], lambda s: s["mode"] == "play" and s["y"] == D10, 8)
    ok &= check(s["y"] == D10 and abs(s["x"] - hx) < 4 and js(b, f"{W}.pool.ceilOpen.visible && !{W}.pool.ceilShut.visible && !{S}.player.isCropped && {S}.herDropPx() === 1"),
                "out of the hallway's ceiling panel, onto deck 10's carpet, her picture where it always is", s)
    trays = js(b, f"{W}.data.ents.find(e => e.kind === 'trays')")
    # (2026-11-18: one tray, run onto, ridden off down the hallway (3); the door opens after on the
    # guest looking after her.)
    tr = mover("haz_trays_10m")
    hold_until(b, "right", lambda s: js(b, f"!!{tr}.riding") or s["mode"] != "play", 5)
    ok &= check(js(b, f"!!{tr}.riding") and "Whoops" in alert(b), "running onto the tray, she rides it off down the hallway", alert(b))
    b.shot("region6-trays")
    ok &= check(wait_js(b, f"{mover('haz_dnd_10m')}.busy", 5), "and its door opens on the guest looking after her")
    ok &= check(wait_js(b, "window.__ship.mode === 'play'", 8) and "trays_10m" in flags(b), "she comes back at a checkpoint", b.state())
    ok &= check(js(b, f"{S}.tangerines.some(t => t.id === 'tan_10_tray')"), "a tangerine has rolled out from among the trays")
    b.teleport(trays["x0"] - 42, D10)
    wait(0.6)
    b.key("right", True)
    wait(0.2)
    b.key("space", True)
    wait(0.35)
    b.key("space", False)
    wait(0.75)
    b.key("right", False)
    wait(0.6)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["x"] > trays["x1"] and js(b, f"{mover('haz_trays_10m')}.armed"), "a jump clears the trays", s)
    ok &= check(all(js(b, f"!!{mover(m)}") for m in ("haz_swing_10m", "haz_sprinkler_10m", "haz_dnd_10m2")), "further aft: a swinging door, a sprinkler, another door not to knock at")
    b.teleport(exact_x(110) + 16, D10)
    wait(0.4)
    b.tap("e")
    wait(0.3)
    ok &= check(door_open(b, "part-door-10-110"), "the hallway's lobby door opens from inside")
    # Back on deck 11. The hot tub's canopy: a second press of jump in the air beside its post no longer kicks her up it
    # (the wall jump is gone, 2026-12-03), nor do ↑ and Space climb it (the user: her head went through deck 12's
    # floor); its tangerine is reached from above, ↓ through deck 12's walk (`falls`: here, deck 12 would open region 8).
    post = exact_x(131.03)
    b.teleport(post + 11, D11)
    wait(0.4)
    b.key("space", True)
    wait(0.2)
    b.key("space", False)
    wait(0.05)
    b.tap("space")
    wait(1.0)
    s = b.state()
    ok &= check(s["y"] == D11 and s["mode"] == "play", "a second press in the air by the canopy's post: no kick, back on the floor", s)
    s = climb_post(b, 131.03, 1, D11)
    ok &= check(s["y"] == D11 and s["mode"] == "play", "no climb up the canopy's post", s)
    # The hot tub.
    b.teleport(L["tubX"] - 10, D11)
    wait(0.5)
    b.tap("e")
    # (Her own clips since 2026-12-05: a key counts once she has soaked a moment, `soaking.from`; region6.tub has the rest.)
    ok &= check(wait_js(b, f"{W}.story.soaking && {S}.time.now > {W}.story.soaking.from", 6), "E at the hot tub: she gets in", b.state())
    b.shot("region6-hottub")
    b.tap("space")
    ok &= check(wait_js(b, f"{S}.mode === 'play'", 4) and "sec_hottub" in save_list(b, "seen"), "and out again at a key")
    # The second pool; the attendant's hut on its aft rim.
    b.teleport(pool2["x1"] - 70, D11)
    wait(0.8)
    b.hold("right", 0.5)
    b.key("right", True)
    b.tap("space")
    wait(1.2)
    b.key("right", False)
    wait(0.2)
    ok &= check(b.state()["y"] == D11 and "cp_pool" in save_list(b, "activated"), "out of the second pool at the pool attendant's hut: a checkpoint", b.state())
    # The kid: his jet; the dash sends him off.
    kid = who("npc_kid")
    ok &= check(person(b, "riv_loungers")["on"], "the security officer on his knees at a lounger")
    b.eval(f"{kid}.x = {L['kidA'] + 190}; {kid}.dir = -1; {kid}.mode = 'patrol'; {kid}.nextSquirt = 0; {kid}.pauseUntil = 0")
    b.teleport(L["kidA"] + 70, D11)
    ok &= check(scared(b, "Aaah", 4), "in front of the kid within four metres: splashed", alert(b))
    wait(0.3)
    ok &= check(js(b, f"{S}.worldLayer.list.some(o => (o.anims?.currentAnim?.key || '').startsWith('gags-sprinkler'))"),
                "the wet gag (16's), whatever she carries (1.2a)", js(b, f"{S}.worldLayer.list.filter(o => (o.anims?.currentAnim?.key || '').startsWith('gags')).map(o => o.anims.currentAnim.key).join(',')"))
    b.shot("region6-kid")
    ok &= check(wait_js(b, "window.__ship.mode === 'play'", 8) and abs(b.state()["x"] - js(b, f"{S}.checkpoints.find(c => c.id === 'cp_pool').x")) < 30,
                "and back at the hut", b.state())
    b.eval(f"{S}.save.tangerines += 2; {S}.refreshHud()")
    b.eval(f"{kid}.x = {L['kidA'] + 190}; {kid}.dir = -1; {kid}.mode = 'patrol'; {kid}.nextSquirt = {S}.time.now + 1500; {kid}.pauseUntil = 0")
    b.teleport(L["kidA"] + 70, D11)
    wait(0.15)
    b.tap("d")
    wait(0.4)
    ok &= check(js(b, f"{kid}.mode") in ("flee", "hide"), "her shout sends him running to the far end", js(b, f"{kid}.mode"))
    wait(3.0)
    ok &= check(b.state()["mode"] == "play" and js(b, f"{kid}.mode") == "hide", "where he keeps his back turned", js(b, f"{kid}.mode"))
    wait(7.5)
    # The wet patch and its deck chair.
    wet = js(b, f"{W}.data.ents.find(e => e.kind === 'wet')")
    b.eval(f"{kid}.gone = true; {W}.refresh()")
    b.teleport(wet["x0"] - 60, D11)
    wait(0.3)
    b.hold("right", 0.6)
    x1 = b.state()["x"]
    wait(0.3)
    ok &= check(abs(b.state()["x"] - x1) < 12 and b.state()["mode"] == "play", "in the grip socks the wet tiles hold her", (x1, b.state()))
    b.teleport(wet["x0"] - 60, D11)
    b.eval(f"{S}.save.verbs = {S}.save.verbs.filter(v => v !== 'socks')")
    wait(0.4)
    b.hold("right", 0.55)
    x1 = b.state()["x"]
    wait(0.2)
    ok &= check(b.state()["x"] - x1 > 18, "without them she slides on across them", (x1, b.state()))
    ok &= check(scared(b, "Oops", 2), "and she slides into the deck chair standing at its end: bumped", alert(b))
    # (7a, head on with none on her: face first onto it, and she sleds on it the way she dived.)
    sled = "(() => { const g = window.__ship.worldLayer.list.find(o => o.anims && o.anims.currentAnim && o.anims.currentAnim.key === 'gags-sledge'); return g ? Math.round(g.x) : null; })()"
    x0s = js(b, sled)
    wait(1.4)
    x1s = js(b, sled)
    ok &= check(x0s is not None and x1s is not None and 15 < x1s - x0s and x1s <= wet["x1"] + 14,
                "head on: face first onto the chair, she sleds on it aft, short of the palm", (x0s, x1s, wet["x1"]))
    b.shot("region6-wet")
    wait_js(b, "window.__ship.mode === 'play'", 8)
    wait(2.5)
    b.teleport(wet["x0"] - 60, D11)
    wait(0.4)
    b.key("right", True)
    wait(0.94)
    b.key("space", True)
    wait(0.3)
    b.key("space", False)
    wait(0.8)
    b.key("right", False)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["x"] > wet["x1"], "a jump clears the chair", s)
    # From aft, past the chair onto the tiles: she slides forward, away from it, and nothing trips her.
    wait(1.0)
    b.teleport(wet["chairX"] + 40, D11)
    wait(0.4)
    b.key("left", True)
    hold_until(b, [], lambda s: s["x"] < wet["x1"] - 10, 2)
    b.key("left", False)
    wait(1.2)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["x"] < wet["x0"] + 10, "from aft she slides forward across it, the chair behind her", s)
    b.eval(f"{S}.progress.learn('socks'); {kid}.gone = false; {W}.refresh()")
    wait(3.3)
    # The Garden Cafe: the queue.
    q = js(b, f"{W}.data.ents.find(e => e.kind === 'queue')")
    line = lambda: sorted(js(b, f"{W}.people.list.filter(p => p.id.startsWith('haz_queue') && p.blocking).map(p => Math.round(p.x))"))
    # (Someone walking with room ahead of them, none of the line stopping at a stall meanwhile: their stops are random, `region6.buffet`.)
    end = now() + 30
    while now() < end and not [x for x in line() if q["x0"] + 260 < x < q["x1"] - 80]: wait(0.1)
    b.eval(f"{mover('haz_queue')}.people.forEach(p => {{ p.stops = []; }}); 1")
    b.teleport([x for x in line() if q["x0"] + 260 < x < q["x1"] - 80][0] - 80, D11)
    b.hold("right", 1.4)
    s = b.state()
    # (Held at someone's back: whoever is next ahead of her is within a step.)
    ok &= check(s["mode"] == "play" and any(0 < x - s["x"] < 30 for x in line()), "the buffet queue holds her back: no fright", (s, line()))
    b.shot("region6-queue")
    hops = 0
    while b.state()["x"] < q["x1"] + 20 and hops < 30:
        b.hold(["right", "space"], 0.55)
        b.hold("right", 0.2)
        hops += 1
    ok &= check(b.state()["x"] > q["x1"] and b.state()["mode"] == "play", "hopped one by one, she is past it", (hops, b.state()))
    # The cold room: the ice cream mix stands there from the start (the user, 2026-12-17).
    door = js(b, f"{W}.rooms.coldroom.door")
    cold = js(b, f"{W}.rooms.coldroom.def.x0")
    b.teleport(door, D11)
    b.tap("e")
    wait(1.0)
    ok &= check(route(b) == "coldroom", "the cold room, with the Housekeeping card", route(b))
    ok &= check(js(b, f"{W}.shown({thing('item_canister')})"), "the ice cream mix on its shelf, from the start")
    b.shot("region6-coldroom")
    b.teleport(door, D11, "coldroom")
    b.tap("e")
    wait(1.0)
    # The aft lobby: the fans on the stairs.
    s = climb(b, "stairs-aft-11-12", 0.6)
    ok &= check(s["y"] == D11 and b.eval("window.__ship.lastBlocked?.shrug") and b.eval(f"{mover('blk_fan_c11')}.state().visible") and person(b, "blk_fan_a")["on"],
                "the aft flight up: a fan sitting on it, waiting for the Sports Bar", b.eval("window.__ship.lastBlocked"))
    ok &= check(b.eval(f"{mover('sportsbar')}.state()") == {"open": False, "shown": ["closed"], "waitress": False}, "the bar is closed", b.eval(f"{mover('sportsbar')}.state()"))
    b.shot("region6-fans")
    wait(0.6)
    # The Great Outdoors: the machine. A short swirl, too long a one, and a proper one.
    ok &= check(person(b, "npc_husband")["on"] and not js(b, f"{who('npc_husband')}.bubbleItems[0].visible"), "her husband at the first table, by the machine")

    def swirl(sec):
        b.teleport(L["machineX"] - 14, D11)
        wait(0.4)
        # (E held `sec` s from when it fills: she crouches with her cone first.)
        b.key("e", True)
        if wait_js(b, f"!!({W}.story.swirl && {W}.story.swirl.ready)", 1.5): wait(sec)
        b.key("e", False)
        wait(0.35)
        return js(b, f"{W}.story.lastSwirl")

    # Empty from the start (the user, 2026-12-17): E at it, and the mix's can in its bubble; no cone yet.
    swirl(1.5)
    ok &= check(carrying(b) is None and b.state()["mode"] == "play" and js(b, f"{W}.story.mWish.visible") and js(b, f"{W}.story.mWish.opts.icon") == "canister",
                "the machine is empty before the first cone: its bubble the mix's can")
    b.shot("region6-empty")
    b.teleport(L["husbandX"] - 40, D11)
    wait(0.5)
    ok &= check(js(b, f"{who('npc_husband')}.bubbleItems[0].visible") and js(b, f"{who('npc_husband')}.bubbleItems[1].texture.key") == "pict-softserve",
                "her husband's bubble: an ice cream, from the start")
    b.teleport(L["husbandX"] - 30, D11)
    wait(0.3)
    b.tap("e")
    wait(0.3)
    ok &= check("wave" in (js(b, f"{who('npc_husband')}.sprite.anims.currentAnim?.key") or ""), "E at him: he waves")
    b.shot("region6-husband")
    b.teleport(door, D11)
    b.tap("e")
    wait(1.0)
    b.teleport(cold + 150, D11, "coldroom")
    wait(0.3)
    b.tap("e")
    wait(0.3)
    ok &= check(carrying(b) == "canister", "the ice cream mix's canister, from the cold room's shelf", carrying(b))
    y0 = b.state()["y"]
    b.hold("space", 0.3)
    ok &= check(b.state()["y"] == y0, "too heavy to hop with")
    b.teleport(door, D11, "coldroom")
    b.tap("e")
    wait(1.0)
    b.teleport(L["machineX"] - 14, D11)
    wait(0.3)
    b.tap("e")
    wait(1.0)
    b.shot("region6-pour")
    ok &= check(wait_flag(b, "refilled", 6) and carrying(b) is None, "poured into the machine: it has mix for good", flags(b))
    c0 = b.eval("(c => [c.whirr ?? 0, c.whirrDown ?? 0])(window.__sfx.counts)")
    ok &= check(swirl(0.9) == "stub" and carrying(b) == "stub", "E let go early: a stub", carrying(b))
    c1 = b.eval("(c => [c.whirr ?? 0, c.whirrDown ?? 0])(window.__sfx.counts)")
    ok &= check(c1[0] - c0[0] == 1 and c1[1] - c0[1] == 1, "its motor one held sound while E is held, and its run-down at the let-go", (c0, c1))
    b.eval(f"{kid}.x = {L['kidA'] + 120}; {kid}.mode = 'patrol'")
    b.teleport(L["kidA"] + 90, D11)
    wait(0.5)
    ok &= check(js(b, f"{kid}.pose") == "stand" and js(b, f"{kid}.bubbleItems[0].visible"), "with a cone in her hands the kid waits for it, his bubble a soft serve")
    b.tap("e")
    wait(3.2)
    ok &= check("kid_fed" not in flags(b) and carrying(b) is None and b.state()["mode"] == "play", "a stub: he drops it on the deck", flags(b))
    ok &= check(wait_js(b, f"{W}.foodGulls.gull_pool.grabbed === 1", 3), "and a pool gull is down for it and off with it")
    b.shot("region6-stub")
    b.eval(f"{kid}.nextSquirt = {S}.time.now + 60000")
    ok &= check(swirl(3.2) == "toppled" and carrying(b) is None, "held too long: it goes over")
    ok &= check(wait_js(b, f"{W}.foodGulls.gull_go.grabbed === 1", 2), "and the gull is down for it and off with it")
    b.shot("region6-toppled")
    ok &= check(wait_js(b, f"{W}.foodGulls.gull_go.state === 'idle'", 12), "back on its rail after a while")
    ok &= check(wait_js(b, f"{W}.foodGulls.gull_go.birds[0].sprite.depth < 3.1", 4), "and behind the door's open leaf there (the user, 2026-12-15)",
                js(b, f"{W}.foodGulls.gull_go.birds[0].sprite.depth"))
    ok &= check(swirl(1.75) == "cone" and carrying(b) == "cone", "let go in the green: a proper cone", carrying(b))
    b.shot("region6-cone")
    ok &= check(0.5 < js(b, f"{W}.carryBox.left()") < 1, "and it is melting")
    # Standing about with it in the open: the gull has it.
    ok &= check(wait_js(b, f"{W}.foodGulls.gull_go.state === 'mark'", 6), "it hangs over the spot she is at")
    ok &= check(wait_js(b, f"!{W}.carry", 4) and js(b, f"{W}.foodGulls.gull_go.stolen") == 1 and b.state()["mode"] == "play", "then the gull has her cone: no fright")
    b.shot("region6-gull")
    wait(1.2)
    # Another; through the queue with it (they let crew with a tray by); to the kid.
    ok &= check(swirl(1.75) == "cone" and carrying(b) == "cone", "another cone")
    b.teleport(q["x1"] + 60, D11)
    wait(0.3)
    s = hold_until(b, "left", lambda s: s["x"] < q["x0"] - 20, 12)
    ok &= check(s["x"] < q["x0"] and carrying(b) == "cone", "the queue turns aside for crew with a tray", (s, carrying(b)))
    b.eval(f"{kid}.x = {L['kidA'] + 120}; {kid}.mode = 'patrol'")
    b.teleport(L["kidA"] + 90, D11)
    wait(0.5)
    b.tap("e")
    wait(1.2)
    b.shot("region6-kid-eats")
    k = js(b, f"[{kid}.state, Math.round({kid}.x)]")
    ok &= check(b.state()["mode"] == "play" and k[0] == "acting" and abs(b.state()["x"] - k[1]) >= 20,
                "the cone in his hand, she is free, a step from him, while he eats", (b.state(), k))
    ok &= check(wait_flag(b, "kid_fed", 8) and carrying(b) is None, "a proper cone for the kid: he eats it", flags(b))
    ok &= check(js(b, f"{W}.foodGulls.gull_pool.off()"), "from now on he keeps the gulls off the pool deck")
    wait(3.0)
    ok &= check(b.state()["mode"] == "play", "and never squirts her again", b.state())
    # (It never runs empty again.)
    # A proper cone, and the table with him.
    ok &= check(swirl(1.75) == "cone" and carrying(b) == "cone", "a cone again")
    b.teleport(L["husbandX"] - 30, D11)
    wait(0.4)
    ok &= check(js(b, f"{who('npc_husband')}.bubbleItems[1].texture.key") == "pict-softserve", "his bubble still an ice cream: not fed yet")
    b.tap("e")
    wait(3.0)
    b.shot("region6-table")
    ok &= check(wait_flag(b, "table", 12), "E with it: she sits down with him, and they eat looking at the wake", flags(b))
    ok &= check(js(b, f"{S}.save.books['1']") == "held", "he gives her the first book, Atomic Habits")
    ok &= check(js(b, f"{thing('pic_cucina')}.items[0].visible"), "their photo is on La Cucina's wall now")
    b.shot("region6-picture")
    wait_js(b, f"{S}.mode === 'play'", 10)
    wait(0.3)
    ok &= check(not js(b, f"{who('npc_husband')}.bubbleItems[0].visible"), "his first ice cream eaten, his bubble is gone")
    # Every perfect cone while he is at his table: they sit down together again; his book only the first time.
    wait_js(b, f"{S}.mode === 'play'", 10)
    ok &= check(swirl(1.75) == "cone" and carrying(b) == "cone", "another cone: hers to carry while he is at his table", carrying(b))
    b.eval(f"(w => {{ w.__hands = 0; const o = w.handOver.bind(w); w.handOver = (...a) => (w.__hands++, o(...a)); }})({W})")
    b.teleport(L["husbandX"] - 30, D11)
    wait(0.4)
    b.tap("e")
    ok &= check(wait_js(b, f"{S}.mode === 'scripted'", 3) and wait_js(b, f"{S}.mode === 'play'", 16) and carrying(b) is None,
                "E with it: they eat together again", b.state())
    ok &= check(js(b, f"{W}.__hands") == 0 and js(b, f"{S}.save.books['1']") == "held", "no second book")
    # With him away from his table (from the catch on, after the ending too), a cone is hers: eaten where she stands. (The flag
    # set in the save alone, so that the finale's scenes do not start.)
    b.eval(f"{S}.save.flags.push('catch')")
    swirl(1.75)
    wait(0.5)
    ok &= check(b.state()["mode"] == "scripted" and carrying(b) is None, "him away: a cone for herself, eaten where she stands", b.state())
    b.shot("region6-herself")
    ok &= check(wait_js(b, f"{S}.mode === 'play'", 5) and "sec_cone" not in save_list(b, "seen"), "and done (not a secret: nothing recorded)")
    b.eval(f"{S}.save.flags = {S}.save.flags.filter(f => f !== 'catch')")
    # The crates behind the service station.
    crates = js(b, f"{thing('haz_crates_11')}.x")
    b.eval(f"{S}.save.tangerines += 1; {S}.refreshHud()")
    b.teleport(crates - 90, D11)
    wait(0.3)
    b.tap("d")
    b.hold("right", 0.9)
    ok &= check("haz_crates_11" in save_list(b, "broken") and js(b, f"{S}.tangerines.some(t => t.id.startsWith('tan_11_crates'))"),
                "the dash goes through the crates: two tangerines were behind them", save_list(b, "broken"))
    wait(0.5)
    return ok


def scenario_region6__crates(b):
    """Crates broken from above (the user, 2026-12-17: "A jump/fall on top of a tangerine crate must break it like a dash does",
    "There's no feedback", "One crate at a time", and the plain ones too, empty): the galley's, deck 11's two, deck 5's two
    of wine. She stands on the lid a moment, it gives way and she sinks through it (not "explode under her feet"); one
    crate a landing, the next holds her until she jumps again; their tangerines on the floor, inside the room; the wine's
    none, its dolly left. The dash takes a stack whole. Walked into, they stand; luggage she still stands on."""
    S = "window.__ship"
    ok = True
    B = lambda i: f"{S}.world.breakables.find(t => t.id === '{i}')"
    sets = ((("sec_crate_galley",), "tan_5_galley", 2, "galley", floor_y(5)),
            (("haz_crates_11_top", "haz_crates_11"), "tan_11_crates", 2, "inside", D11),
            (("haz_wine_5_top", "haz_wine_5"), "none", 0, "inside", floor_y(5)))
    quiet = f"{S}.scareContact = () => {{}}"
    for ids, tid, count, route, fl in sets:
        b.open("?reset&play&cards=all")
        x = b.eval(f"{B(ids[0])}.x")
        walls = b.eval(f"(r => r ? [r.x0, r.x0 + r.width] : [0, 1e6])({S}.world.rooms['{route}']?.def)")
        bad = []
        for off, face in ((-7, "left"), (7, "right"), (0, "left")):
            b.open("?reset&play&cards=all")
            b.eval(quiet)
            top = b.eval(f"{B(ids[0])}.zone.body.top")
            # (Straight down on it, facing either way.)
            b.eval(f"{S}.spawnAt({{x: {max(walls[0] + 10, x + off)}, y: {top} - 40, route: '{route}'}}); {S}.player.setFlipX({'true' if face == 'left' else 'false'})")
            for n, cid in enumerate(ids):
                lid = b.eval(f"{B(cid)}.zone.body.top")
                down = wait_js(b, f"{S}.world.stomp?.t.id === '{cid}'", 1.5)
                wait(0.05)
                held = b.eval(f"[{S}.player.y, {S}.player.x, !!{B(cid)}.done]")
                burst = wait_js(b, f"{B(cid)}.done", 0.4)
                # (Through it, never up off it, onto the next one's lid or the floor, and that one whole while she stands there.)
                tops = []
                for _ in range(12):
                    wait(0.1)
                    tops.append(b.state()["y"])
                last = n + 1 == len(ids)
                on = fl if last else b.eval(f"{B(ids[n + 1])}.zone.body.top")
                under = False if last else b.eval(f"!!{B(ids[n + 1])}.done")
                if not down or abs(held[0] - lid) > 0.6 or held[2] or not burst or under or min(tops) < lid - 1 or abs(tops[-1] - on) > 1 or b.state()["mode"] != "play":
                    bad.append((cid, off, face, down, held, lid, burst, under, tops))
                if not last:
                    b.tap("space", 0.1)
            wait(1.3)
            tans = b.eval(f"{S}.tangerines.filter(t => t.id.startsWith('{tid}') && t.sprite.active).map(t => [Math.round(t.sprite.x), Math.round(t.sprite.y)])")
            got = b.eval(f"{S}.save.collected.filter(i => i.startsWith('{tid}')).length")
            s = b.state()
            if len(tans) + got != count or any(not walls[0] + 6 < q[0] < walls[1] - 6 or abs(q[1] - fl) > 4 for q in tans) or abs(s["y"] - fl) > 1 or s["mode"] != "play":
                bad.append(("after", off, face, tans, got, s))
        ok &= check(not bad, f"{ids[0]}: each landing: the lid holds a moment, that crate alone gives way and she is let down onto what is under it; {count} tangerines on the floor", bad)
        b.open("?reset&play&cards=all")
        b.eval(quiet)
        b.teleport(x + 60, fl, route)
        b.hold("left", 1.0)
        ok &= check(b.eval(f"!{B(ids[-1])}.done && {S}.player.x > {x}"), "  walked into, it stands in her way", b.state())
        b.eval(f"{S}.save.tangerines = 3")
        b.teleport(x + 60, fl, route)
        b.key("left", True); wait(0.05)
        b.tap("d"); wait(0.5); b.key("left", False)
        ok &= check(all(i in save_list(b, "broken") for i in ids), "  her dash goes through, all of it", save_list(b, "broken"))
    # With real keys, and a load.
    b.open("?reset&play&cards=all")
    b.eval(f"{quiet}; {S}.world.carryBox.start('lunch')")
    x = b.eval(f"{B('haz_wine_5')}.x")
    b.teleport(x + 60, floor_y(5)); wait(0.2)
    b.key("left", True); wait_js(b, f"{S}.player.x < {x + 34}", 2); b.tap("space"); wait_js(b, f"{S}.world.stomp", 1.5); b.key("left", False)
    ok &= check(wait_js(b, f"{S}.save.broken.includes('haz_wine_5_top')", 1), "a jump onto the wine with the lunch: the upper crate broken", save_list(b, "broken"))
    b.shot("crate-from-above")
    wait(1.5)
    ok &= check(carrying(b) == "lunch" and b.state()["mode"] == "play", "  and the lunch still on her tray", (carrying(b), b.state()))
    # The luggage on deck 4 is no crate.
    b.open("?reset&play")
    L = B("haz_luggage_4")
    lx, ltop, ly = b.eval(f"[{L}.x, {L}.zone.body.top, {L}.y]")
    b.eval(f"{quiet}; {S}.spawnAt({{x: {lx}, y: {ltop} - 20, route: 'inside'}})")
    wait(0.8)
    ok &= check(b.eval(f"!{L}.done") and b.state()["y"] < ly - 4, "the stacked luggage holds her as it did", b.state())
    ok &= check(not b.errors, "no errors", b.errors[-3:])
    return ok


def scenario_region6__toss(b):
    """E with an ice cream and nothing there to use it on (the user, 2026-12-17): she tosses it down and can fill another; a stub at the machine too; not a step short of a shut
    door, of the kid or of her husband, who get it at the next E; a door's E still the door's; any other load stays in her hands."""
    S = "window.__ship"
    W = f"{S}.world"
    ok = True
    b.open("?reset&play&at=icecream&regions=8&did=bb5,refilled", start=None)
    wait(1.0)
    L = js(b, f"(L => ({{ x: L.machineX, y: L.y, him: {W}.people.byId.npc_husband.x }}))({W}.story.L)")
    take = lambda kind: b.eval(f"{W}.carryBox.take('{kind}'); 1")
    for kind in ("cone", "stub"):
        b.teleport(L["x"] - 8, L["y"])
        take(kind)
        wait(0.3)
        b.tap("e")
        wait(0.2)
        ok &= check(carrying(b) is None and b.state()["mode"] == "play" and not b.eval(f"{S}.lastMishap?.id"), f"E at the machine with a {kind}: down on the floor, no more")
    b.key("e", True)
    ok &= check(wait_js(b, f"!!({W}.story.swirl && {W}.story.swirl.ready)", 2), "and the next E fills another")
    b.key("e", False)
    wait(0.6)
    b.eval(f"{W}.carryBox.drop(); 1")
    door = b.eval(f"{S}.bulkheads.filter(k => k.floor === {L['y']} && !k.open && k.x > 7000 && k.x < {L['x']}).map(k => k.x).sort((p, q) => q - p)[0]")
    b.teleport(door + 45, L["y"])
    take("cone")
    wait(0.3)
    b.tap("e")
    wait(0.2)
    ok &= check(carrying(b) == "cone", "E a step short of a shut door: still hers")
    b.teleport(door + 14, L["y"])
    wait(0.3)
    b.tap("e")
    wait(0.3)
    ok &= check(carrying(b) == "cone" and b.eval(f"{S}.bulkheads.some(k => k.x === {door} && k.open)"), "at the door: it opens, the cone still hers")
    b.teleport(L["him"] - 80, L["y"])
    wait(0.3)
    b.tap("e")
    wait(0.2)
    ok &= check(carrying(b) == "cone", "a step short of her husband: still hers")
    b.eval(f"{W}.carryBox.take('coffee'); 1")
    b.teleport(door + 200, L["y"])
    wait(0.3)
    b.tap("e")
    wait(0.2)
    return ok & check(carrying(b) == "coffee", "a coffee stays in her hands", carrying(b))


def scenario_region6__meters(b):
    """The Great Outdoors' two bars, the ice cream's and the coffee's (the user, 2026-12-07): grey, green, red, 28/6/6 px. Let
    go in the red, or the bar full to the top: the cone falls, or she is burnt; in the red with E still held, nothing yet. She
    crouches with the cone in her hands; it falls ice cream first, and the gull pulls the cone out of its splat."""
    S = "window.__ship"
    W = f"{S}.world"
    ok = True
    b.open("?reset&play&at=icecream&regions=8&did=refilled")
    wait(1.0)
    x = js(b, f"{W}.story.L.machineX")
    crouch = js(b, f"{S}.cache.json.get('her-meta').anims['carry-crouch']")
    for side, name in ((14, "from aft"), (-14, "from forward")):
        wait_js(b, f"{W}.foodGulls.gull_go.state === 'idle'", 14)
        took = js(b, f"{W}.foodGulls.gull_go.grabbed ?? 0")
        b.teleport(x + side, D11)
        wait(0.4)
        b.key("e", True)
        ok &= check(wait_js(b, f"!!({W}.story.swirl && {W}.story.swirl.ready)", 2) and js(b, f"{S}.player.frame.name") == crouch[2],
                    f"{name}: she crouches with a cone in her hands", js(b, f"{S}.player.frame.name"))
        wait_js(b, f"!{W}.story.swirl || {W}.story.swirl.k > 0.92", 4)
        ok &= check(js(b, f"!!{W}.story.swirl"), "in the red with E still held: nothing yet")
        b.key("e", False)
        ok &= check(wait_js(b, f"{W}.story.lastSwirl === 'toppled' && !{W}.carry && {S}.mode === 'play'", 2), "let go in the red: it goes over")
        fallen = f"{S}.children.list.concat(...{S}.children.list.map(c => c.list ?? [])).filter(c => c.texture?.key === 'cone-fall')"
        ok &= check(wait_js(b, f"({W}.foodGulls.gull_go.grabbed ?? 0) === {took + 1}", 3), "the gull pulls its cone out")
        ok &= check(js(b, f"{fallen}.map(c => [Number(c.frame.name), Math.sign(c.x + c.width / 2 - {x + 3})])") == [[17, -1 if side > 0 else 1]],
                    "its splat left on the deck, on the side away from her", js(b, f"{fallen}.map(c => [c.frame.name, c.x])"))
        ok &= check(wait_js(b, f"{fallen}.length === 0", 4), "and it fades")
    wait_js(b, f"{W}.foodGulls.gull_go.state === 'idle'", 14)
    # The coffee: the grey, the green, the red.
    src = js(b, f"{W}.things.find(t => t.id === 'src_coffee').x")
    for to, what in (("short", "let go in the grey: a cup not full"), ("full", "in the green: a full one")):
        b.teleport(src - 6, D11)
        wait(0.4)
        ok &= check(pour_coffee(b, to), what, carrying(b))
        b.eval(f"{W}.carryBox.give()")
        wait(0.2)
    for to, what in (("red", "let go in the red: she is burnt"), ("over", "to the top: the same")):
        b.eval(f"{S}.lastMishap = null")
        b.teleport(src - 6, D11)
        wait(0.4)
        ok &= check(pour_coffee(b, to) and wait_js(b, f"{S}.lastMishap?.id === '34'", 2), what, js(b, f"{S}.lastMishap"))
        wait_js(b, f"{S}.mode === 'play'", 12)
        wait(1.0)
    return ok


def scenario_deliveries__bars(b):
    """The bars of what melts, cools or sways in her hands (src/loadbar.js; the user, 2026-12-07): under her, each in its own
    holder; a drink's colour from hot to cold, an ice cream's from cold to hot, the cake's from green to red; none for a load
    that does not run out, nor for none."""
    S = "window.__ship"
    W = f"{S}.world"
    bar = f"{W}.loadBar"
    ok = True
    # (Red over blue: how warm a colour is. Green over red: how safe.)
    warm = f"(t => (t >> 16) - (t & 255))({bar}.shown.tone)"
    safe = f"(t => ((t >> 8) & 255) - (t >> 16))({bar}.shown.tone)"
    for kind, name, ms, measure, way, what in (("cone", "icecream", 45000, warm, 1, "from cold to hot"), ("coffee", "coffee", 50000, warm, -1, "from hot to cold"),
                                               ("tea", "tea", 45000, warm, -1, "from hot to cold"), ("cake", "cake", None, safe, -1, "from green to red")):
        b.open(f"?reset&play&at=buffet&carry={kind}")
        wait(0.5)
        got = js(b, f"[{bar}.shown?.name, {bar}.holder.visible, {bar}.holder.x + {bar}.holder.displayWidth / 2, {bar}.holder.y, {bar}.holder.y + {bar}.holder.displayHeight]")
        ok &= check(got[0] == name and got[1] and abs(got[2] - 480) <= 2 and got[3] > 360 and got[4] < 540, f"{kind}: its bar under her, in the dark of the deck below", got)
        seen = []
        for left in (0.98, 0.5, 0.06):
            b.eval(f"{W}.carryBox.lean = {1 - left}" if ms is None else f"{W}.carryBox.until = {S}.time.now + {left * ms}")
            wait(0.03)
            seen.append(js(b, measure))
        ok &= check(way * seen[0] < way * seen[1] < way * seen[2], f"{kind}: its colour {what}", seen)
    b.open("?reset&play&at=buffet&carry=lunch")
    wait(0.5)
    ok &= check(not js(b, f"{bar}.holder.visible") and not js(b, f"{bar}.fill.visible"), "a load that does not run out: no bar")
    b.eval(f"{W}.carryBox.drop(); {W}.carryBox.take('cone')")
    wait(0.1)
    ok &= check(js(b, f"{bar}.holder.visible"), "a cone in her hands: its bar")
    b.eval(f"{W}.carryBox.give()")
    wait(0.1)
    ok &= check(not js(b, f"{bar}.holder.visible"), "handed over: gone")
    return ok


def scenario_deliveries(b):
    """The deliveries (plan-the-rest §5 3.2). 1, the vase (deck 8 midships, the user, 2026-11-23): on its table by the aft
    lobby door from the start; E, in her hands on its narrow tray, the flower frame round the screen; gone at once in the
    outside view; a floor tray on the way spills it and plays its ride all the same; E at cabin 8215's door: a hand takes
    it, book 12 hers, the table and its tag gone. 2, the tea (deck 10 midships): see below."""
    S = "window.__ship"
    W = f"{S}.world"
    src = f"{W}.things.find(t => t.id === 'src_vase')"
    b.open("?reset&play&at=hall8")
    wait(0.4)
    ok = check(b.eval(f"{W}.shown({src})"), "the vase on its table from the start")
    x = b.eval(f"{src}.x")
    b.teleport(x - 14, D8)
    wait(0.3)
    b.tap("e")
    wait(0.6)
    v = b.eval(f"[{W}.carry?.kind, {W}.carryBox.items[0]?.texture.key, {W}.carryBox.view?.alpha]")
    ok &= check(v[0] == "vase" and v[1] == "tray-18" and v[2] == 1, "E: the vase on its narrow tray, the flower frame round the screen", v)
    b.tap("o")
    wait(0.3)
    v = b.eval(f"[!!{S}.overview, {W}.carryBox.view?.visible]")
    ok &= check(v == [True, False], "the outside view: no frame", v)
    b.tap("o")
    wait(0.8)
    # The ice bucket's tray: run at it, the vase spills, and she rides the tray off all the same.
    ice = b.eval(f"{W}.movers.find(m => m.def?.id === 'haz_trays_8ice').trays[0].x")
    b.teleport(ice + 110, D8)
    wait(0.3)
    hold_until(b, "left", lambda s: s["mode"] != "play", timeout=4)
    v = b.eval(f"[{S}.lastMishap?.what, !!{W}.movers.find(m => m.def?.id === 'haz_trays_8ice').pic, {W}.carry]")
    ok &= check(v[0] == "trays" and v[1] and v[2] is None, "a floor tray with the vase: spilled, and the ride", v)
    wait_for = now() + 8
    while now() < wait_for and b.eval(f"{S}.mode") != "play":
        wait(0.2)
    # Its tangerine (in the ice bucket) flew off with the things: off its place, but found only when she picks it up
    # (`spilled`, the win screen's count; the user, 2026-12-05).
    v = b.eval(f"(() => {{ const t = {S}.loose.all.find(o => o.found); return t ? [t.found, {S}.save.spilled.slice(), {S}.save.loose.some(o => o.found === t.found)] : null; }})()")
    ok &= check(bool(v) and v[1] == [v[0]] and v[2], "its tangerine knocked off: lying loose, not yet counted as found", v)
    if v:
        b.eval(f"(() => {{ const t = {S}.loose.all.find(o => o.found); {S}.spawnAt({{ x: t.img.x, y: {D8}, route: 'inside' }}); }})()")
        wait_js(b, f"!{S}.loose.all.some(o => o.found)", 3)
        v2 = b.eval(f"[{S}.save.spilled.slice(), {S}.save.collected.includes('{v[0]}')]")
        ok &= check(v2 == [[], True], "picked up: counted as found", v2)
    # Again, to the door.
    b.teleport(x - 14, D8)
    wait(0.3)
    b.tap("e")
    wait(0.4)
    door = b.eval(f"{W}.things.find(t => t.id === 'dlv_vase').x")
    b.teleport(door + 6, D8)
    wait(0.3)
    b.tap("e")
    wait(3.0)
    v = b.eval(f"[{S}.save.flags.includes('dlv_vase'), {S}.save.books?.['12'], {W}.carry, {W}.shown({src})]")
    ok &= check(v[0] and v[1] == "held" and v[2] is None and not v[3], "E at 8215: taken in, book 12 hers, the table gone", v)
    # 2, the pot of tea (deck 10 midships, the user, 2026-11-23): by the forward lobby door; in her hands its tray and pot
    # leave the table (back on it when it is lost), the HUD's meter orange, steam; turned to us it is at her middle in
    # front of her (her `carry-front`), her back to us behind her (`carry-back`); cold, it is gone; E at 10230: book 13.
    src = f"{W}.things.find(t => t.id === 'src_tea')"
    b.open("?reset&play&at=hall10")
    wait(0.4)
    x = b.eval(f"{src}.x")
    b.teleport(x - 14, D10)
    wait(0.3)
    b.tap("e")
    wait(0.5)
    v = b.eval(f"[{W}.carry?.kind, {W}.carryBox.items[0]?.texture.key, {src}.lifted.map(i => i.visible), {W}.carry?.hot]")
    ok &= check(v[0] == "tea" and v[1] == "tray-22" and v[2] == [False, False] and v[3], "E: the tea on its tray, gone from the table", v)
    v = b.eval(f"(() => {{ const s = {S}, p = s.player; s.mode = 'scripted'; s.pose('front'); {W}.carryBox.update();"
               f" const a = [p.frame.name == s.herFrames['carry-front'], {W}.carryBox.items.every(i => i.x === Math.round(p.x) && i.depth > p.depth)];"
               f" s.pose('back'); {W}.carryBox.update();"
               f" a.push(p.frame.name == s.herFrames['carry-back'], {W}.carryBox.items.every(i => i.x === Math.round(p.x) && i.depth < p.depth));"
               f" s.pose('stand'); s.mode = 'play'; return a; }})()")
    ok &= check(v == [True, True, True, True], "turned to us: at her middle in front, her hands raised; her back to us: behind her", v)
    b.eval(f"{W}.carryBox.until = {S}.time.now")
    wait(0.4)
    v = b.eval(f"[{W}.carry, {src}.lifted.map(i => i.visible)]")
    ok &= check(v[0] is None and v[1] == [True, True], "gone cold: lost, a fresh pot on the table", v)
    b.tap("e")
    wait(0.4)
    door = b.eval(f"{W}.things.find(t => t.id === 'dlv_tea').x")
    b.teleport(door + 6, D10)
    wait(0.3)
    b.tap("e")
    # (Taken in by the guest of 10230, waiting at his door, since 2026-12-12: his take, the book handed, the door shut.)
    wait_js(b, f"{S}.save.flags.includes('dlv_tea') && {S}.mode === 'play'", 8)
    wait(0.3)
    v = b.eval(f"[{S}.save.flags.includes('dlv_tea'), {S}.save.books?.['13'], {W}.carry, {W}.shown({src})]")
    ok &= check(v[0] and v[1] == "held" and v[2] is None and not v[3], "E at 10230: taken in, book 13 hers, the table gone", v)
    # 3, the pillows (deck 9 aft, the user, 2026-11-23): three on the laundry cart by the forward lobby door; the low hop;
    # stopped short from a run the top one slides off ahead and the door will not take the rest; E at it: her crouch puts it
    # back; a spill scatters all three; E at 9245: a thank-you from the crack, no book, no heart.
    src = f"{W}.things.find(t => t.id === 'src_pillows')"
    b.open("?reset&play&at=hall9a")
    wait(0.4)
    x = b.eval(f"{src}.x")
    b.teleport(x - 14, D9)
    wait(0.3)
    b.tap("e")
    wait(0.4)
    v = b.eval(f"[{W}.carry?.kind, {W}.carryBox.items.length, {src}.lifted.map(i => i.visible), {S}.jumpScale()]")
    ok &= check(v[0] == "pillows" and v[1] == 3 and v[2] == [False, False, False] and v[3] < 1, "E: three pillows off the cart, the low hop", v)
    b.hold("left", 0.6)
    wait(0.6)
    v = b.eval(f"[!!{W}.carryBox.fallen, {W}.carryBox.items.length]")
    ok &= check(v == [True, 2], "stopped short from a run: the top one slides off", v)
    b.tap("e")
    wait(1.2)
    v = b.eval(f"[!!{W}.carryBox.fallen, {W}.carryBox.items.length, {S}.mode]")
    ok &= check(v == [False, 3, "play"], "E at it: she crouches and it is back on top", v)
    b.eval(f"{W}.carryBox.spill({S}.player.x - 20)")
    wait(0.3)
    v = b.eval(f"[{W}.carry, {src}.lifted.every(i => i.visible)]")
    ok &= check(v[0] is None and v[1], "a spill: all three scatter, a fresh stack on the cart", v)
    wait(1.0)
    b.teleport(x - 14, D9)
    wait(0.3)
    b.tap("e")
    wait(0.4)
    door = b.eval(f"{W}.things.find(t => t.id === 'dlv_pillows').x")
    had = b.eval(f"{S}.save.tangerines")
    b.teleport(door + 6, D9)
    wait(0.3)
    b.tap("e")
    # (The thank-you as the hand has them in: after her step to the door and the hand's reach, grip and pull, about 1.5 s.)
    wait_js(b, f"{S}.popups.list.some(p => p.visible && p.text === 'Thank you!')", 4)
    v = b.eval(f"[{S}.popups.list.some(p => p.visible && p.text === 'Thank you!'), {S}.mode]")
    wait(2.0)
    v += b.eval(f"[{S}.save.flags.includes('dlv_pillows'), {W}.carry, {W}.shown({src})]")
    ok &= check(v[0] and v[2] and v[3] is None and not v[4], "E at 9245: taken in with a thank-you, the cart's pillows gone", v)
    # (And a tangerine out of the door's gap, the user, 2026-12-13: one of the ship's 58.)
    v = b.eval(f"[{S}.save.tangerines - {had}, {S}.save.collected.filter(i => i === 'tan_9_pillows').length, {S}.mode, {W}.data.finale.totals.tangerines]")
    ok &= check(v == [1, 1, "play", 58], "a tangerine with it, hers, counted once; 58 on the ship", v)
    return ok


def scenario_region7(b):
    """Region 7 (docs/build-plan.md, step 7): Outside: the balconies of decks 8-10 in the grip socks
    (a vault over a partition, a climb up its pole, gusts, a perched gull, a laundry line, a balcony
    with someone on it), an ajar balcony cabin and the hallway behind it, the guest locked out on
    his balcony and his book, the steward on his rounds, the boat walkway (the drill, the security
    officer, the columns up, the ladder down)."""
    W = "window.__ship.world"
    GUST = f"{W}.gusts.phase(window.__ship.time.now)"
    D7, UNIT = floor_y(7), 125

    def tap2(gap=0.2):
        b.key("space", True); wait(0.08); b.key("space", False)
        wait(gap)
        b.key("space", True); wait(0.08); b.key("space", False)

    def calm(least=2.6):
        """Waits for the lull after a gust."""
        wait_js(b, f"{GUST} === 'calm' && (window.__ship.time.now / 1000) % 7 < {7 - 2.2 - least}", 9)

    def lit():
        return save_list(b, "activated")

    # Without the socks the balcony cabin's balcony is region 4's dead end.
    enter_region6(b)
    bc = room(b, "balcabin9")
    b.teleport(bc["doors"][1]["outX"], D9, "promenade")
    wait(0.4)
    ok = check(7 not in save_list(b, "regions"), "without the socks the balcony is not region 7 yet", save_list(b, "regions"))
    enter_region7(b)
    ok &= check(7 in save_list(b, "regions") and "cp_balc_9" in lit(), "in the socks, out on the balcony: region 7; its door a checkpoint",
                (save_list(b, "regions"), lit()))
    home = b.state()["x"]
    unit = home - home % UNIT - (3500 % UNIT)
    # Her three moves there (the remake of 2026-11-25, docs/balconies-remake-log.md; src/world/balcony.js).
    S = "window.__ship"
    AT, BAL = f"!!{S}.partitionAt()", f"{S}.bal"
    CAM = f"{S}.cameras.main.worldView.y"
    lay = js(b, f"{S}.cache.json.get('balcony-layout')")
    clips, rail = lay["moves"]["clips"], lay["rail"]
    ok &= check(all(a[2] >= rail for k in ("swing", "climb") for a in clips[k]["at"]),
                "the clips: on the partition's fin her feet are never under the rail's top", [min(a[2] for a in clips[k]["at"]) for k in ("swing", "climb")])
    ok &= check(js(b, f"{S}.balconyPic.visible && {S}.balconyPic.texture.key === 'her-socks'"), "out on a balcony she wears the grip socks")

    def go(keys, limit=8):
        """At the partition: the keys with Space; what was seen while the move ran."""
        for k in keys: b.key(k, True)
        b.tap("space")
        for k in keys: b.key(k, False)
        seen = dict(started=js(b, f"!!{BAL}"), cam=[], low=False, front=False, split=False)
        t0 = now()
        while js(b, f"!!{BAL}") and now() - t0 < limit:
            seen["cam"].append(js(b, CAM))
            st = js(b, f"(() => {{ const q = {S}, s = q.bal.steps[q.bal.i]; return [s[4], q.balLow.visible, q.balHigh.visible, q.balHigh.depth > q.DEPTH.player + 0.3, q.balLow.depth === q.DEPTH.player, q.player.visible]; }})()")
            inside, low, high, front, under, her = st
            if inside is None: seen["front"] |= high and front and not low and not her
            else: seen["low"] |= low and under
            seen["split"] |= low and high
            wait(0.03)
        wait(0.4)
        return seen

    # Along: one press at the partition, and she is on the next balcony; the picture's height held.
    calm()
    b.key("right", True)
    hold_until(b, [], lambda s: js(b, AT), 3)
    part = js(b, f"{S}.partitionAt().P")
    y0 = js(b, CAM)
    seen = go([])
    b.key("right", False)
    s = b.state()
    ok &= check(seen["started"] and s["mode"] == "play" and s["y"] == D9 and part["x"] < s["x"] < part["x"] + UNIT, "Space at a partition: round it, onto the next balcony", s)
    ok &= check(max(abs(c - y0) for c in seen["cam"]) < 2, "the picture holds its height through it", (y0, min(seen["cam"]), max(seen["cam"])))
    ok &= check("did_round" in flags(b), "and it is remembered (the climb's hint comes after it)", flags(b)[-3:])
    b.shot("region7-round")
    # Up: at the partition, ↑ and Space; under the rail's top she is behind the glass, on the fin in front of everything.
    calm()
    b.key("left", True)
    hold_until(b, [], lambda s: js(b, AT), 3)
    b.key("left", False)
    seen = go(["up"])
    s = b.state()
    ok &= check(seen["started"] and s["mode"] == "play" and s["y"] == D10 and abs(s["x"] - part["x"]) < 14, "↑ and Space: up the partition's fin to the balcony above", s)
    wait(0.4)
    ok &= check(cam_level(b) == 41.5, "the camera at its level over it", cam_level(b))
    ok &= check(seen["low"] and seen["front"] and seen["split"],
                "her picture's layers: behind the glass under the rail's top, in front of everything on the fin, cut at the rail between", seen | dict(cam=None))
    b.shot("region7-up")
    # A gust while she is on the fin does not hold her there (the user: she "goes onto the partition and waits. Then,
    # she climbes by herself", "weird and misleading"): once begun, the climb runs through, in its clips' own time.
    wait_js(b, f"{GUST} === 'tell'", 9)
    t0 = now()
    b.key("down", True); b.tap("space"); b.key("down", False)
    blown = wait_js(b, f"{BAL} && {BAL}.steps[{BAL}.i][4] == null && {GUST} === 'blow'", 4)
    i0 = js(b, f"{BAL} ? {BAL}.i : -1")
    wait(0.3)
    ok &= check(blown and js(b, f"{BAL} ? {BAL}.i : 99") > i0 + 3, "a gust while she is on the fin: she climbs on", (blown, i0))
    hold_until(b, [], lambda s: s["mode"] == "play", 8)
    ok &= check(now() - t0 < 2.9, "the whole way down in its clips' own time, no wait", round(now() - t0, 2))
    wait(0.3)
    ok &= check(b.state()["y"] == D9, "↓ and Space: down it again", b.state())
    # A row's forward end: nothing takes her out of it.
    b.teleport(js(b, f"Math.min(...{W}.data.outside.units.filter(u => u.y === {D9}).map(u => u.x))") + 40, D9, "promenade")
    wait(0.3)
    b.key("left", True); wait(0.6)
    for _ in range(3):
        b.tap("space"); wait(0.3)
    wait(1.2)
    b.key("left", False)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["y"] == D9, "at the row's forward end the jumps leave her on her balcony", s)
    # The balcony where Bumbot swiped at the gull: a tangerine.
    n = len(save_list(b, "collected"))
    t = js(b, "window.__ship.tangerines.find(t => t.id === 'tan_10_balc').sprite.x")
    b.teleport(t - 30, D10, "promenade")
    b.hold("right", 0.5)
    ok &= check(len(save_list(b, "collected")) == n + 1, "a tangerine on the balcony table a deck up", save_list(b, "collected"))
    # A balcony with someone on it: "Startled", and back at the lit balcony door.
    o = js(b, f"{W}.data.balcony.occupied.find(o => o.id === 'haz_breakfast')")
    b.teleport(o["x0"] - 50, o["y"], "promenade")
    calm(1.2)
    b.key("right", True)
    hold_until(b, [], lambda s: js(b, AT), 3)
    b.tap("space")
    far = 0
    t0 = now()
    while js(b, f"!!{BAL}") and now() - t0 < 4:
        far = max(far, b.state()["x"]); wait(0.05)
    ok &= check(far < o["x0"] + 6, "seen from the rail, she never sets foot on it", (far, o["x0"]))
    got = scared(b, "sorry", 2.5)
    b.shot("region7-occupied")
    b.key("right", False)
    ok &= check(got, "at the breakfast couple's balcony: startled, and back", (b.state(), alert(b)))
    s = hold_until(b, [], lambda s: s["mode"] == "play", 6)
    ok &= check(s["mode"] == "play" and abs(s["x"] - home) < 3 and s["y"] == D9, "she comes to at the balcony cabin's door", s)
    pocket = b.state()["tangerines"]
    b.eval("window.__ship.save.tangerines = 0; window.__ship.refreshHud()")   # (with one on her the gull takes it instead: 1.2a)
    # A perched gull: lingering by it, it goes up over her and swoops; moving on, nothing.
    g = js(b, f"{W}.data.balcony.perch.find(p => p.id === 'gull_10_2')")
    marked = f"{W}.movers.some(m => m.def && m.def.id === 'gull_10_2' && m.state === 'mark')"
    b.teleport(g["x0"] + 50, g["floor"], "promenade")
    ok &= check(wait_js(b, marked, 5), "lingering by a gull on the rail: it goes up over her")
    b.hold("left", 0.45)
    wait(1.6)
    ok &= check(b.state()["mode"] == "play", "a step aside and it comes down on nothing", (b.state(), alert(b)))
    # (Out of its reach until it is back on its rail: its next rise is then over her where she stands. A fixed wait
    # here once let it rise over the spot she had stepped aside to.)
    b.teleport(g["x0"] - 200, g["floor"], "promenade")
    wait_js(b, f"{W}.movers.some(m => m.def && m.def.id === 'gull_10_2' && m.state === 'perched')", 9)
    b.teleport(g["x0"] + 50, g["floor"], "promenade")
    wait_js(b, marked, 6)
    got = scared(b, "Shoo", 3.0)
    b.shot("region7-gull")
    ok &= check(got, "standing where its shadow is: swooped", (b.state(), alert(b)))
    hold_until(b, [], lambda s: s["mode"] == "play", 6)
    b.eval(f"window.__ship.save.tangerines = {pocket}; window.__ship.refreshHud()")
    # A laundry line across a folded partition: not solid, she wades through its washing at half her speed, the clothes in
    # front of her, as deck 4's garment rail (the user, 2026-12-10).
    lx = js(b, f"{W}.data.balcony.lines.find(l => l.id === 'haz_line_10b').x")
    b.teleport(lx - 80, D10, "promenade")
    wait(0.3)
    b.key("right", True)
    t0 = now()
    while not js(b, "window.__ship.wading") and now() - t0 < 3:
        wait(0.05)
    wait(0.2)
    v = js(b, f"[window.__ship.player.body.velocity.x, window.__ship.player.y, (m => [m.clothes.depth, window.__ship.player.depth, m.items[1].depth])({W}.movers.find(m => m.def && m.def.id === 'haz_line_10b'))]")
    b.shot("region7-line")
    ok &= check(40 < v[0] < 100 and abs(v[1] - D10) < 2 and v[2][1] < v[2][0] < 9.3,           # (her run 140 px/s, wading 70)
                "in the washing on its line she wades on the floor at half her speed, the washing in front of her", v)
    t0 = now()
    while b.state()["x"] <= lx + 60 and now() - t0 < 4:
        wait(0.05)
    v = js(b, "[window.__ship.player.body.velocity.x, window.__ship.wading]")
    b.key("right", False)
    ok &= check(b.state()["x"] > lx + 60 and v[0] > 120 and not v[1], "and out the other side at her own pace", (b.state()["x"], lx, v))
    # The guest locked out on his balcony: he waves, his bubble a door; his door is shut from outside.
    gr = room(b, "guest10")
    gx = gr["doors"][1]["outX"]
    b.teleport(gx - 110, D10, "promenade")
    wait(0.8)
    guest = person(b, "npc_balcony_guest")
    ok &= check(guest["on"] and js(b, f"{W}.people.byId.npc_balcony_guest.bubbleItems[0].visible"), "the guest on his balcony: a padlock in his cloud", guest)
    b.shot("region7-guest-out")
    b.teleport(gx, D10, "promenade")
    b.tap("e")
    wait(0.6)
    ok &= check(route(b) == "promenade" and "guest" not in flags(b), "his balcony door doesn't open from outside", route(b))
    ok &= check(not b.eval("window.__ship.checkpoints.some(c => c.id === 'cp_balc_guest')"), "(his cabin has no checkpoint since plan-the-rest §7e)")
    # The ajar balcony cabin on deck 10 aft: in, and out of its corridor door into the hallway.
    ar = room(b, "balcabin10a")
    b.teleport(ar["doors"][1]["outX"], D10, "promenade")
    wait(0.3)
    b.shot("region7-ajar")
    b.tap("e")
    wait(0.9)
    ok &= check(route(b) == "balcabin10a" and "cp_balc_10a" in lit(), "the ajar balcony door: into the cabin", (route(b), lit()))
    b.shot("region7-cabin")
    b.teleport(ar["doors"][0]["x"], D10, "balcabin10a")
    b.tap("e")
    wait(0.9)
    s = b.state()
    ok &= check(route(b) == "inside" and s["y"] == D10 and "cp_hall_10a" in lit(), "out of its corridor door into deck 10's aft hallway", (route(b), s, lit()))
    b.tap("e")
    wait(0.9)
    ok &= check(route(b) == "balcabin10a", "which opens from the hallway now", route(b))
    b.tap("e")
    wait(0.9)
    # The tray by the "Do Not Disturb" door: run onto, she rides it off (3, 2026-11-18); and back at
    # the cabin's door.
    tr = js(b, f"{mover('haz_trays_10a2')}.def")
    b.teleport(tr["x1"] + 40, D10)
    b.hold("left", 0.5)
    got = scared(b, "Whoops", 2.5)
    b.shot("region7-trays")
    ok &= check(got, "running onto the tray by the door, she rides it off", (b.state(), alert(b)))
    s = hold_until(b, [], lambda s: s["mode"] == "play", 6)
    ok &= check(abs(s["x"] - ar["doors"][0]["outX"]) < 3 and route(b) == "inside", "she comes to at the cabin's door in the hallway", s)
    wait(2.0)
    b.teleport(tr["x1"] + 30, D10)
    b.hold(["left", "space"], 0.5)
    # (On until past them, not for a time: 0.25 s ended over them once real time's slack was gone.)
    s = hold_until(b, "left", lambda s: s["mode"] != "play" or s["x"] < tr["x0"], 1.0)
    ok &= check(s["mode"] == "play" and s["x"] < tr["x0"], "a jump clears them", s)
    ok &= check(use_door(b, 10, 202, 1), "the lobby's door opens from the hallway")
    # The door that flies open.
    sw = mover("haz_swing_10a")
    wx = js(b, f"{sw}.def.x")
    b.teleport(wx - 100, D10)
    ok &= check(wait_js(b, f"{sw}.state === 'burst' || {sw}.state === 'open'", 4), "a door flies open as she comes near", js(b, f"{sw}.state"))
    b.shot("region7-swing")
    ok &= check(b.state()["mode"] == "play", "short of it, no harm", b.state())
    # The guest's cabin, with the green card; his balcony door opened from inside: he comes in, the book.
    b.teleport(gr["doors"][0]["outX"], D10)
    wait(0.3)
    b.tap("e")
    wait(0.9)
    ok &= check(route(b) == "guest10", "his cabin opens with the Housekeeping card", (route(b), alert(b)))
    b.teleport(gr["doors"][1]["x"], D10, "guest10")
    b.tap("e")
    wait(1.4)
    b.shot("region7-guest-in")
    ok &= check(wait_flag(b, "guest", 10), "E at his balcony door: he is let in", flags(b))
    ok &= check(js(b, "window.__ship.save.books['7']") == "held", "his thanks: the seventh book", js(b, "JSON.stringify(window.__ship.save.books)"))
    ok &= check(person(b, "npc_guest_in")["on"] and not person(b, "npc_balcony_guest")["on"], "he is at home in his cabin",
                (person(b, "npc_guest_in"), person(b, "npc_balcony_guest")))
    b.shot("region7-guest-home")
    b.teleport(gr["doors"][1]["x"], D10, "guest10")
    b.tap("e")
    wait(0.9)
    ok &= check(route(b) == "promenade" and b.state()["y"] == D10, "and his balcony door is a way out, and in, for good", (route(b), b.state()))
    b.tap("e")
    wait(0.9)
    ok &= check(route(b) == "guest10", "(in)", route(b))
    # Deck 8 midships: its aired cabin, the steward on his rounds across the hallway.
    mr = room(b, "balcabin8m")
    b.teleport(mr["doors"][1]["outX"], D8, "promenade")
    wait(0.3)
    b.tap("e")
    wait(0.9)
    b.teleport(mr["doors"][0]["x"], D8, "balcabin8m")
    b.tap("e")
    wait(0.9)
    ok &= check(route(b) == "inside" and b.state()["y"] == D8, "through deck 8's aired cabin into its hallway", (route(b), b.state()))
    # The steward on his rounds (made again 2026-12-11, the breakfast round's pattern): a towel stack handed in at a door,
    # his cart wheeled on to the next with a fresh stack; walked into as he carries one, the towels drop and she bounces
    # off him (10f).
    rd = mover("haz_steward_rounds")
    b.teleport(js(b, f"{rd}.doors()[2]") + 150, D8)       # (watching from aft of his last door, out of his way)
    ok &= check(wait_js(b, f"{rd}.state === 'serving'", 30), "the steward on his rounds hands a towel stack in at a door", js(b, f"{rd}.state"))
    b.shot("region7-rounds")
    served = js(b, f"{rd}.i")
    ok &= check(wait_js(b, f"{rd}.state === 'push' && {rd}.i !== {served} && {rd}.onCart.visible", 30),
                "and wheels his cart on to the next door, a fresh stack on its top", js(b, f"[{rd}.state, {rd}.i]"))
    ok &= check(wait_js(b, f"{rd}.state === 'carry' && {rd}.holding && ({rd}.x - {rd}.cartX) * {rd}.dir > 30", 30),
                "a stack carried to the next door, past his cart's front", js(b, f"{rd}.state"))
    js(b, f"{rd}.until = window.__ship.time.now + 60000")
    # (A tangerine thrown onto his stack first: it falls with the towels and rolls free, hers to pick up.)
    js(b, f"(r => window.__ship.loose.throw(r.x + r.dir * 4, r.def.y - 60, 0, 20, false))({rd})")
    ok &= check(wait_js(b, f"!!{rd}.fruit", 2), "a tangerine thrown to him: onto the stack in his hands", js(b, f"!!{rd}.fruit"))
    n = js(b, "window.__ship.loose.all.length")
    side = js(b, f"{rd}.dir")
    b.teleport(js(b, f"{rd}.x") + side * 70, D8)
    wait(0.3)
    s = hold_until(b, "left" if side > 0 else "right", lambda st: st["mode"] != "play", 3)
    ok &= check(s["mode"] == "scripted" and js(b, "window.__ship.lastMishap?.id") == "10f" and not js(b, f"{rd}.holding"),
                "walked into, his towels drop and she bounces off him (10f)", (s, js(b, "window.__ship.lastMishap?.id")))
    ok &= check(wait_js(b, f"(t => t && t.resting && Math.abs(t.img.y + 3 - {D8}) < 3 && !{rd}.fruit)(window.__ship.loose.all[{n}])", 3),
                "and the tangerine on it falls with them and rolls free, lying on the floor",
                js(b, f"(t => t && [t.img.x, t.img.y, t.resting])(window.__ship.loose.all[{n}])"))
    b.wait_for("window.__ship.mode === 'play'", timeout=8)
    js(b, f"{rd}.until = 0")
    # (His cart run into as he wheels it: her trip over it, or back off it with him just past it, as the trolley's.)
    ok &= check(wait_js(b, f"{rd}.state === 'push' && {rd}.bumpedAt < window.__ship.time.now - 2600", 30), "he wheels his cart again", js(b, f"{rd}.state"))
    js(b, f"{rd}.until = window.__ship.time.now + 60000")
    side = js(b, f"{rd}.dir")
    b.teleport(js(b, f"{rd}.cartX") + side * 60, D8)
    wait(0.3)
    s = hold_until(b, "left" if side > 0 else "right", lambda st: st["mode"] != "play", 3)
    ok &= check(s["mode"] == "scripted" and js(b, "window.__ship.lastMishap?.id") in ("10c", "10d"),
                "walked into, his cart trips her as the breakfast trolley does", (s, js(b, "window.__ship.lastMishap?.id")))
    b.wait_for("window.__ship.mode === 'play'", timeout=8)
    js(b, f"{rd}.until = 0")
    # (With a load in her hands she is past him: within 62 px he stands aside, he and his cart passable, as the paper
    # rounds' stewards; her "Excuse me!" does it from further off. The user, 2026-12-11: "I cannot pass the steward ...
    # when I carry the flowers"; "Both".)
    for what, cond in (("wheeling his cart", f"{rd}.state === 'push'"), ("carrying a stack", f"{rd}.state === 'carry' && {rd}.holding")):
        ok &= check(wait_js(b, f"{cond} && {rd}.bumpedAt < window.__ship.time.now - 2600", 40), f"he is {what}", js(b, f"{rd}.state"))
        side = js(b, f"{rd}.dir")
        front = max(js(b, f"{rd}.cartX"), js(b, f"{rd}.x")) if side > 0 else min(js(b, f"{rd}.cartX"), js(b, f"{rd}.x"))
        back = min(js(b, f"{rd}.cartX"), js(b, f"{rd}.x")) if side > 0 else max(js(b, f"{rd}.cartX"), js(b, f"{rd}.x"))
        b.teleport(front + side * 120, D8)
        b.eval(f"{S}.world.carryBox.take('lunch'); {S}.lastMishap = null")
        wait(0.2)
        why = walk_to(b, 8, (back - side * 90 - 480) / 48, limit=8)
        got = b.eval(f"[{S}.world.carry?.kind ?? null, {S}.lastMishap?.id ?? null]")
        ok &= check(why == "" and got == ["lunch", None], f"with a load she walks past him {what}, he stood aside", (why, got))
        b.eval(f"{S}.world.carryBox.give(); {S}.world.refresh()")
        wait(0.3)
    ok &= check(wait_js(b, f"{rd}.state === 'push' && !{rd}.aside", 30), "he wheels on", js(b, f"[{rd}.state, {rd}.aside]"))
    side = js(b, f"{rd}.dir")
    b.teleport(js(b, f"{rd}.cartX") + side * 130, D8)
    b.eval(f"{S}.save.verbs.push('dash'); {S}.save.tangerines = 1; {S}.refreshHud(); {S}.world.carryBox.take('lunch'); "
           f"{S}.player.setFlipX({'true' if side > 0 else 'false'})")
    wait(0.2)
    b.tap("d")
    ok &= check(wait_js(b, f"{rd}.aside && !{rd}.p.blocking", 1), "her \"Excuse me!\" 130 px off: he stands aside",
                js(b, f"[{rd}.aside, {rd}.criedUntil]"))
    b.eval(f"{S}.world.carryBox.give(); {S}.world.refresh(); {S}.save.tangerines = 0; {S}.refreshHud(); "
           f"{S}.save.verbs = {S}.save.verbs.filter(v => v !== 'dash')")
    wait(0.3)
    n = len(save_list(b, "collected"))
    t = js(b, "window.__ship.tangerines.find(t => t.id === 'tan_8_mid').sprite.x")
    b.teleport(t - 24, D8)
    b.hold("right", 0.4)
    ok &= check(len(save_list(b, "collected")) == n + 1, "a tangerine in the ice bucket's tray", save_list(b, "collected"))
    # Deck 8 aft's tray far from a door: ridden off as well, and back at a checkpoint.
    far = js(b, f"{mover('haz_trays_8a1')}.def")
    b.teleport(far["x1"] + 30, D8)
    b.hold("left", 0.5)
    ok &= check(scared(b, "Whoops", 2.5), "a tray far from its door: ridden off as well", (b.state(), alert(b)))
    ok &= check(wait_js(b, "window.__ship.mode === 'play'", 8), "and back at a checkpoint", b.state())
    # The first balcony of all: the painting on its easel.
    sl = js(b, f"(t => ({{ x: t.x, y: t.y }}))({W}.things.find(t => t.id === 'pic_balcony'))")
    b.teleport(sl["x"], D8, "promenade")
    wait(0.3)
    b.shot("region7-slot")
    b.tap("e")
    wait(0.9)
    ok &= check(b.state()["mode"] == "scripted", "the photo on deck 8's first balcony opens", b.state())
    b.tap("e")
    wait(0.6)
    ok &= check(b.state()["mode"] == "play" and "pic_balcony" in save_list(b, "seen"), "and closes on a key", b.state())
    # Down to the boat walkway, and up its column again (only the aft one, under deck 8's partition, is climbed: the
    # user, 2026-12-06).
    col_x = exact_x(219.23)
    b.teleport(col_x - 12, D8, "promenade")
    calm(1.0)
    b.key("down", True); b.tap("space"); b.key("down", False)
    hold_until(b, [], lambda s: s["mode"] == "play", 8)
    wait(0.3)
    s = b.state()
    ok &= check(s["y"] == D7 and s["mode"] == "play", "over a column of the walkway, ↓ and Space: down its outside to the boat walkway", s)
    b.key("up", True); b.tap("space"); b.key("up", False)
    hold_until(b, [], lambda s: s["mode"] == "play", 8)
    wait(0.8)
    ok &= check(b.state()["y"] == D8, "and up the column again, onto deck 8's balcony", b.state())
    # The drill: just hoisted, she runs under it (the lull); running at it after, she sets it off and it
    # comes down on her well under it (15: on all fours, the boat down to her back, she crawls out); and the security
    # officer at the tender.
    d = js(b, f"{W}.data.drill")
    DR = f"{W}.story.drill"
    # (She came down to the walkway by the balconies, out of deck 8's balcony cabin's balcony door, its lamp hers: her
    # one checkpoint, 2026-11-30.)
    b.eval("window.__ship.reachCheckpoint('cp_balc_8m')")
    # (The walkway's two eager gulls away meanwhile: the second run starts 36 px from one, and whether it had dived just
    # before was the clock's luck; the steward's checks with a load, 2026-12-11, moved the clock and it came down on her, 20.)
    js(b, f"{W}.movers.filter(m => m.def?.eager).forEach(g => {{ g.awayUntil = window.__ship.time.now + 30000; }})")
    b.teleport(d["x"] - 50, D7, "promenade")
    wait_js(b, f"(a => a.idle && a.t < 7.2)({DR}.at(window.__ship.time.now))", 12)
    b.hold("right", 2.6)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["x"] > d["x"] + 252, "just hoisted, the drill's boat lets her under it", (s, d))
    # (From 330 px off its middle, as soon as the lull is over: from further the clock's round comes first,
    # and the boat comes down ahead of her and stops her at its end.)
    b.teleport(d["x"] + 126 - 330, D7, "promenade")
    wait_js(b, f"(a => a.idle && a.t > 8.3 && a.t < 8.6)({DR}.at(window.__ship.time.now))", 12)
    b.key("right", True)
    told = wait_js(b, f"{DR}.at(window.__ship.time.now).tell", 3)
    got = scared(b, "Ouch", 3.0)
    b.key("right", False)
    s = b.state()
    ok &= check(told and got and d["x"] + 40 < s["x"] < d["x"] + 212, "running at it, she sets it off: the lamp, and it comes down on her under it", (told, got, s, d))
    # (15 since 2026-11-21, the user: she sinks onto all fours, the boat down to her back, and crawls out from under it.)
    DG = "window.__ship.worldLayer.list.find(o => o.texture && o.texture.key === 'drill' && o.anims && o.anims.currentAnim && o.visible)"
    ok &= check(wait_js(b, f"{DR}.boat.y === {DR}.low - 26 && {DR}.pinned && window.__ship.mode === 'scripted'", 3),
                "on all fours, the boat down to her back", js(b, f"[{DR}.boat.y, {DR}.low, {DR}.pinned]"))
    b.shot("region7-drill")
    ok &= check(wait_js(b, f"(g => g && g.anims.currentAnim.key === 'drill-crawl' && g.x > {s['x']} + 30)({DG})", 4),
                "and she crawls away on all fours the way she was facing", js(b, f"(g => g && [g.anims.currentAnim.key, g.x])({DG})"))
    s = hold_until(b, [], lambda s: s["mode"] == "play", 6)
    ok &= check(route(b) == "promenade", "(she comes to outside)", (route(b), s))
    rv = person(b, "riv_walkway")
    ok &= check(rv["on"], "the security officer looks into a tender on the walkway", rv)
    b.teleport(rv["x"] - 200, D7, "promenade")
    wait(0.5)
    b.shot("region7-rival")
    b.hold("right", 0.6)
    ok &= check(wait_flag(b, "riv_walkway", 6), "seen, he hurries off aft", flags(b))
    # The station's ladder down to the promenade.
    gate = js(b, f"{W}.ladders[0]")
    b.teleport(gate["x"], gate["y1"], "promenade")
    b.hold("down", 2.4)
    s = b.state()
    ok &= check(s["y"] == gate["y0"] and route(b) == "promenade", "down the station's ladder to the promenade", s)
    return ok


def pour_coffee(b, to="full"):
    """At the Great Outdoors' coffee station (she overlaps it): E held into the meter's green and let go (`to="full"`), or
    let go in the grey (`"short"`) or in the red (`"red"`), or held to the top (`"over"`); True once she carries what that gives."""
    b.eval("import('./src/config.js').then(m => { window.__COFFEE = m.COFFEE; })")
    wait(0.05)
    k = {"full": "(window.__COFFEE.full + window.__COFFEE.over) / 2", "short": "window.__COFFEE.full / 2", "red": "(window.__COFFEE.over + 1) / 2", "over": "9"}[to]
    P = "window.__ship.world.story.pour"
    b.key("e", True)
    ready = wait_js(b, f"!!({P} && {P}.ready)", 4)
    wait_js(b, f"!{P} || !{P}.ready || {P}.k >= {k}", 6)
    b.key("e", False)
    want = json.dumps({"full": "coffee", "short": "coffee-short", "red": None, "over": None}[to])
    return ready and wait_js(b, f"!{P} && (window.__ship.world.carry ? window.__ship.world.carry.kind : null) === {want}", 3)


def coffee_for_the_engineer(b):
    """Region 8's errand, start to end (the golden path's): a hot cup from the Great Outdoors' coffee
    station, up the aft stairs, through Teppanyaki between its flares, to the engineer at the
    technical ladder."""
    src = b.eval("window.__ship.world.things.find(t => t.id === 'src_coffee').x")
    b.teleport(src - 6, D11)
    wait(0.3)
    if not pour_coffee(b):
        return False
    (x0, y0), (x1, y1) = flight_feet("stairs-aft-11-12")
    b.teleport(x0, y0)
    hold_until(b, "up", lambda s: s["y"] == D12 and s["mode"] == "play", 8)
    # Forward through Teppanyaki: past each grill in its lull.
    for i in (1, 0):
        f = b.eval(f"window.__ship.world.data.topdeck.flares[{i}]")
        b.teleport(f["x"] + f["half"] + 14, D12)
        wait_js(b, f"window.__ship.world.story.flares[{i}].phase(window.__ship.time.now)[0] === 'calm'", 8)
        hold_until(b, "left", lambda s: s["x"] < f["x"] - f["half"] - 10, 4)
    if carrying(b) != "coffee":
        return False
    e = person(b, "npc_engineer")
    b.teleport(e["x"] + 40, D12)
    wait(0.3)
    b.tap("e")
    return wait_flag(b, "engineer", 16)


def scenario_region7__link(b):
    """The balconies from the start link itself, `?at=balcony&cards=all` (the user's play of 2026-11-25: "Tooltip never
    shown", "The old drop through the floor is still there", "Didn't understand how I had to get down"): the hints show
    under `cards=all` too; ↓ and Space in a balcony's middle takes her to its partition and down its fin, never through
    the floor; ↑ and Space from the middle the same way up."""
    S = "window.__ship"
    b.open("?reset&play&at=balcony&cards=all")
    wait(0.8)
    home = b.state()
    # ↓ and Space where she stands, in the balcony's middle: to the partition, and down it.
    b.key("down", True); wait(0.1)
    ok = check(not js(b, f"{S}.crawling"), "↓ held where a way down is: she stays on her feet", js(b, f"{S}.crawling"))
    b.tap("space")
    b.key("down", False)
    through = False
    t0 = now()
    while now() - t0 < 8:
        st = b.state()
        part = js(b, f"{S}.bal ? {S}.bal.P.x : null")
        # (Between the floors she is at a partition, in a move: never falling in play.)
        if D9 + 2 < st["y"] < D8 - 2 and (st["mode"] == "play" or part is None or abs(st["x"] - part) > 14): through = True
        if st["y"] == D8 and st["mode"] == "play": break
        wait(0.04)
    s = b.state()
    ok &= check(s["y"] == D8 and s["mode"] == "play" and not through, "↓ and Space in the balcony's middle: to its partition and down its fin, not through the floor", (s, through))
    # The hints, under `cards=all` as in play: the first at a partition; the second there after a crossing.
    ok &= check(wait_js(b, f"({S}.world.hintLog || []).includes('Space at a partition to climb round it')", 2), "at a partition: the hint how to go round it",
                hints_shown(b))
    wait(4.2)
    side = js(b, f"{S}.partitionAt().side")
    key = "right" if side < 0 else "left"
    b.key(key, True)
    b.tap("space")
    hold_until(b, [], lambda s: s["mode"] == "play", 3)
    hold_until(b, [], lambda s: js(b, f"!!{S}.partitionAt()"), 4)
    b.key(key, False)
    ok &= check(wait_js(b, f"({S}.world.hintLog || []).some(h => h.includes('with Space to climb up or down'))", 2),
                "after a crossing, at a partition: the hint how to climb up and down", hints_shown(b))
    # ↑ and Space from a balcony's middle.
    b.hold("left" if key == "right" else "right", 0.35)
    wait(0.2)
    b.key("up", True); b.tap("space"); b.key("up", False)
    s = hold_until(b, [], lambda s: s["mode"] == "play" and s["y"] == D9, 8)
    ok &= check(s["y"] == D9 and s["mode"] == "play", "↑ and Space from the middle: to the partition and up it", s)
    # Space alone in the middle is her jump, as anywhere.
    mid = js(b, f"(u => u.x + 62)({S}.world.data.outside.units.find(u => u.y === {D9} && u.x <= {S}.player.x && {S}.player.x < u.x + 125))")
    b.teleport(mid, D9, "promenade")
    wait(0.3)
    b.tap("space")
    wait(0.25)
    ok &= check(b.state()["y"] < D9 and not js(b, f"!!{S}.bal"), "Space alone in the middle: her jump", b.state())
    # Inside a balcony cabin, what its deck's balconies draw over her is put away (the user: "The towels are shown through
    # the player and through the cabin's wall"): the rail towels, the perched gulls, the fronts, the partitions.
    d = room(b, "balcabin8m")["doors"][1]
    b.teleport(d["outX"], D8, "promenade")
    wait(0.4)
    towels = f"{S}.shellSlopes.filter(e => e.balcony && e.gfx.texture && e.gfx.texture.key === 'rail-towel')"
    ok &= check(js(b, f"{towels}.length") > 50 and js(b, f"{towels}.filter(e => e.deck === 8).every(e => Math.abs(e.gfx.y - ({D8} - {S}.world.data.outside.rail)) < 1)"),
                "the rail towels are their own deck's", js(b, f"{towels}.length"))
    b.tap("e")
    wait(1.2)
    ok &= check(js(b, f"{S}.rooms.some(r => r.room && r.room.visible)") and js(b, f"{S}.shellSlopes.filter(e => e.balcony && e.deck === 8).every(e => e.gfx.alpha === 0)"),
                "in the cabin: nothing of deck 8's balconies is drawn across it", b.state())
    b.shot("region7-cabin-in")
    # Into her own balcony cabin the moment the game loads, Bumbot's glimpse still running on the next rail: he and the
    # gull are the balconies' too (the user: they crossed the cabin's picture).
    b.open("?reset&play&at=balcony&cards=all")
    wait(0.3)
    b.tap("e")
    wait(0.9)
    over = js(b, f"{S}.shellSlopes.filter(e => e.balcony && e.deck === 9 && e.gfx.texture && ['bumbot', 'things'].includes(e.gfx.texture.key) && e.gfx.active).map(e => [e.gfx.texture.key, e.gfx.alpha])")
    ok &= check(js(b, f"{S}.rooms.some(r => r.room && r.room.visible)") and any(k == "bumbot" for k, _ in over) and all(a == 0 for _, a in over),
                "in her cabin at once: Bumbot and the gull on the next rail are not drawn across it", over)
    b.shot("region7-cabin-glimpse")
    # A partition's fin is in two parts, each its own deck's side: what lies in the cut-away of the deck above (8 px over
    # its floor, 16 under) goes with that deck (the user: white stubs along the corridor's floor).
    details = json.loads(next(q["value"] for q in json.loads((ROOT / "maps" / "ship.json").read_text(encoding="utf8"))["properties"] if q["name"] == "shellDetails"))
    x = js(b, f"{S}.world.data.outside.partitions.find(q => q.y === {D8} && q.upAft).x") - 3
    parts = sorted((sh[2], sh[4], owner) for owner, shapes in details.items() for sh in shapes if sh[0] == "r" and sh[1] == x and sh[3] == 6 and D9 - 8 <= sh[2] < D8 - 116 and sh[5] == "#f4f4f4")
    ok &= check(len(parts) == 2 and parts[0][:2] == (D9 - 8, 24) and parts[1][:2] == (D9 + 16, 12) and parts[0][2].split(":")[0] == "9" and parts[1][2].split(":")[0] == "8",
                "the fin over a deck 8 partition: 24 px with deck 9's side, 12 px with deck 8's", parts)
    b.teleport(x, D9, "inside")
    wait(1.2)
    owner = parts[0][2] if parts else ""
    shown = js(b, f"{S}.shellSlopes.filter(e => String(e.deck) === {json.dumps(owner)} && e.gfx.type === 'Graphics' && !e.balcony && !e.always && !e.foot && e.gfx.alpha > 0).length")
    ok &= check(js(b, f"{S}.viewDeck") == 9 and shown == 0, "in deck 9's corridor behind it: the ship's side's details of deck 9, that part among them, are put away", (owner, shown, js(b, f"{S}.viewDeck")))
    b.shot("region7-corridor9")
    return ok


def scenario_checkpoints(b):
    """Her one checkpoint (§5.5; the user, 2026-11-30): the lamp she passed last is the only one lit and where she comes
    back; passing another lights it and puts the one before out; with a load in her hands a lamp does nothing, and her
    checkpoint stays the one before she took it; free of it, a lamp switches at once, the one she stands at too; a hit
    with the load brings her back to that one; behind a door shut to her it is still her checkpoint (it was the old
    rule's, `region7.shut`, gone with it)."""
    S = MS
    lit = lambda: b.eval(f"{S}.checkpoints.filter(c => c.active).map(c => c.id)")
    mine = lambda: b.eval(f"{S}.save.lastCheckpoint")
    cpx = lambda cid: b.eval(f"{S}.checkpoints.find(c => c.id === '{cid}').x")

    def past(cid, keys="right", lead=40):
        x = cpx(cid)
        b.teleport(x - lead if keys == "right" else x + lead, D4)
        hold_until(b, keys, lambda st: (st["x"] > x + 12) if keys == "right" else (st["x"] < x - 12), 3)
        wait(0.2)

    b.open("?reset&play&at=deck4")
    wait(0.5)
    ok = check(lit() == ["cp_crew"] and mine() == "cp_crew", "a new game: her crew cabin's lamp, the only one lit", (lit(), mine()))
    past("cp_laundry")
    ok &= check(lit() == ["cp_laundry"] and mine() == "cp_laundry", "past the laundry door's lamp at 111.6 m: it is lit, the cabin's put out", (lit(), mine()))
    past("cp_4_theatre")
    ok &= check(lit() == ["cp_4_theatre"], "past the one at 240 m: that one, the laundry's put out", lit())
    past("cp_laundry", "left")
    ok &= check(lit() == ["cp_laundry"], "back past the laundry's: that one again", lit())

    # With a load: no switch, back at the lamp before it after a hit.
    b.eval(f"{S}.world.carryBox.take('lunch')")
    past("cp_4_theatre")
    ok &= check(lit() == ["cp_laundry"] and b.eval(f"{S}.world.carry?.kind") == "lunch",
                "with the lunch in her hands, the lamp at 240 m does nothing", (lit(), b.eval(f"{S}.world.carry?.kind")))
    b.eval(f"{S}.respawn()")
    wait_js(b, f"!{S}.respawning && {S}.mode === 'play'", 4)
    wait(0.4)
    st = b.state()
    ok &= check(abs(st["x"] - cpx("cp_laundry")) < 30 and st["y"] == D4 and not b.eval(f"!!{S}.world.carry"),
                "a hit with it: back at the laundry's lamp, the load gone", st)

    # Free of the load where she stands at a lamp: it switches at once.
    b.eval(f"{S}.world.carryBox.take('lunch')")
    b.teleport(cpx("cp_4_theatre"), D4)
    wait(0.3)
    ok &= check(lit() == ["cp_laundry"], "standing at the lamp at 240 m with the load: nothing yet", lit())
    b.eval(f"{S}.world.carryBox.drop()")
    wait(0.2)
    ok &= check(lit() == ["cp_4_theatre"], "the load set down there: the lamp at 240 m is hers at once", lit())

    # Out of her door after a respawn: 2 s when nothing touches her, blinking (the user, 2026-11-30).
    b.eval("window.__noRespawnGrace = false")
    b.eval(f"{S}.respawn()")
    wait_js(b, f"!{S}.respawning && {S}.mode === 'play'", 4)
    hit = b.eval(f"{S}.scareContact({S}.player.x + 10, 'passenger', {{ vx: -60, dir: -1 }})")
    blink = set()
    for _ in range(6):
        blink.add(b.eval(f"{S}.player.alpha"))
        wait(0.08)
    wait(2.0)
    late = b.eval(f"{S}.isSafe()")
    ok &= check(hit is None and blink == {0.5, 1} and not late, "out of her door after a respawn: nothing touches her for 2 s, and she blinks",
                (hit, sorted(blink), late))
    b.eval("window.__noRespawnGrace = true")

    # Behind a door shut to her (deck 9's one-way door at 202 m): still her one checkpoint.
    b.eval(f"{S}.reachCheckpoint('cp_9_mid')")
    b.eval(f"{S}.scareFrom = {{ x: {exact_x(207.6)}, y: {D9} }}")
    ok &= check(b.eval(f"{S}.checkpoint().id") == "cp_9_mid" and lit() == ["cp_9_mid"],
                "hit past deck 9's one-way door: back at her lamp at 190 m", (b.eval(f"{S}.checkpoint().id"), lit()))
    b.eval(f"{S}.scareFrom = null")
    return ok


def scenario_eaters(b):
    """A tangerine thrown at them (the user, 2026-11-30): deck 5's two strollers, the pacer, the three at Shore excursions'
    posters (the cleaner too until 2026-12-18: on the midship stairs since, out of its way), and deck 4's tourist take it into their hand and eat it where they stand (their `bite`, three
    bites), out of her way meanwhile, then go on; the tourist, done, holds his map out to her while she is near, no
    checkpoint; the minibar stewardess and the towel steward turn their backs as at a door, passable, the tangerine gone.
    (The housekeeper's quicker run was taken out, the user: "Let the tangerine just roll by".)"""
    S = MS
    mv = lambda mid: f"{S}.world.movers.find(m => m.def?.id === '{mid}')"

    def throw_at(P, deck, side=-1, gap=60):
        """She stands `gap` px to the side of P (one of a mover's people) facing them, and throws (F)."""
        x = b.eval(f"{P}.x")
        b.teleport(x + side * gap, deck)
        wait(0.3)
        b.eval(f"{S}.save.tangerines = 3; {S}.refreshHud(); {S}.player.setFlipX({'false' if side < 0 else 'true'}); {S}.lastMishap = null")
        b.tap("f")

    # (Eating: washed 60% of their place's wash, the tangerine in their hand washed as much, the user, 2026-11-30.)
    WASHED = ("(p => {{ const h = {S}.highlight, lv = h.figureLevel(p), r = p.eatImg && h.rest.get(p.eatImg);"
              " return !!r && Math.abs(p.washK - lv.k * 0.6) < 0.02 && Math.abs(r.k - p.washK) < 0.02; }})({P})")

    b.open("?reset&play&at=deck5")
    wait(0.5)
    b.eval(WATCH)
    ok = True
    for mid, k, label in (("haz_stroll_5", 0, "the woman strolling in the atrium"), ("haz_stroll_5", 1, "the man strolling beside her"),
                          ("haz_pacer_5", 0, "the man pacing on his phone"), ("haz_line_5", 1, "the woman with the leaflet at the posters"),
                          ("haz_line_5", 2, "the man in the white hat"), ("haz_line_5", 3, "the woman with the ponytail"),
                          ("haz_line_5", 0, "Shore excursions' agent"),
                          ("haz_host_5", 0, "the maitre d' at the Seven Seas")):
        P = f"{mv(mid)}.people[{k}]"
        b.eval(f"(p => {{ p.waitUntil = 1e12; p.lookUntil = 0; p.walkUntil = 0; }})({P})")
        throw_at(P, D5)
        took = wait_js(b, f"!!{P}.eating", 3)
        free = wait_js(b, f"{P}.blocking === false && {S}.loose.all.length === 0", 1)
        washed = wait_js(b, WASHED.format(S=S, P=P), 2)
        ok &= check(washed, f"{label}: washed a little less while eating, the tangerine as much", b.eval(f"[{P}.washK, !!{P}.eatImg]"))
        done = wait_js(b, f"!{P}.eating", 12)
        ok &= check(took and free and done and b.eval(f"{S}.lastMishap") is None,
                    f"{label}: takes the tangerine, eats it out of her way, three bites, and is done", (took, free, done, b.eval(f"{S}.lastMishap")))
        b.eval(f"{P}.waitUntil = 0")

    # The porter (deck 4) and the paper round's boy (deck 5), who ate before: the same wash.
    b.open("?reset&play&at=deck4")
    wait(0.5)
    P = f"{S}.world.people.byId.haz_porter"
    b.eval(f"(p => {{ p.pausedUntil = {S}.time.now + 60000; }})({P})")
    throw_at(P, D4, side=1, gap=90)
    ok &= check(wait_js(b, f"!!{P}.eating", 6) and wait_js(b, WASHED.format(S=S, P=P), 2),
                "the porter: washed a little less while eating, the tangerine as much", b.eval(f"[{P}.washK, !!{P}.eatImg]"))
    b.open("?reset&play&at=deck5")
    wait(0.5)
    sk = mv("haz_papers_5")
    P = f"{sk}.p"
    b.teleport(b.eval(f"{sk}.x") + 70, D5)
    wait(0.3)
    b.eval(f"{S}.save.tangerines = 3; {S}.refreshHud(); {S}.player.setFlipX(true)")
    b.tap("f")
    ok &= check(wait_js(b, f"!!{P}.eating", 4) and wait_js(b, WASHED.format(S=S, P=P), 2),
                "the paper round's boy: washed a little less while eating, the tangerine as much", b.eval(f"[{P}.washK, !!{P}.eatImg]"))

    # The tourist: no stop at his door now; his tangerine, then his map to her, no checkpoint.
    b.open("?reset&play&at=tourist4")
    wait(0.5)
    b.eval(WATCH)
    b.eval(f"window.__respawns = 0")
    T = f"{mv('haz_lost_4')}.people[0]"
    ok &= check(b.eval(f"{T}.plan.every(s => !s.look)"), "the tourist's walk has no stop at a door", b.eval(f"{T}.plan"))
    b.eval(f"{T}.waitUntil = 1e12")
    throw_at(T, D4, side=1, gap=70)
    took = wait_js(b, f"!!{T}.eating", 3)
    shown = wait_js(b, f"{T}.showing === 'map'", 12)
    back = wait_js(b, f"!{T}.showing || {T}.showing === 'after'", 8)
    ok &= check(took and shown and back and b.eval("window.__respawns") == 0 and b.state()["mode"] == "play",
                "the tourist eats it, then holds his map out to her, and she stays where she is", (took, shown, back, b.eval("window.__respawns")))

    # The minibar stewardess and the towel steward: their backs, passable, the tangerine gone.
    for mid, at, label in (("haz_minibar_4", "minibar4", "the minibar stewardess"), ("haz_towelman_4", "towels4", "the towel steward")):
        b.open(f"?reset&play&at={at}")
        wait(0.5)
        P = f"{mv(mid)}.people[0]"
        b.eval(f"(p => {{ p.waitUntil = 1e12; p.lookUntil = 0; }})({P})")
        throw_at(P, D4)
        turned = wait_js(b, f"{S}.time.now < ({P}.turnedUntil ?? 0)", 3)
        # (She turns on the mover's next update, a frame after the tangerine reaches her.)
        wait_js(b, f"{P}.blocking === false && {P}.sprite.frame.name === {P}.meta.back", 1)
        st = b.eval(f"[{P}.blocking, {P}.sprite.frame.name === {P}.meta.back, {S}.loose.all.length]")
        x = b.eval(f"{P}.x")
        b.eval(f"{S}.lastMishap = null")
        hold_until(b, "right", lambda st: st["x"] > x + 20, 3)
        ok &= check(turned and st == [False, True, 0] and b.eval(f"{S}.lastMishap") is None,
                    f"{label}: her back turned as at a door, the tangerine gone, and she walks by", (turned, st, b.eval(f"{S}.lastMishap")))

    # Deck 6's fill (2026-12-02): the photographer, the model ship's guest, the gallery's three and the two power walkers
    # eat it; the library assistant and the usher, their hands full, turn their backs.
    b.open("?reset&play&did=bb1,lunch,bb_lift")
    wait(0.5)
    b.eval(WATCH)
    b.eval(f"(j => {{ if (j) j.pausedUntil = 1e12; }})({S}.world.people.list.find(p => p.who === 'jogger'))")
    for mid, k, label, route in (("haz_studio_6", 0, "the Photo Studio's photographer", "inside"),
                                 ("haz_modelguest_6", 0, "the model ship's guest", "inside"),
                                 ("haz_gallery", 0, "the gallery's man in the flowered shirt", "inside"),
                                 ("haz_gallery", 1, "the gallery's woman in the sun hat", "inside"),
                                 ("haz_gallery", 2, "the gallery's man in the cap", "inside"),
                                 ("haz_walkers_6", 0, "the power walker in pink", "promenade")):
        P = f"{mv(mid)}.people[{k}]"
        b.eval(f"(p => {{ p.waitUntil = 1e12; p.lookUntil = 0; p.walkUntil = 0; }})({P})")
        if mid == "haz_walkers_6":
            b.eval(f"{mv(mid)}.waitUntil = 1e12")
        x = b.eval(f"{P}.x")
        b.teleport(x - 60, D6, route)
        wait(0.3)
        b.eval(f"{S}.save.tangerines = 3; {S}.refreshHud(); {S}.player.setFlipX(false); {S}.lastMishap = null")
        b.tap("f")
        took = wait_js(b, f"!!{P}.eating", 3)
        done = wait_js(b, f"!{P}.eating", 12)
        ok &= check(took and done and b.eval(f"{S}.lastMishap") is None, f"{label}: takes the tangerine and eats it", (took, done))
        b.eval(f"{P}.waitUntil = 0")
    # (And deck 7's popsicle seller, row 91, 2026-12-05.)
    for mid, label, deck in (("haz_assistant_6", "the library assistant", D6), ("haz_usher_6", "the usher", D6),
                             ("haz_seller_7", "the popsicle seller", D7)):
        P = f"{mv(mid)}.people[0]"
        b.eval(f"(p => {{ p.waitUntil = 1e12; p.lookUntil = 0; }})({P})")
        x = b.eval(f"{P}.x")
        b.teleport(x - 60, deck)
        wait(0.3)
        b.eval(f"{S}.save.tangerines = 3; {S}.refreshHud(); {S}.player.setFlipX(false); {S}.lastMishap = null")
        b.tap("f")
        turned = wait_js(b, f"{S}.time.now < ({P}.turnedUntil ?? 0)", 3)
        ok &= check(turned and b.eval(f"{S}.loose.all.length") == 0, f"{label}: her hands full, her back turned, the tangerine gone",
                    (turned, b.eval(f"{S}.loose.all.length")))

    return ok


def scenario_region7__hammock(b):
    """The crew's hammock at the boat walkway's forward end (part 11's row H; the user, 2026-12-06): E at it, she gets in
    (from anywhere along it she runs to her place; its own clip, the world's empty hammock hidden while hers shows it) and the books she carries are in the row; E reads
    one (its page); Esc gets her out, on her own standing frame where she got in, facing aft, the hammock back."""
    S, L = "window.__ship", "window.__ship.world.library"
    b.open("?reset&play&cards=all&books=3")
    h = js(b, f"(t => ({{ x: t.x, y: t.y }}))({S}.world.things.find(t => t.id === 'src_hammock_7'))")
    b.teleport(h["x"] + 60, h["y"], "promenade")         # (its aft part: E anywhere along it, she runs to her place)
    wait(0.5)
    b.tap("e")
    wait_js(b, f"!!{L}.choosing", 5)
    pic = js(b, f"[{L}.readingPic.texture.key, {L}.readingPic.frame.name, {S}.player.visible, "
                f"{S}.world.things.find(t => t.id === 'src_hammock_7').items[0].alpha]")
    sit = js(b, "window.__ship.cache.json.get('hammock-meta').sit")
    ok = check(pic == ["hammock-clips", sit[-1], False, 0] and js(b, f"JSON.stringify({L}.choosing.books)") == "[3]",
               "E at the hammock: she gets in (its own clip, the world's hammock hidden), her book in the row", pic)
    b.tap("e")
    wait_js(b, f"!{L}.choosing && {S}.uiLayer.list.some(o => o.texture && o.texture.key === 'page-3')", 4)
    wait(0.6)
    ok &= check(True, "E: she opens it, its first page shows")
    b.tap("e")
    wait_js(b, f"!!{L}.choosing", 4)
    b.tap("escape")
    wait_js(b, f"!{L}.reading && {S}.mode === 'play'", 4)
    st = js(b, f"[{S}.player.x, {S}.player.visible, {S}.player.flipX, {S}.player.frame.name, "
               f"{S}.world.things.find(t => t.id === 'src_hammock_7').items[0].alpha]")
    ok &= check(st[1:] == [True, False, 0, 1] and abs(st[0] - (h["x"] - 14)) <= 1,
                "Esc: she gets out, standing at the hammock's middle where she got in, facing aft, the hammock back", st)
    return ok


def scenario_region7__mask(b):
    """His sleep mask (§4 2.1, thing 14; deck 10's first balcony, the plan's §7f P3): not there before the table scene;
    after it, on the slats of deck 12's long lounger set on that balcony (the user's placing), and E takes it. The
    balconies' fixes of the same day (the user, 2026-11-21): ↓ and jump drops her only where a floor lies one deck
    under her (none under this balcony: she stays; the next one's drops her onto deck 9's), and her picture is cut at
    a partition and at the row's end (a stand-in of her, `balconyPic`, cropped to the balcony)."""
    S = "window.__ship"
    mask = f"{S}.world.things.find(t => t.id === 'keep_sleepmask')"
    lounger = ("JSON.stringify((() => { const out = []; const walk = l => { for (const o of l) { if (o.list) walk(o.list);"
               " if (o.frame?.name === 'sunlounger-long-w20' && o.y === %d) { const r = o.getBounds(); out.push([Math.round(r.x), Math.round(r.bottom)]); } } };"
               f" walk({S}.children.list); return out; }})())") % D10
    b.open("?reset&play&at=mask10")
    wait(0.4)
    ok = check(not b.eval(f"!!({mask}?.pick?.visible)"), "before the table scene: no mask on the lounger")
    got = json.loads(b.eval(lounger))
    ok &= check([3519, D10] in got, "the long lounger on deck 10's first balcony", got)
    # ↓ and jump: on the first balcony nothing is under her (decks 9 and 8 have none there): she stays on it.
    b.teleport(3610, D10, route="promenade")
    wait(0.3)
    b.key("down", True); b.tap("space"); b.key("down", False)
    wait(1.5)
    s = b.state()
    ok &= check(s["y"] == D10 and s["mode"] == "play", "no way down where no balcony is under her", s)
    b.eval("window.__ship.progress.learn('socks')")       # (her moves on the balconies are the grip socks')
    b.teleport(3640, D10, route="promenade")
    wait(0.3)
    b.key("down", True); b.tap("space"); b.key("down", False)
    s = hold_until(b, [], lambda s: s["mode"] == "play" and s["y"] != D10, 8)
    wait(0.3)
    s = b.state()
    ok &= check(s["y"] == D9, "aft of that partition a balcony is under her: down its fin to deck 9's", s)
    # Her picture cut at the partition: walking aft into it, the stand-in reaches no further than the panel.
    b.teleport(3600, D10, route="promenade")
    wait(0.2)
    b.hold("right", 0.5)
    # (Where the stand-in shows: its crop in the frame's columns, counted from the other side when it is turned.)
    cut = json.loads(b.eval(f"JSON.stringify((() => {{ const q = {S}.balconyPic, p = {S}.player, c = q._crop, rw = p.width;"
                            " const left = p.x - p.displayOriginX, b = p.flipX ? rw - c.x : c.x + c.width;"
                            f" return {{ shown: q.visible, right: Math.round(left + b), own: p._crop.width }}; }})())"))
    ok &= check(cut["shown"] and cut["right"] <= 3625 and cut["own"] == 0, "at a partition her picture stops at its panel", cut)
    b.close_up("mask-partition", 3620, D10 - 24, 100, 60, 6)
    b.open("?reset&play&at=mask10&did=table")
    wait(0.4)
    pick = b.eval(f"[{mask}.pick.visible, {mask}.pick.x, {mask}.pick.y]")
    ok &= check(pick == [True, exact_x(64.417), D10 - 12], "after it: on the lounger's slats", pick)
    b.close_up("mask-lounger", 3560, D10 - 24, 120, 60, 6)
    b.teleport(exact_x(64.417), D10, route="promenade")
    wait(0.3)
    b.tap("e")
    wait(0.4)
    ok &= check("keep:him:sleepmask" in b.eval(f"{S}.save.keeps"), "E takes it, his", b.eval(f"{S}.save.keeps"))
    return ok


def scenario_region7__cards(b):
    """Deck 9's row 79 (part 11, the user, 2026-12-12): the card players on the balcony 107.1 to 109.7 m, their loop played
    (`OCCUPIED_LOOP`); round the partition at its forward end she sees them from the rail, never sets foot on it, "Oh,
    sorry!" (24); and the gull on the rail at 88.1 m, met round the partition forward of it: it dives onto her (20)."""
    S = "window.__ship"
    D9 = floor_y(9)
    CARDS = f"{S}.world.movers.find(m => m.def?.id === 'haz_cards')"
    GULL = f"{S}.world.movers.find(m => m.def?.id === 'gull_9_4')"
    b.open("?reset&play&at=cards9&cards=all")
    wait(0.3)
    o = js(b, f"{CARDS}.def")
    ok = check(o and o["x0"] == 5625 and o["y"] == D9, "the card players' balcony on deck 9, 107.1 m to 109.7 m", o)
    seen = set()
    for _ in range(40):
        wait(0.1)
        seen.add(b.eval(f"{CARDS}.img.frame.name"))
    ok &= check(len(seen) >= 12, "their loop plays: a frame after another", sorted(seen))
    b.key("right", True)
    hold_until(b, [], lambda s: js(b, f"!!{S}.partitionAt()"), 3)
    b.tap("space")
    # (Her round is scripted from the tap; she is watched until the fright's word comes.)
    far, t0, got = 0, now(), False
    while now() - t0 < 4 and not got:
        far = max(far, b.state()["x"])
        got = "sorry" in alert(b)
        wait(0.05)
    b.key("right", False)
    ok &= check(far < o["x0"] + 6, "seen from the rail, she never sets foot on it", (far, o["x0"]))
    ok &= check(got, "round its partition: \"Oh, sorry!\" (24)", alert(b))
    b.shot("region7-cards")
    # The gull, from two balconies forward of it: round the partition and on.
    b.open("?reset&play&at=gull9fwd&cards=all")
    wait(0.3)
    g = js(b, f"{GULL}.def")
    ok &= check(g and abs((g["x"] - 480) / 48 - 88.1) < 0.2 and g["floor"] == D9, "a gull on deck 9's rail at 88.1 m", g)
    b.key("right", True)
    hold_until(b, [], lambda s: js(b, f"!!{S}.partitionAt()"), 3)
    b.tap("space")
    states, t0, hit = set(), now(), False
    while now() - t0 < 6 and not hit:
        states.add(b.eval(f"{GULL}.state"))
        hit = b.state()["mode"] == "scripted" and "Shoo" in alert(b)
        wait(0.05)
    b.key("right", False)
    b.shot("region7-gull9")
    ok &= check(hit and "dive" in states, "round onto its balcony, it dives onto her (20)", (sorted(states), alert(b)))
    return ok


def scenario_region7__lockedout(b):
    """Deck 10's guest locked out on his balcony (10BD, the Refinement session, 2026-12-14; src/world/lockedout.js): his round, the same
    whatever she does (waves, pulls at the handle, knocks, pulls, lets go), his fists on it; her dash past him does nothing; a tangerine
    bounces off him; his door is shut from outside, also with every lock open; from his cabin he is seen through its window; let in,
    the door stands open on both sides and he is gone from the balcony."""
    S = "window.__ship"
    K = mover("npc_balcony_guest")
    D10 = floor_y(10)
    st = lambda: b.eval(f"{K}.state()")

    def round_of_his(act=None):
        parts = []
        for _ in range(95):
            k = st()
            if not parts or parts[-1] != (k["clip"], k["part"]):
                parts.append((k["clip"], k["part"]))
            if act:
                act()
            wait(0.1)
        return parts

    whole = ["wave", "grip", "tug", "turn", "rap", "turn", "tug", "grip"]
    b.open("?reset&play&at=lockout10&cards=all&tangerines=infinite", start=None)
    wait(0.5)
    ok = check(st()["on"] and route(b) == "promenade", "the link: she is on his balcony, he at his door", (st(), b.state()))
    got = round_of_his()
    ok &= check({p for _, p in got} == set(range(8)) and all(whole[p] == c for c, p in got), "she standing by: his whole round", got)
    got = round_of_his(lambda: b.tap("space"))
    ok &= check({p for _, p in got} == set(range(8)), "she jumping by him: the same round", got)
    # Her dash.
    b.teleport(11772, D10, "promenade")
    b.eval(f"{S}.player.setFlipX(false); {S}.lastMishap = null")
    b.tap("d")
    wait(1.0)
    ok &= check(b.state()["x"] > 11850 and not b.eval(f"!!{S}.lastMishap") and st()["clip"] in whole, "her dash past him: nothing to either", (b.state(), st()))
    # A tangerine.
    b.teleport(11760, D10, "promenade")
    wait(1.3)
    b.eval(f"{S}.player.setFlipX(false)")
    b.tap("f")
    # (It may roll back to her feet, and be hers again.)
    way = []
    for _ in range(40):
        wait(0.05)
        way += [round(x) for x in b.eval(f"{S}.loose.all.map(t => t.img.x)")]
    ok &= check(bool(way) and 11800 < max(way) < 11850 and way[-1] < max(way) - 15, "a tangerine bounces back off him", way)
    # His door, from outside.
    gr = room(b, "guest10")
    b.teleport(gr["doors"][1]["outX"], D10, "promenade")
    wait(0.2)
    b.tap("e")
    wait(0.6)
    ok &= check(route(b) == "promenade" and "guest" not in flags(b), "every lock open, his door still doesn't open from outside", route(b))
    b.shot("region7-lockedout")
    # His cabin: his face in the door's window; let in.
    b.open("?reset&play&at=towels10&did=bb1&cards=hk", start=None)
    wait(0.4)
    b.teleport(gr["doors"][0]["outX"], D10)
    wait(0.3)
    b.tap("e")
    wait(1.0)
    b.teleport(gr["doors"][1]["x"] - 70, D10, "guest10")
    wait(0.3)
    ok &= check(route(b) == "guest10" and st()["face"], "in his cabin: he is seen through the door's window", st())
    b.shot("region7-lockedout-in")
    b.teleport(gr["doors"][1]["x"], D10, "guest10")
    b.tap("e")
    ok &= check(wait_flag(b, "guest", 10), "E at the door lets him in", flags(b))
    ok &= check(not st()["face"] and not st()["on"] and b.eval(f"!{S}.world.rooms.guest10.front && {S}.world.story.ajar.guest10[0].texture.key") == "guest-door-open",
                "his door stands open inside and out, he is gone from the balcony", st())
    b.shot("region7-lockedout-home")
    return ok


def scenario_region7__beach(b):
    """Deck 10's row 79 (part 11, 10AQ and 10AR, the user, 2026-12-13), walked forward as their links have it: the washing
    line at 99.4 m with a family's beach laundry, waded at half her speed on the floor, no partition where it stands; on
    round the five partitions after it; and the gull on the rail at 85.6 m, lingered by: it dives onto her (20)."""
    S = "window.__ship"
    D10 = floor_y(10)
    LINE = f"{S}.world.movers.find(m => m.def?.id === 'haz_line_10c')"
    GULL = f"{S}.world.movers.find(m => m.def?.id === 'gull_10_4')"
    # (A partition ahead of her, forward: one just rounded, at her back, still answers `partitionAt`.)
    AHEAD = (f"{S}.mode === 'play' && !!{S}.partitionAt() && {S}.world.data.outside.partitions"
             f".some(q => q.y === {D10} && q.x < {S}.player.x && q.x > {S}.player.x - 20)")
    b.open("?reset&play&at=line10&cards=all")
    wait(0.3)
    d = js(b, f"{LINE}.def")
    ok = check(d and d["y"] == D10 and abs((d["x"] - 480) / 48 - 99.4) < 0.2, "a washing line on deck 10 at 99.4 m", d)
    ok &= check(js(b, f"{LINE}.clothes.texture.key") == "balcony-washing-7", "its laundry is its own: the beach day's")
    b.key("left", True)
    hold_until(b, [], lambda s: js(b, f"{S}.wading"), 3)
    wait(0.2)
    v = js(b, f"[{S}.player.body.velocity.x, {S}.player.y]")
    b.shot("region7-beach")
    ok &= check(-100 < v[0] < -40 and abs(v[1] - D10) < 2, "in its washing she wades on the floor at half her speed", v)
    # On forward, a press of Space at each partition, to the balcony aft of the gull's.
    rounds, t0 = 0, now()
    while b.state()["x"] > 4760 and now() - t0 < 20:
        if js(b, AHEAD):
            b.tap("space")
            rounds += 1
            wait(0.3)
        wait(0.05)
    b.key("left", False)
    ok &= check(b.state()["x"] <= 4760 and rounds == 4, "on forward round four partitions to the balcony aft of the gull's", (b.state()["x"], rounds))
    # The gull, from its own link: round the partitions aft of it, and she lingers.
    b.open("?reset&play&at=gull10&cards=all")
    wait(0.3)
    g = js(b, f"{GULL}.def")
    ok &= check(g and abs((g["x"] - 480) / 48 - 85.6) < 0.2 and g["floor"] == D10, "a gull on deck 10's rail at 85.6 m", g)
    b.key("left", True)
    t0 = now()
    while b.state()["x"] > 4590 and now() - t0 < 8:
        if js(b, AHEAD):
            b.tap("space")
            wait(0.3)
        wait(0.05)
    b.key("left", False)
    states, t0, hit = set(), now(), False
    while now() - t0 < 6 and not hit:
        states.add(b.eval(f"{GULL}.state"))
        hit = b.state()["mode"] == "scripted" and "Shoo" in alert(b)
        wait(0.05)
    b.shot("region7-gull10")
    ok &= check(hit and "dive" in states, "she lingers by it: it dives onto her (20)", (sorted(states), alert(b), b.state()["x"]))
    return ok


def scenario_region8(b):
    """Region 8 (docs/build-plan.md, step 8): the climb from the Great Outdoors onto deck 12's aft
    terrace, Los Lobos' pinata, Teppanyaki's flares, the old lady on her sunbed and her mojito, the
    court's balls and its quirk, the engineer's coffee and the technical ladder, the funnel's
    stairway in its gusts, the horn and what it sets off (the card, the parasol, the book), the
    engineer's book, the telescope, and the glide down the atrium."""
    enter_region7(b)
    # (She has met Washie: set down at his café's door she would be his first, `region6.washie`.)
    b.eval("(P => { ['guest', 'riv_walkway', 'washie'].forEach(f => P.setFlag(f)); P.open('regions', 7); })(window.__ship.progress)")
    wait(1.0)
    b.eval("window.__ship.lockedUntil = 0; window.__ship.alert.setVisible(false)")
    W, T = "window.__ship.world", "window.__ship.world.data.topdeck"
    NOW = "window.__ship.time.now"
    lit = lambda: save_list(b, "activated")
    # Before region 8: the fans are on the aft stairs, the carpenter on the midship flight; no coffee yet.
    go(b, 11, 193.354)
    b.hold("right", 0.3)
    ok = check("cp_garden" in lit(), "the Garden Cafe's service door is lit on the way", lit())
    s = climb(b, "stairs-aft-11-12", 0.8)
    ok &= check(s["y"] == D11 and b.eval("window.__ship.lastBlocked?.shrug") and b.eval(f"{mover('blk_fan_c11')}.state().visible"),
                "the aft flight up to deck 12: the fan sits on it", b.eval("window.__ship.lastBlocked"))
    wait(1.0)
    src = b.eval(f"{W}.things.find(t => t.id === 'src_coffee').x")
    b.teleport(src - 6, D11)
    b.tap("e")
    wait(0.2)
    ok &= check(not carrying(b), "no coffee to take before the engineer has asked", carrying(b))
    # The climb from the machine: up the sun cover's post in the socks (↑ and Space), along the cover, over the rail.
    # (Early in a lull of the terrace's gusts: a jump in one falls short.)
    tg = f"({NOW} / 1000) % {W}.data.topdeck.terrace.gust.every < 2.2"
    wait_js(b, tg, 9)
    s = climb_post(b, 233, 1, D11)
    ok &= check(s["y"] < D11 - 100, "↑ and Space at the sun cover's post: she climbs it onto the canvas", s)
    # (To the rail's foot, however long that takes: a jump begun short of it meets the rail's side.)
    hold_until(b, "left", lambda s: s["x"] < exact_x(220) + 9, 6)
    wait_js(b, tg, 9)
    b.hold(["left", "space"], 0.8)
    b.hold("left", 0.4)
    s = b.state()
    ok &= check(s["y"] == D12 and 8 in save_list(b, "regions"), "along the cover and over the rail: deck 12's aft terrace, region 8", s)
    b.shot("region8-terrace")
    ok &= check(not person(b, "blk_fan_a")["on"] and person(b, "amb_sportsbar_a")["on"], "the fans are off the stairs, in the Sports Bar",
                (person(b, "blk_fan_a"), person(b, "amb_sportsbar_a")))
    ok &= check(b.eval(f"{mover('sportsbar')}.state()")["shown"] == ["open"] and not b.eval(f"{mover('blk_fan_c11')}.state().visible"), "the bar is open, the stairs free",
                b.eval(f"{mover('sportsbar')}.state()"))
    ok &= check(b.eval(f"{mover('blk_carpenter')}.state().on"), "the carpenter stays on the midship flight until the horn (the user, 2026-12-14)")
    pocket = b.state()["tangerines"]
    b.eval("window.__ship.save.tangerines = 0; window.__ship.refreshHud()")   # (with one on her the gull takes it instead: 1.2a)
    # The terrace's gull: lingering by it, a swoop.
    g = b.eval(f"{T}.terrace.gull")
    b.teleport(g["x"] - 40, D12)
    # (Within 8 s: 2 s lingering, 1 s marking her, the dive, and before them its flight back to its
    # rail if it is off it. 6 s ran out 13 ms before the swoop when it was flying back.)
    got = scared(b, "Shoo", 8.0)
    ok &= check(got, "lingering by the gull on the terrace's rail: swooped", "" if got else b.eval(
        f"(g => [g.state, Math.round(g.linger * 10) / 10, Math.round(g.at - window.__ship.time.now), Math.round((g.awayUntil ?? 0) - window.__ship.time.now),"
        f" window.__ship.mode, window.__ship.route, g.route, Math.round(window.__ship.player.x - g.def.x), Math.round(window.__ship.player.y - g.def.floor)])"
        f"(window.__ship.world.movers.find(m => m.def === window.__ship.world.data.topdeck?.terrace?.gull || (m.def && m.def.x === {g['x']} && m.constructor.name === 'PerchGull')))"))
    wait(3.0)
    s = b.state()
    ok &= check(s["y"] == D11 and abs(s["x"] - exact_x(193.354)) < 40, "she comes back at the Garden Cafe's door, a deck down", s)
    b.eval(f"window.__ship.save.tangerines = {pocket}; window.__ship.refreshHud()")
    # Up the aft stairs now, and aft to Los Lobos: the pinata hangs in the way.
    s = climb(b, "stairs-aft-11-12", 3.4)
    ok &= check(s["y"] == D12, "the aft stairs are free: up to deck 12's lobby", s)
    px = b.eval(f"{W}.breakables.find(t => t.id === 'sec_pinata').x")
    b.teleport(px - 70, D12)
    b.hold("right", 1.0)
    s = b.state()
    ok &= check(abs(s["x"] - (px - 16)) < 6, "walking, the pinata stops her", s["x"] - px)
    b.key("down", True)
    wait(0.15)
    b.key("right", True)
    wait(1.5)
    b.key("right", False)
    b.key("down", False)
    wait(0.3)
    s = b.state()
    ok &= check(s["x"] > px + 40 and "sec_pinata" not in save_list(b, "broken"), "on hands and knees she goes under it", s["x"] - px)
    b.eval("window.__ship.save.tangerines = Math.max(window.__ship.save.tangerines, 1)")
    b.tap("d")
    wait(0.1)
    b.hold("left", 1.1)
    wait(0.4)
    took = [t for t in save_list(b, "collected") if "pinata" in t]
    ok &= check("sec_pinata" in save_list(b, "broken") and len(took) == 2, "the dash goes through it: two tangerines come down", took)
    b.shot("region8-pinata")
    # Teppanyaki: the flares, each after its chef's flourish.
    f = b.eval(f"{T}.flares[1]")
    fl = f"{W}.story.flares[1].phase({NOW})[0]"
    b.teleport(f["x"] + f["half"] + 16, D12)
    wait_js(b, fl + " === 'on'", 9)
    wait(0.4)
    b.shot("region8-flare")
    wait_js(b, fl + " === 'calm'", 4)
    s = hold_until(b, "left", lambda s: s["x"] < f["x"] - f["half"] - 10, 4)
    ok &= check(s["mode"] == "play" and s["x"] < f["x"] - f["half"], "in the lull she walks past the grill", s)
    # (The chef answers her coming: run at a quiet grill, his flourish starts while she is still clear
    # of it, so that the flame is up as she gets there; she stops, and it flares in front of her.)
    FL = f"{W}.story.flares[1]"
    b.teleport(f["x"] + f["half"] + 150, D12)
    wait_js(b, f"{fl} === 'calm' && {NOW} >= {FL}.coolUntil && {FL}.next - {NOW} > 600", 9)
    b.key("left", True)
    end = now() + 1.5
    while now() < end and b.eval(fl) == "calm":
        wait(1 / 30)
    b.key("left", False)
    x = b.state()["x"]
    wait_js(b, fl + " === 'on'", 2)
    ok &= check(x > f["x"] + f["half"] + 40 and b.state()["mode"] == "play",
                "running at a quiet grill: the chef's flourish starts while she is clear of it; stopped, it flares in front of her",
                (x - f["x"], b.state()["mode"]))
    b.teleport(f["x"] + 14, D12)
    got = scared(b, "Hot", 8.0)
    ok &= check(got, "at the grill when it flares: singed")
    # (19, her gag: out of the smoke her face black, her hair on end; she blinks and coughs.)
    GAG = f"{W}.story.flares[1].pic"
    seen_gag = set()
    end = now() + 9
    while now() < end and b.state()["mode"] != "play":
        seen_gag.add(b.eval(f"{GAG}?.anims.currentAnim?.key ?? null"))
        wait(0.1)
    ok &= check({"gags-flare-blink", "gags-flare-cough"} <= seen_gag and b.state()["mode"] == "play",
                "sooty, her hair on end, she blinks and coughs out a puff; then she is back", sorted(k for k in seen_gag if k))
    b.eval(f"{W}.carryBox.take('coffee')")
    b.teleport(f["x"] + 14, D12)
    end = now() + 8
    while now() < end and carrying(b):
        wait(0.1)
    wait(0.4)
    ok &= check(not carrying(b) and b.state()["mode"] == "play", "with a tray a flare only spills it", (carrying(b), b.state()))
    # The engineer at the technical ladder: its chain; his coffee, still hot.
    F = b.eval(f"{T}.funnel")
    b.teleport(F["ladderX"], D12)
    b.hold("up", 0.6)
    ok &= check(b.state()["mode"] == "play" and "CREW ONLY" in blocked(b), "the technical ladder is chained off", blocked(b))
    wait(1.0)
    b.eval(f"{W}.carryBox.take('coffee'); {W}.carryBox.until = {NOW} + 1200")
    wait(1.8)
    ok &= check(not carrying(b), "a coffee gone cold is no use: it is put down", carrying(b))
    ok &= check(coffee_for_the_engineer(b), "a hot coffee from the Great Outdoors, up the aft stairs, past the flares: he drinks it and climbs the ladder",
                (carrying(b), flags(b)[-3:]))
    ok &= check("cp_technical" in lit(), "the technical door is lit on the way", lit())
    b.shot("region8-engineer")
    wait(0.4)
    b.teleport(F["ladderX"], D12)
    b.hold("up", 3.0)
    s = b.state()
    ok &= check(s["y"] == F["roofY"] and s["mode"] == "play", "the chain is off: up the ladder to the roof", s)
    # The old lady, before the horn: nobody passes her (the invisible wall, the user, 2026-12-14); her mojito. (`region8.lady` has the rest.)
    L = b.eval(f"{T}.lady")
    b.teleport(L["x"] + 130, D12)
    wait(0.5)
    b.hold("left", 1.2)
    s = b.state()
    ok &= check(abs(s["x"] - (L["x"] + L["half"] + 7)) < 3, "the old lady's lounger is across the walk", s["x"] - L["x"])
    ok &= check(person(b, "riv_sundeck")["on"], "the security officer is at the loungers", person(b, "riv_sundeck"))
    b.shot("region8-lady")
    wait(2.4)
    b.eval("window.__ship.lockedUntil = 0")
    b.hold(["left", "space"], 1.0)
    wait(0.3)
    s = b.state()
    ok &= check(s["x"] > L["x"] + L["half"] and s["mode"] == "play", "a jump does not take her over it", s["x"] - L["x"])
    b.eval(f"{W}.carryBox.drop()")
    go(b, 11, 155.38)
    b.teleport(b.eval(f"{W}.things.find(t => t.id === 'src_cocktail').x") - 4, D11)
    wait(0.3)
    b.tap("e")
    wait(0.3)
    ok &= check(carrying(b) == "cocktail", "a mojito from Topsiders' bar", carrying(b))
    on_bar = f"{W}.things.find(t => t.id === 'src_cocktail').items[0].visible"
    ok &= check(not b.eval(on_bar) and b.eval(f"{W}.carryBox.items[0].texture.key") == "tray-mojito", "off the bar while she has it, on its own tray")
    # (Forward of her nobody goes until the horn, the user, 2026-12-14: the midship flight and its lift's deck 12.)
    s = climb(b, "stairs-midship-11-12", 3.4)
    ok &= check(s["y"] == D11 and "WALL REPAIR" in blocked(b), "the midship flight up is still under repair: no way round her", (s, blocked(b)))
    landings = lambda: b.eval("(s => s.lifts.filter(l => !l.glass).map(l => l.id + ':' + s.progress.landingOpen(l.floors.find(f => f.deck === 12))))(window.__ship)")
    ok &= check(landings() == ["lift-forward:false", "lift-midship:false", "lift-aft:true"], "nor by the midship lift: its deck 12 is dark", landings())
    b.teleport(L["x"] + 120, D12)
    b.hold(["left", "space"], 1.2)
    s = b.state()
    ok &= check(s["x"] > L["x"] + L["half"] and carrying(b) == "cocktail", "nor over her with a tray", s["x"] - L["x"])
    b.tap("e")
    ok &= check(wait_flag(b, "lady", 20), "E with the mojito: she drinks it", flags(b)[-3:])
    ok &= check(b.eval("window.__ship.save.books['8']") == "held", "and gives her her book, the eighth", b.eval("window.__ship.save.books"))
    ok &= check(not b.eval(on_bar), "and no second mojito on the bar")
    ok &= check(wait_js(b, f"{W}.story.oldLady.state().clip === 'doze'", 5), "and falls asleep", b.eval(f"{W}.story.oldLady.state()"))
    s = b.state()
    ok &= check(s["mode"] == "play" and s["x"] > L["x"] + L["half"], "she is back on the side she came from", s["x"] - L["x"])
    b.shot("region8-lady-doze")
    # The court: a ball off the rim; her own shot.
    bl = b.eval(f"{T}.balls[0]")
    # (14a, whatever she carries: facing the hoop the ball comes off, stiff as a skittle onto her back, and lying so.)
    # (Stood there as the ball drops through the net (its round's clock past the throw): the throw itself hits her too, from
    # behind, 14b; met that way, which the round's phase at this moment decided, the check caught the wrong one, 2026-12-06.)
    BL = f"window.__ship.world.movers.find(m => m.constructor.name === 'Balls' && m.def.x === {bl['x']})"
    wait_js(b, f"(m => {{ const k = m.clock(window.__ship.time.now) - m.tR; return k > 0.62 && k < 0.7; }})({BL})", 12)
    b.teleport(bl["x"] + 80, D12)
    b.eval("window.__ship.player.setFlipX(true)")
    got = scared(b, "Ouch", 9.0)
    ok &= check(got, "in the way of a ball off the hoop: bonked")
    GK = "(window.__ship.worldLayer.list.find(o => o.anims?.currentAnim?.key.startsWith('gags-ball')))?.anims.currentAnim.key"
    first = b.eval(GK)
    wait_js(b, GK + " === 'gags-ball-back-lie'", 2.0)
    ok &= check(first and first.startswith("gags-ball-back") and b.eval(GK) == "gags-ball-back-lie",
                "a ball in her face: she topples onto her back, and lies there dazed (14a)", (first, b.eval(GK)))
    wait_js(b, "window.__ship.mode === 'play'", 5.0)
    wait(0.5)
    c = b.eval(f"{T}.court")
    b.teleport(c["ballX"] - 6, D12)
    wait(0.3)
    b.tap("e")
    wait(1.0)
    b.shot("region8-court")
    wait(3.2)
    ok &= check("sec_court" in save_list(b, "seen") and b.state()["mode"] == "play", "E at the ball by the court: she shoots", save_list(b, "seen")[-3:])
    # The funnel's stairway: no climbing in a gust. (Its gulls held off meanwhile: by the clock's phase one could
    # dive at her on the stairway; their own check is below.)
    b.eval(f"{W}.story.funnelWind.nextAt = 1e12")
    fn = b.eval(f"{W}.data.funnel")
    G = f"{W}.story.funnelGusts.phase({NOW})"
    b.teleport(fn["foot"][0], fn["foot"][1])
    wait(0.4)
    wait_js(b, G + " === 'calm'", 8)
    b.key("up", True)
    wait_js(b, G + " === 'blow'", 8)
    wait(0.3)
    at = b.state()
    clip = b.eval("window.__ship.player.anims.currentAnim?.key")
    wait(0.6)
    held = b.state()
    b.shot("region8-cling")
    ok &= check(clip and clip.startswith("her-cling-up") and held["y"] == at["y"] and held["x"] == at["x"],
                "climbing into a gust on the stairway: she holds on to the rail and does not move", (clip, at, held))
    wait_js(b, G + " === 'calm'", 8)
    wait_js(b, "!window.__ship.stairCling", 3)
    hold_until(b, [], lambda s: s["y"] < held["y"], 1.5)
    ok &= check(b.state()["y"] < held["y"], "and once it drops, she climbs on", (held, b.state()))
    b.key("up", False)
    # (The gulls: one dives straight at her from its flight; standing still on the stairway, she is
    # swooped.)
    pocket = b.state()["tangerines"]
    b.eval("window.__ship.save.tangerines = 0; window.__ship.refreshHud()")   # (with one on her the gull takes it instead: 1.2a)
    b.eval(f"(w => {{ w.def.swoop = 5; w.nextAt = 0; }})({W}.story.funnelWind)")
    end = now() + 30
    got = False
    while now() < end and not got:
        ph = b.eval(G)
        st = b.eval(f"{W}.story.funnelWind.state")
        b.key("up", ph == "calm" and st == "circle" and b.state()["y"] > fn["shoulder"][1] - 120)
        got = "Ow-ow-ow" in alert(b)
        wait(0.05)
    b.key("up", False)
    ok &= check(got, "standing on the stairway, a gull dives at her: \"Ow-ow-ow!\"", b.state())
    # (Gag 21: on her bottom, a step a bump, down to the foot; then her checkpoint.)
    wait(0.2)
    ok &= check(b.eval("(s => s.mode === 'scripted' && !s.player.visible)(window.__ship)"), "she sits down on the step: her gag, not her own sprite")
    ok &= check(wait_js(b, f"window.__ship.player.x === {fn['foot'][0]} && window.__ship.player.y === {fn['foot'][1]}", 15),
                "she bumps down the stairway on her bottom to its foot", b.state())
    b.shot("region8-bumped")
    wait_js(b, "window.__ship.mode === 'play'", 4)
    b.eval(f"window.__ship.save.tangerines = {pocket}; window.__ship.refreshHud()")
    wait(0.6)
    s = b.state()
    ok &= check(s["y"] == D12 and abs(s["x"] - exact_x(165)) < 30, "she comes back at the technical door", s)
    b.eval(f"(w => {{ w.def.swoop = 1000; w.nextAt = Infinity; }})({W}.story.funnelWind)")
    b.teleport(fn["foot"][0], fn["foot"][1])
    wait(0.4)
    end = now() + 45
    # (Until she has stepped off its top, as in `golden`.)
    while now() < end and not ((s := b.state())["y"] <= fn["y"] and s["mode"] == "play"):
        b.key("up", b.eval(G) == "calm")
        wait(0.05)
    b.key("up", False)
    s = b.state()
    ok &= check(s["y"] == fn["y"] and s["mode"] == "play", "climbing in the lulls she reaches the funnel's top", s)
    b.hold("right", 0.9)
    ok &= check(not b.eval("window.__ship.checkpoints.some(c => c.id === 'cp_funnel')"), "(no checkpoint on the top since plan-the-rest §7e)")
    ok &= check(b.eval("window.__ship.save.books['9']") == "held", "with his coffee he gave her his book, the ninth", b.eval("window.__ship.save.books"))
    # (The engineer stays at his door: the user, 2026-11-27, "Remove the engineer from there".)
    ok &= check(person(b, "npc_engineer_break")["on"] and not b.eval(f"{W}.people.list.some(q => q.on && q.y < {fn['y']} + 8)"),
                "the engineer stays at his door: nobody is on the top", person(b, "npc_engineer_break"))
    # The horn, and what it sets off (remade 2026-11-27: `region8.horn` has the scene's own checks).
    b.teleport(F["hornX"] - 4, fn["y"])
    wait(0.4)
    b.shot("region8-horn-before")
    b.tap("e")
    wait(0.5)
    ok &= check(b.state()["mode"] == "scripted", "E at the cord: she pulls it", b.state())
    wait(2.2)
    b.shot("region8-sundeck")
    wait(3.0)
    b.shot("region8-bow")
    ok &= check(wait_flag(b, "horn", 16), "the horn has sounded; she is hers again", flags(b)[-3:])
    ok &= check(not person(b, "npc_oldlady")["on"] and not person(b, "riv_sundeck")["on"], "the old lady and the security officer are gone",
                (person(b, "npc_oldlady"), person(b, "riv_sundeck")))
    wait(0.1)       # (the carpenter's picture goes on his next frame after the flag; the poll can land on the flag's own, 2026-12-17)
    ok &= check(landings()[1] == "lift-midship:true" and b.eval("window.__ship.progress.blockLifted('panel')") and not b.eval(f"{mover('blk_carpenter')}.state().on"),
                "and the midship flight and its lift go up to deck 12: the carpenter has finished", landings())
    gone = b.eval(f"{W}.things.filter(t => t.id.startsWith('gull_bow')).every(t => !{W}.shown(t))")
    ok &= check(gone, "the gulls have left the bow")
    wait(1.2)
    b.tap("e")
    wait(1.6)
    ok &= check(b.state()["mode"] == "play" and "horn" in flags(b), "the cord again: a toot, no more", b.state())
    # The telescope.
    # (Only standing by it, at its eyepiece, as at her mirror: from its far end E does nothing.)
    b.teleport(F["telescopeX"] + 20, fn["y"])
    wait(0.3)
    b.tap("e")
    wait(0.3)
    ok &= check(b.state()["mode"] == "play", "E past the telescope's far end: nothing", b.state())
    b.teleport(F["telescopeX"] - 24, fn["y"])
    wait(0.3)
    b.tap("e")
    # (She bends to the eyepiece; the view swings aft and down to the Great Outdoors' soft-serve machine, where her
    # husband overfills a bowl, eats a spoonful, smiles and walks off: 2026-12-05.)
    look = F["look"]
    at = wait_js(b, f"(c => Math.abs(c.worldView.centerX - {look['x']} - 35) < 4 && Math.abs(c.worldView.centerY - {look['y']} + 40) < 4)(window.__ship.cameras.main)", 6)
    b.shot("region8-telescope")
    cam = b.eval("(c => [c.worldView.centerX, c.worldView.centerY])(window.__ship.cameras.main)")
    ok &= check(at, "E at the telescope: she bends to it, and the view comes to the soft-serve machine on deck 11", cam)
    man = b.eval(f"window.__ship.worldLayer.list.some(o => o.texture?.key === 'people' && Math.abs(o.x - {look['x']} - 6) < 2 && o.visible)")
    ok &= check(man, "her husband at the machine with his bowl")
    back = wait_js(b, "window.__ship.mode === 'play'", 12)
    ok &= check(back and "sec_telescope" in save_list(b, "seen"), "and back", b.state())
    ok &= check(b.eval("window.__ship.player.anims.currentAnim?.key") == "her-shrug", "looking away, she shrugs")
    # On the sun deck: the card where he dropped it, the parasol and the book at the empty sunbed.
    ok &= check(take_card(b, "off"), "the Officer's card lies on the sun deck")
    b.teleport(L["x"] + 100, D12)
    s = hold_until(b, "left", lambda s: s["x"] < L["x"] + 40, 3)
    b.tap("e")
    wait(0.3)
    ok &= check("parasol" in save_list(b, "verbs"), "her parasol, left leaning on the sunbed", save_list(b, "verbs"))
    ok &= check("parasol" in b.eval("window.__ship.hud.state().tools"), "its picture at the HUD's top right (close-ups skipped)",
                b.eval("window.__ship.hud.state().tools"))
    b.shot("region8-parasol")
    b.eval("window.__ship.lockedUntil = 0")
    s = hold_until(b, "left", lambda s: s["x"] < L["x"] - 14, 3)
    ok &= check(s["x"] < L["x"], "the lounger is no block now", s["x"] - L["x"])
    ok &= check(not b.eval(f"{W}.things.some(t => t.id === 'book_8' && {W}.shown(t))"), "and no book on it: it was given already")
    # The glide: over an atrium walk's rail on deck 10, down to the atrium's floor on deck 5.
    b.eval("window.__ship.lockedUntil = 0; window.__ship.alert.setVisible(false)")
    go(b, 10, 92)
    wait(0.6)
    b.key("space", True)
    wait(1.2)
    b.key("space", False)
    wait(0.3)
    ok &= check(b.state()["y"] == D10, "a jump with the key held leaves her on the walk", b.state())
    b.key("down", True)
    wait(0.12)
    b.key("space", True)
    wait(0.1)
    b.key("down", False)
    wait_js(b, "window.__ship.player.body.velocity.y > 0", 2)
    wait(0.1)
    ok &= check(not b.eval("window.__ship.gliding"), "over the rail with jump held on: the parasol stays shut", b.state())
    b.key("space", False)
    wait(0.1)
    b.key("space", True)
    wait(1.0)
    b.shot("region8-glide")
    s = b.state()
    ok &= check(s["y"] > D10 + 30 and b.eval("window.__ship.gliding"), "jump pressed again in the air and held: the parasol opens", s)
    end = now() + 20
    while now() < end and b.state()["y"] < D5:
        wait(0.1)
    b.key("space", False)
    wait(0.4)
    s = b.state()
    ok &= check(s["y"] == D5 and s["mode"] == "play", "and she floats down past five decks to the atrium's floor", s)
    b.shot("region8-atrium-floor")
    ok &= check(not b.errors, "no errors", b.errors[:3])
    return ok


def cake_for_the_planner(b):
    """Region 9's errand (the golden path's): the wedding cake from the pastry chef in Cagney's to
    the planner at Champs' door. (The steady walk past the court is `region9`'s.)"""
    pl = person(b, "npc_planner")
    b.teleport(pl["x"] + 80, D12)
    wait(0.5)
    src = b.eval("window.__ship.world.things.find(t => t.id === 'src_cake').x")
    b.teleport(src + 8, D12)
    wait(0.3)
    b.tap("e")
    wait(0.3)
    if carrying(b) != "cake":
        return False
    b.teleport(pl["x"] + 34, D12)
    wait(0.4)
    b.tap("e")
    return wait_flag(b, "wedding", 30)


def enter_region9(b):
    """A save at region 9's door: region 8 done (the engineer's coffee, the horn, the Officer's card,
    the parasol), she stands in Champs, aft of the wedding planner."""
    enter_region8(b)
    b.eval("(P => { ['engineer', 'horn', 'lady'].forEach(f => P.setFlag(f)); P.open('cards', 'off'); P.learn('parasol'); })(window.__ship.progress)")
    wait(0.8)
    b.eval("window.__ship.world.refresh(); window.__ship.lockedUntil = 0; window.__ship.alert.setVisible(false)")
    b.teleport(exact_x(95), D12)
    wait(0.4)
    b.eval("window.__ship.lockedUntil = 0; window.__ship.alert.setVisible(false)")


def scenario_region9__ceremony(b):
    """The ceremony in the Chapel (12V, the user, 2026-12-17; src/world/ceremony.js): she comes in by its door after the party; free all through, out of the door during the kiss it begins anew; a jump as
    the bouquet comes over her catches it (the flag, the twenty-fifth secret); standing under it does not; missed, the old man tosses it back and the bride throws again, round after round, when she is back
    by the door too, and after the ending."""
    S = "window.__ship"
    W = f"{S}.world"
    Q = f"{W}.story.cer"
    ok = True
    r = lambda: b.eval(f"{W}.story.cerR()")

    def come_in(more=""):
        b.open(f"?reset&play&at=technical&did=bb1,bb5,engineer,horn,lady,wedding{more}&regions=1,2,3,4,5,6,7,8", start=None)
        wait(0.8)
        b.teleport(b.eval(f"{W}.data.bow.wedding.chapelX") + 4, D12)
        wait(0.3)
        b.tap("e")
        wait(1.5)

    def catch(what):
        """Under the girl in mint, a jump as the bouquet comes over."""
        s = b.state()
        at = b.eval(f"{Q}.x0")
        hold_until(b, "right" if s["x"] < at + 128 else "left", lambda s: abs(s["x"] - at - 130) < 5, 3)
        got = wait_js(b, f"{W}.story.cerR() > 4.95 && {W}.story.cerR() < 5.05", 14)
        b.key("space", True)
        got = got and wait_js(b, f"{W}.progress.has('bouquet')", 2)
        b.key("space", False)
        ok = check(got, f"a jump as it comes over her: caught ({what})", (b.state(), r()))
        ok &= check(wait_js(b, f"{S}.mode === 'play'", 6) and b.eval(f"{S}.player.alpha") == 1 and b.state()["y"] == D12, "her joy, its close-up, hers again on the floor", b.state())
        wait(0.3)
        ok &= check(b.eval(f"{Q}.T") is None and b.eval(f"{Q}.figures.bride.visible") and not b.eval(f"{Q}.figures.old.visible"), "it is over, the bride's hands empty")
        ok &= check("sec_bouquet" in save_list(b, "seen"), "a secret", save_list(b, "seen"))
        return ok

    come_in()
    ok &= check(route(b) == "chapel" and b.state()["mode"] == "play" and b.eval(f"{Q}.figures.couple.visible && {Q}.cake.visible"), "in at the chapel's door: the kiss, the cake on its table, she is free", b.state())
    ok &= check(not b.eval(f"{S}.player.flipX"), "she faces the altar")
    # Out again during the kiss, and back: it begins anew.
    b.tap("e")
    wait(1.5)
    ok &= check(route(b) == "inside" and "ceremony" not in flags(b), "out of the door during the kiss", (route(b), flags(b)[-2:]))
    b.tap("e")
    wait(1.5)
    ok &= check(route(b) == "chapel" and b.eval(f"{Q}.figures.couple.visible") and r() < 2.5, "back in: the kiss from its start", r())
    ok &= catch("the first round")
    b.shot("region9-ceremony-caught")
    # Missed: back to the bride, and again.
    come_in()
    at = b.eval(f"{Q}.x0")
    hold_until(b, "right", lambda s: s["x"] > at + 128, 3)
    ok &= check(wait_js(b, f"{W}.story.cerR() > 5.3 && {Q}.bouquet.visible", 6) and "bouquet" not in flags(b), "standing under it: not caught, batted on", r())
    ok &= check(wait_js(b, f"{W}.story.cerR() > 8.6 && {Q}.figures.old.visible && !{Q}.bouquet.visible", 6), "missed three times: the old man has it", r())
    ok &= check(wait_js(b, f"{W}.story.cerR() > 10.2 && {Q}.bouquet.visible", 4), "he tosses it back to the bride", r())
    ok &= check(wait_js(b, f"{W}.story.cerR() < 4 && {Q}.shift > 5", 4) and b.eval(f"{Q}.figures.bride.visible") and b.state()["mode"] == "play", "and she throws again", r())
    # Out and back between: she is about to throw, no second kiss.
    b.teleport(b.eval(f"{W}.data.bow.wedding.chapelX") + 4, D12)
    come = b.eval(f"{Q}.x0")
    if route(b) != "inside":
        b.tap("e")
    wait(1.2)
    ok &= check(b.eval(f"{Q}.T") is None, "out of the chapel: it waits", (route(b), b.eval(f"{Q}.T")))
    b.tap("e")
    wait(1.5)
    ok &= check(route(b) == "chapel" and not b.eval(f"{Q}.figures.couple.visible") and r() < 3.6, "back in: the bride about to throw, no second kiss", (route(b), r()))
    ok &= catch("after a round missed")
    # Not caught at all before the ending: the party is in the chapel again after it, and goes on.
    come_in(",ceremony,catch,home")
    ok &= check(route(b) == "chapel" and b.eval(f"{Q}.T") is not None, "after the ending: the bride throws yet", (route(b), b.eval(f"{Q}.T")))
    ok &= catch("after the ending")
    ok &= check(not b.errors, "no errors", b.errors[:2])
    return ok


def scenario_region8__bird(b):
    """Deck 12's birdwatcher (69, the user, 2026-12-17; src/world/birdwatcher.js): under the pool's gull to and fro, at the rail at each end, washed 20% and no bar
    to her there; walking, full colour, run into he bounces her (10f), hopped he does not; her dash goes through him and he looks after her; a tangerine he holds
    up and the gull takes it, also once the kid has sent the gulls off; a load's "Excuse me!" passes him; standing by the court she is met by nothing."""
    S, ok = "window.__ship", True
    Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_bird_12')"
    st = lambda: b.eval(f"{Q}.state()")
    wash = lambda: round(b.eval(f"{Q}.people[0].washK"), 2)
    scene = lambda: b.eval(f"{S}.lastMishap?.id ?? null")
    b.open("?reset&play&at=sundeck&did=bb1,bb5,engineer,horn,lady&regions=1,2,3,4,5,6,7,8&tangerines=infinite", start=None)
    wait(0.5)
    x0, x1 = b.eval(f"[{Q}.def.x0, {Q}.def.x1]")
    # (She waits off his stretch: in his way he would stop short of her and turn.)
    off = lambda: b.teleport(x0 - 110, D12)
    on = lambda stage, way, more="true": off() or wait_js(b, f"{Q}.stage === '{stage}' && {Q}.way === {way} && {more}", 30)
    P = f"{Q}.people[0].x"

    def again():
        for k in ("left", "right"):
            b.key(k, False)
        wait_js(b, f"{S}.mode === 'play'", 9)
        b.eval(f"{S}.lastMishap = null; 1")

    # His round.
    ok &= check(on("rail", -1) and abs(st()["x"] - x1) < 1, "under the gull to his aft end, and at the rail", st())
    wait(1.5)
    ok &= check(not st()["blocking"] and wash() == 0.2, "there no bar to her, washed 20%", (st(), wash()))
    ok &= check(on("walk", -1), "and back as the gull comes back", st())
    wait(1)
    ok &= check(st()["blocking"] and wash() == 0, "walking, in her way, in full colour", (st(), wash()))
    # Past him at the rail; into him; over him.
    ok &= check(on("rail", 1), "his forward end")
    b.teleport(x0 - 60, D12)
    b.hold("right", 0.7)
    ok &= check(b.state()["x"] > x0 + 25 and not scene(), "she passes him at the rail", (b.state()["x"], scene()))
    on("walk", -1, f"{P} < {x1 - 50}")
    b.teleport(st()["x"] - 110, D12)
    b.eval(f"{Q}.graceUntil = 0; 1")
    b.key("right", True)
    ok &= check(wait_js(b, f"{S}.lastMishap?.id === '10f'", 2), "run into: 10f", scene())
    again()
    on("walk", -1, f"{P} < {x1 - 50}")
    b.teleport(st()["x"] - 140, D12)
    b.eval(f"{Q}.graceUntil = 0; 1")
    b.key("right", True)
    wait_js(b, f"{P} - {S}.player.x < 60", 2)
    b.key("space", True)
    wait(0.45)
    b.key("space", False)
    wait(0.3)
    ok &= check(not scene(), "a hop clears him", scene())
    again()
    # Her dash.
    on("walk", 1, f"{P} < {x1 - 90}")
    b.teleport(st()["x"] - 80, D12)
    b.eval(f"{Q}.graceUntil = 0; 1")
    b.key("right", True)
    wait(0.1)
    b.tap("d")
    ok &= check(wait_js(b, f"{Q}.stage === 'look'", 1.5) and st()["dir"] == 1 and not scene(), "her dash: through him, and he looks after her, the way she went", (st(), scene()))
    again()
    ok &= check(wait_js(b, f"{Q}.stage === 'walk'", 4), "then on", st())
    # A tangerine; and one once the kid has sent the gulls off.
    for fed in (False, True):
        if fed:
            b.eval(f"{S}.world.setFlag?.('kid_fed') ?? {S}.progress.setFlag('kid_fed'); 1")
        wait_js(b, f"{S}.world.foodGulls.gull_pool.state === 'idle'", 20)
        on("walk", -1, f"{P} > {x0 + 120} && {P} < {x1 - 20}")
        b.teleport(st()["x"] - 80, D12)
        b.eval(f"{S}.player.setFlipX(false); 1")
        b.tap("f")
        ok &= check(wait_js(b, f"{Q}.stage === 'offer'", 3) and not st()["blocking"], "a tangerine: up on his palm, he out of her way" + (", the gulls sent off" if fed else ""), st())
        ok &= check(wait_js(b, f"{Q}.stage === 'joy'", 9) and not st()["fruit"], "the gull takes it, and he is delighted", st())
        ok &= check(wait_js(b, f"{Q}.stage === 'walk'", 5), "then on", st())
    # With the mojito: "Excuse me!" and by him.
    on("walk", -1, f"{P} < {x1 - 40}")
    b.teleport(st()["x"] - 90, D12)
    b.eval(f"{S}.world.carryBox.take('cocktail'); {Q}.graceUntil = 0; 1")
    b.tap("d")
    b.hold("right", 0.9)
    ok &= check(not scene() and b.eval(f"{S}.world.carry?.kind") == "cocktail" and b.state()["x"] > st()["x"] + 10, "a load and \"Excuse me!\": by him with it", (scene(), b.state()["x"], st()))
    b.eval(f"{S}.world.carryBox.drop?.(); {S}.lastMishap = null; 1")
    # Waiting for the court's balls.
    for m in (145.3, 146.0):
        b.teleport(exact_x(m), D12)
        at = b.state()["x"]
        wait(14)
        ok &= check(abs(b.state()["x"] - at) < 2 and not scene(), f"she can wait at {m} m", (b.state(), scene()))
    b.shot("region8-bird")
    ok &= check(not b.errors, "no errors", b.errors[-2:])
    return ok


def scenario_region8__terrace(b):
    """Deck 12's lamp on the terrace's wall (L4) and the two restaurants made again (12AK; the user, 2026-12-18): off the climb, up to
    the terrace's door, it is lit, in profile on the wall's outer face; on through Los Lobos, under the pinata, and Le Bistro, each
    with its picture and its window on the sea, the anniversary couple at Le Bistro's window hand in hand, then his kiss, whatever she
    cries or throws; a flare puts her back at the lamp, on deck 12, and nothing reaches her there."""
    S = "window.__ship"
    mine = lambda: b.eval(f"{S}.save.lastCheckpoint")
    b.open("?reset&play&at=terrace&cards=all", start=None)
    wait(0.6)
    ok = check(mine() != "cp_12_terrace", "on the terrace, off the climb: the lamp dark", mine())
    hold_until(b, "left", lambda st: st["x"] < 10767, 5)
    at = b.eval(f"(() => {{ const c = {S}.checkpoints.find(c => c.id === 'cp_12_terrace'); return [c.lamp.x, c.lamp.angle, c.lamp.texture.key, c.door] }})()")
    ok &= check(mine() == "cp_12_terrace" and at == [10752, -90, "lamp-ceiling-on", None], "at the door it is lit, on the wall's outer face", (mine(), at))
    b.shot("region8-terrace")
    rooms = b.eval(f"""(() => {{ const o = {{}}; for (const q of {S}.worldLayer.list) if (/^(bistro|lobos)-room$/.test(q.texture?.key)) o[q.texture.key] = [q.x, q.y]; return o; }})()""")
    ok &= check(rooms == {"bistro-room": [10176, 288], "lobos-room": [10464, 288]}, "both rooms' pictures in their places", rooms)
    b.tap("e")
    wait(0.3)
    hold_until(b, "left", lambda st: st["x"] < exact_x(211.5), 6)
    b.key("down", True)
    wait(0.2)
    hold_until(b, "left", lambda st: st["x"] < exact_x(210.1), 8)
    b.key("down", False)
    wait(0.3)
    for m in (208, 202):
        hold_until(b, "left", lambda st: st["x"] < exact_x(m) + 20, 10)
        b.tap("e")
        wait(0.3)
    hold_until(b, "left", lambda st: st["x"] < exact_x(201), 6)
    ok &= check(b.state()["x"] < exact_x(201), "under the pinata and through both rooms by key", b.state())
    pair = lambda: b.eval(f"(p => [p.sprite.x, p.sprite.flipX, p.sprite.anims.currentAnim.key.split('-').pop()])({S}.world.people.list.find(p => p.id === 'amb_bistro_pair'))")
    b.teleport(exact_x(204.3), D12)
    ok &= check(wait_js(b, f"{S}.world.people.list.find(p => p.id === 'amb_bistro_pair').sprite.anims.currentAnim.key.endsWith('kiss')", 8), "the couple at the window: he kisses her hand", pair())
    ok &= check(wait_js(b, f"{S}.world.people.list.find(p => p.id === 'amb_bistro_pair').sprite.anims.currentAnim.key.endsWith('hold')", 4), "and they are hand in hand again", pair())
    b.eval(f"{S}.save.tangerines = 2; {S}.refreshHud(); 1")
    b.hold("right", 0.1)
    b.tap("f")
    wait(0.8)
    past = b.eval(f"{S}.loose.all.map(t => Math.round(t.img.x))")
    b.tap("d")                              # (through it, hers again)
    wait(0.5)
    ok &= check(pair() == [10382, False, "hold"] and len(past) == 1 and past[0] > 10350, "a tangerine and her cry: nothing to them, the tangerine on past them", (pair(), past))
    b.eval(f"{S}.lastMishap = null")
    for _ in range(6):
        b.teleport(exact_x(194), D12)
        wait(1.3)
        hold_until(b, "left", lambda st: b.eval(f"!!{S}.lastMishap") or st["x"] < exact_x(184), 9)
        if b.eval(f"!!{S}.lastMishap"):
            break
    ok &= check(b.eval(f"{S}.lastMishap?.id") == "19", "a flare has her", b.eval(f"{S}.lastMishap"))
    wait_js(b, f"!{S}.respawning && {S}.mode === 'play'", 16)
    s = b.state()
    ok &= check(abs(s["x"] - 10764) < 10 and s["y"] == D12, "she comes back at the terrace's lamp, on deck 12", s)
    b.eval(f"{S}.lastMishap = null")
    wait(12)
    return ok & check(not b.eval(f"!!{S}.lastMishap"), "standing there twelve seconds, nothing reaches her", b.eval(f"{S}.lastMishap"))


def scenario_region8__fan(b):
    """Champs' fan with the foam finger (56, the user, 2026-12-18; src/world/fan.js): watching she is out of her way and washed 20%; she crouches in full colour before the
    goal; the goal's sign and flash, her leap; from her landing she is in the way: 10f, hopped both ways, dashed through (the foam finger after her, each way); a tangerine
    thrown at her then goes back, one at her back flies by, a lob goes over her; never down on top of her; the cake gets by while she watches, or with "Excuse me!"."""
    S, ok, X = "window.__ship", True, exact_x(94.7917)
    Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_fan_12')"
    st = lambda: b.eval(f"{Q}.state()")
    wash = lambda: b.eval(f"(p => Math.round((p.washed ? p.washK : 0) * 100) / 100)({Q}.p)")
    scene = lambda: b.eval(f"{S}.lastMishap?.id ?? null")
    b.open("?reset&play&at=fan12&did=bb1,bb5&regions=1,2,3,4,5,6,7,8&tangerines=infinite", start=None)
    wait(0.5)
    M = st()["marks"]
    put = lambda t: b.eval(f"{Q}.t = {t}; {Q}.graceUntil = 0; {Q}.act = null; {Q}.p.lets = false; 1")

    def again():
        for k in ("left", "right", "space", "up"):
            b.key(k, False)
        wait_js(b, f"{S}.mode === 'play'", 9)
        b.eval(f"[...{S}.loose.all].forEach(t => {S}.loose.remove(t)); {S}.lastMishap = null; 1")

    # Her round, watched from the side.
    at = lambda who, clip: b.eval(f"(p => p.meta.anims.{clip}.indexOf(+p.sprite.frame.name))({S}.world.people.byId.{who})")
    man = lambda: at("amb_champs_c", "cheer")
    put(1)
    wait(0.5)
    a = st()
    wait(0.4)
    ok &= check(a["stage"] == "watch" and not a["blocking"] and wash() == 0.2 and st()["ball"][:2] != a["ball"][:2] and man() < 0 and at("amb_champs_c", "eat") > 0, "watching: no bar to her, washed 20%, the ball on its way, the man at his wings", (a, wash(), man()))
    # (From the tell's start: her colours ease back over it.)
    put(M["tell"] - 0.02)
    wait(0.42)
    ok &= check(st()["stage"] == "tell" and not st()["blocking"] and not st()["sign"], "the tell before the goal", st())
    wait(0.1)
    ok &= check(st()["sign"] and st()["flash"] and st()["goals"] >= 1 and not st()["blocking"] and st()["y"] < D12 - 8 and wash() == 0, "the goal: the sign, the flash, she is in the air in her own colours", (st(), wash()))
    b.shot("region8-fan-goal")
    wait(0.6)
    ok &= check(st()["blocking"] and st()["y"] == D12 + 1 and man() > 0 and at("amb_champs_d", "raise") > 0, "landed: in her way, on the floor, the man's fist and the woman's beer up", (st(), man()))
    # The bartender, on a clock of his own: the mug rubbed, then held up to the light; behind the counter.
    b.eval(f"{Q}.mugT = 0.5; 1")
    wait(0.1)
    rub = at("amb_barman_champs", "rub")
    b.eval(f"{Q}.mugT = 5; 1")
    wait(0.1)
    ok &= check(rub > 0 and at("amb_barman_champs", "look") > 4 and b.eval(f"{Q}.counter.depth > {S}.world.people.byId.amb_barman_champs.sprite.depth"), "the bartender rubs his mug and holds it up, behind the counter", (rub, at("amb_barman_champs", "look")))
    wait_js(b, f"{Q}.stage === 'watch' && {Q}.t > 0.5", 5)
    ok &= check(not st()["blocking"] and wash() == 0.2, "back at the screen, out of the way", (st(), wash()))
    # Run by while she watches; run into; hopped; both ways.
    for way, sg in (("left", -1), ("right", 1)):
        b.teleport(X - sg * 90, D12)
        put(0.1)
        b.hold(way, 1.2)
        ok &= check((b.state()["x"] - X) * sg > 30 and not scene(), f"{way}: run by while she watches", (b.state()["x"], scene()))
        again()
        b.teleport(X - sg * 100, D12)
        wait(1.1)
        put(M["up"])
        b.key(way, True)
        ok &= check(wait_js(b, f"{S}.lastMishap?.id === '10f'", 2), f"{way}: run into as she cheers, 10f", scene())
        b.key(way, False)
        wait(0.8)
        ok &= check(st()["stage"] == "cheer", "she cheers on while she is down", st())
        again()
        b.teleport(X - sg * 120, D12)
        wait(1.1)
        put(M["up"])
        b.key(way, True)
        wait_js(b, f"({Q}.t = {M['up']}, ({X} - {S}.player.x) * {sg} <= 62)", 3)
        b.key("space", True)
        wait(0.3)
        b.key("space", False)
        b.eval(f"{Q}.t = {M['up']}; 1")
        wait(0.4)
        ok &= check((b.state()["x"] - X) * sg > 20 and not scene(), f"{way}: hopped", (b.state()["x"], scene()))
        again()
        # Her dash.
        b.teleport(X - sg * 60, D12)
        wait(1.1)
        put(M["up"] - 0.3)
        b.key(way, True)
        wait(0.05)
        b.tap("d")
        want = "pointl" if sg < 0 else "pointr"
        ok &= check(wait_js(b, f"{Q}.act?.clip === '{want}'", 2) and not scene(), f"{way}: dashed through, the foam finger after her", (st(), scene()))
        b.key(way, False)
        wait(1.2)
        again()

        def throw(dist, t, up=False):
            """A tangerine thrown at her: [how it lies from her at last, her answer]."""
            b.teleport(X - sg * (dist + 6), D12)
            wait(1)
            b.hold(way, 0.05)
            put(t)
            if up:
                b.key("up", True)
            b.tap("f")
            acts = set()
            for _ in range(80):
                b.advance(1 / 60)
                acts.add(st()["act"])
            at = b.eval(f"(t => t && t.img.x - {X})({S}.loose.all.at(-1))")
            again()
            return (at or 0) * sg, acts - {None}

        bat = "batr" if sg < 0 else "batl"
        for d in (80, 120):
            got = throw(d, M["land"] + 0.2)
            ok &= check(got[0] <= 0 and got[1] == {bat}, f"{way}: a tangerine from {d} px as she cheers is batted back", got)
        got = throw(80, 0.3)
        ok &= check(got[0] > 40 and not got[1], f"{way}: one at her back flies by", got)
        got = throw(120, M["land"] + 0.2, up=True)
        ok &= check(got[0] > 20 and not got[1], f"{way}: a lob goes over her", got)
    # She stands where the fan lands: let by.
    put(0.1)
    b.teleport(X + 6, D12)
    wait(1.1)
    put(M["goal"])
    wait(0.8)
    ok &= check(st()["stage"] == "cheer" and not st()["blocking"] and abs(b.state()["x"] - X - 6) < 2 and not scene(), "never down on top of her", (st(), b.state()["x"]))
    again()
    # The cake: by while she watches; "Excuse me!" as she cheers.
    for t, cry in ((0.1, False), (M["up"], True)):
        b.teleport(X + 80, D12)
        wait(1.1)
        b.eval(f"{S}.world.carryBox.take('cake'); 1")
        put(t)
        b.key("left", True)
        if cry:
            b.tap("d")
        t0 = now()
        while b.state()["x"] > X - 24 and now() - t0 < 4 and not scene():
            b.advance(1 / 30)
            b.eval(f"{S}.world.carryBox.lean = 0; 1")
        ok &= check(b.state()["x"] <= X - 24 and not scene(), "the cake gets by " + ('with "Excuse me!"' if cry else "while she watches"), (b.state()["x"], scene(), st()))
        again()
        b.eval(f"{S}.world.carryBox.drop?.(); 1")
    # After the catch: the fan and the match gone, the bar's others at their own.
    b.eval(f"{S}.save.flags.push('catch'); {S}.world.refresh(); 1")
    wait(0.5)
    a = at("amb_champs_d", "sip"), at("amb_barman_champs", "rub"), at("amb_barman_champs", "look")
    wait(1.6)
    c = at("amb_champs_d", "sip"), at("amb_barman_champs", "rub"), at("amb_barman_champs", "look")
    ok &= check(not b.eval(f"{Q}.p.sprite.visible") and not st()["ball"][2] and a != c and c[0] >= 0, "after the catch the fan is gone, the others go on", (a, c, st()))
    return ok


def scenario_region8__taichi(b):
    """Deck 12's tai chi class (55, the user, 2026-12-17; src/world/taichi.js): at the rail out of her way and washed 20%, she runs by all three; stepping in they take
    their colours back before they are in her way; run into, 10f, and they hold the pose until she is gone; each hopped in turn both ways out of a gust; her dash
    goes through them and only the man wobbles; the cake gets by at the rail, or with "Excuse me!"; a tangerine bounces off them in the pose and flies by them at the rail; nobody steps in on top of her."""
    S, ok = "window.__ship", True
    Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_taichi_12')"
    st = lambda: b.eval(f"{Q}.state()")
    wash = lambda: b.eval(f"{Q}.people.map(p => Math.round((p.washed ? p.washK : 0) * 100) / 100)")
    scene = lambda: b.eval(f"{S}.lastMishap?.id ?? null")
    b.open("?reset&play&at=taichi12&did=bb1,bb5,engineer,horn,lady&regions=1,2,3,4,5,6,7,8&tangerines=infinite", start=None)
    wait(0.5)
    xs = st()["x"]
    at = lambda stage, more="true": wait_js(b, f"{Q}.stage === '{stage}' && {more}", 30)
    put = lambda t: b.eval(f"{Q}.t = {t}; {Q}.graceUntil = 0; {Q}.wobble = undefined; 1")

    def again():
        for k in ("left", "right"):
            b.key(k, False)
        wait_js(b, f"{S}.mode === 'play'", 9)
        b.eval(f"{S}.lastMishap = null; 1")

    # Their round.
    ok &= check(at("rail", f"{Q}.t > 1") and not any(st()["blocking"]) and wash() == [0.2] * 3, "at the rail: no bar to her, washed 20%", (st(), wash()))
    ok &= check(at("in", f"{Q}.t > 3.4") and not any(st()["blocking"]) and wash() == [0] * 3, "stepping in: their colours back before they are in her way", (st(), wash()))
    ok &= check(at("hold") and all(st()["blocking"]), "in the pose: in her way", st())
    # Past all three at the rail, each way.
    for way, start in (("left", xs[2] + 34), ("right", xs[0] - 34)):
        b.teleport(start, D12)
        put(0.1)
        b.hold(way, 2.35)
        x = b.state()["x"]
        ok &= check((x < xs[0] - 20 if way == "left" else x > xs[2] + 20) and not scene(), f"{way}: she runs by all three at the rail", (x, scene(), st()))
        again()
    # Run into: the bounce; the pose held until she is gone.
    b.teleport(xs[2] + 90, D12)
    put(3.95)
    b.key("left", True)
    ok &= check(wait_js(b, f"{S}.lastMishap?.id === '10f'", 2), "run into: 10f", scene())
    b.key("left", False)
    wait(1.2)
    ok &= check(st()["stage"] == "hold" and b.eval(f"{S}.mode") != "play", "they hold the pose while she is down", (st(), b.eval(f"{S}.mode")))
    b.shot("region8-taichi-bump")
    again()
    # Each hopped in turn, out of a gust, both ways.
    for way in ("left", "right"):
        sg = -1 if way == "left" else 1
        b.teleport((xs[2] if way == "left" else xs[0]) - sg * 110, D12)
        wait_js(b, f"({S}.time.now / 1000) % 7 < 0.1", 9)
        put(3.95)
        b.eval(f"{Q}.hold0 = {Q}.t; 1")
        b.key(way, True)
        for x in (reversed(xs) if way == "left" else xs):
            wait_js(b, f"({x} - {S}.player.x) * {sg} <= 58 && {S}.player.body.blocked.down", 3)
            b.eval(f"{Q}.t = 4.2; 1")
            b.key("space", True)
            wait(0.3)
            b.key("space", False)
        wait(0.5)
        x = b.state()["x"]
        ok &= check((x < xs[0] - 20 if way == "left" else x > xs[2] + 20) and not scene(), f"{way}: each hopped in turn", (x, scene(), st()))
        again()
    # Her dash.
    b.teleport(xs[2] + 60, D12)
    put(3.95)
    b.key("left", True)
    wait(0.05)
    b.tap("d")
    ok &= check(wait_js(b, f"{Q}.wobble > 0.2", 2), "her dash: the man wobbles", st())
    b.shot("region8-taichi-dash")
    wait(0.9)
    x = b.state()["x"]
    ok &= check(x < xs[0] and not scene(), "through all three", (x, scene()))
    again()
    ok &= check(wait_js(b, f"{Q}.wobble === undefined && {Q}.stage === 'out'", 4), "and on with the round once he has his balance", st())
    # The cake: by them at the rail; not in the pose; with "Excuse me!".
    b.teleport(xs[2] + 30, D12)
    b.eval(f"{S}.world.carryBox.take('cake'); 1")
    put(3.95)
    b.hold("left", 0.15)
    wait(0.2)
    ok &= check(all(st()["blocking"]) and b.state()["x"] > xs[2], "with the cake they carry on in her way", (st(), b.state()["x"]))
    again()
    if b.eval(f"{S}.world.carry?.kind") != "cake":
        b.eval(f"{S}.world.carryBox.take('cake'); 1")
    b.teleport(xs[2] + 40, D12)
    put(3.95)
    b.tap("d")
    wait(0.05)
    ok &= check(not any(st()["blocking"]), "\"Excuse me!\": she is let by", st())
    b.eval(f"{S}.world.carryBox.drop?.(); {S}.lastMishap = null; 1")
    again()
    # A tangerine (once "Excuse me!" is over: while she is let by, so is the tangerine).
    wait_js(b, f"{S}.time.now > ({Q}.criedUntil ?? 0)", 6)
    b.teleport(xs[2] + 80, D12)
    b.eval(f"{S}.player.setFlipX(true); 1")
    put(3.95)
    b.tap("f")
    ok &= check(wait_js(b, f"{S}.loose.all.some(t => t.bouncedUntil)", 3) and wait_js(b, f"!{S}.loose.all.length", 6), "a tangerine bounces off, and back at her feet she has it again", b.eval(f"{S}.loose.all.map(t => [t.img.x, t.img.y, t.resting])"))
    b.eval(f"[...{S}.loose.all].forEach(t => {S}.loose.claim(t).destroy()); 1")
    b.teleport(xs[2] + 80, D12)
    b.eval(f"{S}.player.setFlipX(true); 1")
    put(0.2)
    b.tap("f")
    ok &= check(wait_js(b, f"{S}.loose.all.some(t => t.img.x < {xs[2]} - 25)", 3) and not b.eval(f"{S}.loose.all.some(t => t.bouncedUntil)"), "at the rail it flies by them", b.eval(f"{S}.loose.all.map(t => [t.img.x, t.bouncedUntil])"))
    # Nobody steps in on top of her.
    put(2.4)
    wait(0.05)
    b.teleport(xs[1], D12)
    x0 = b.state()["x"]
    wait(1.6)
    ok &= check(st()["stage"] == "hold" and st()["blocking"] == [True, False, True] and abs(b.state()["x"] - x0) < 2 and not scene(), "she stands where the man steps in: he lets her be", (st(), b.state()["x"], x0))
    b.hold("left", 0.4)
    ok &= check(b.state()["x"] < x0 - 30 and st()["blocking"][1], "clear of him, he is in her way again", (st(), b.state()["x"]))
    ok &= check(not b.errors, "no errors", b.errors[-2:])
    return ok


def scenario_region8__shuffle(b):
    """Deck 12's shuffleboard (54, the user, 2026-12-17; src/world/shuffle.js): the two push one disc to and fro; run onto while it slides she trips forward over it (25a) if it is ahead of her, sits (1) if it
    comes up from behind, standing in its way as well; running by it at rest, or a hop: nothing; the cake is spilled; a tangerine in its way is knocked on ahead of it, past the far player's feet, and there is one disc."""
    S, ok = "window.__ship", True
    W, H = f"{S}.world", f"{S}.world.story.shuffle"
    st = lambda: b.eval(f"{H}.state()")
    b.open("?reset&play&at=shuffle12&did=bb1,bb5,engineer,horn,lady&regions=1,2,3,4,5,6,7,8", start=None)
    wait(0.6)
    r0, r1 = st()["rest"]
    mid = (r0 + r1) / 2
    aim = lambda who: wait_js(b, f"{H}.turn === {who} && {H}.t < 100", 9)
    slid = lambda who, v=60: wait_js(b, f"{H}.turn === {who} && {H}.t > 1400 && Math.abs({H}.v) > {v}", 9)
    scene = lambda: b.eval(f"{S}.lastMishap?.id ?? null")

    off = lambda: b.teleport(r1 + 100, D12)

    def again():
        """Hers again after a hit, and past its grace."""
        b.key("left", False)
        b.key("right", False)
        up = wait_js(b, f"{S}.mode === 'play'", 9)
        wait(2.6)
        b.eval(f"{S}.lastMishap = null; 1")
        return up

    # A whole round, she off the lane.
    b.teleport(r1 + 100, D12)
    aim(0)
    ok &= check(aim(1) and abs(st()["x"] - r1) < 3, "he pushes it: the disc at her cue", st())
    ok &= check(aim(0) and abs(st()["x"] - r0) < 3, "she pushes it back", st())
    k = js(b, f"[{W}.people.byId.amb_shuffle_a, {W}.people.byId.amb_shuffle_b].map(p => p.washK)")
    ok &= check(all(abs(q - 0.12) < 0.005 for q in k), "both washed 12%, as the basketball players", k)
    # Standing in its way, facing it and her back to it.
    for left, want in ((True, "25a"), (False, "1")):
        off()
        aim(0)
        b.teleport(mid, D12)
        b.eval(f"{S}.player.setFlipX({'true' if left else 'false'}); 1")
        ok &= check(wait_js(b, f"{S}.lastMishap?.id === '{want}'", 3), f"standing in its way, {'facing it: forward over it' if left else 'her back to it: sat'}", scene())
        ok &= check(again(), "and is at her checkpoint", b.state())
    # Run by while it lies.
    off()
    aim(0)
    b.teleport(mid + 50, D12)
    b.hold("left", 0.7)
    ok &= check(b.state()["mode"] == "play" and not scene() and b.state()["x"] < mid - 30, "run along the lane while it lies: nothing", (scene(), b.state()["x"]))
    # Run at it as it slides at her: forward over it, from either side.
    for who, way, x in ((0, "left", mid + 60), (1, "right", mid - 60)):
        off()
        aim(who)
        wait(0.9)
        b.teleport(x + (60 if way == "left" else -60), D12)
        b.key(way, True)
        ok &= check(wait_js(b, f"{S}.lastMishap?.id === '25a'", 1.5), f"run at, going {way}: she trips forward over it", scene())
        ok &= check(again(), "and is at her checkpoint", b.state())
    # It comes up behind her as she sets off the same way, slower than it: her feet go.
    off()
    slid(0, 150)
    b.teleport(st()["x"] + 20, D12)
    b.eval(f"{S}.player.setFlipX(false); 1")
    b.key("right", True)
    ok &= check(wait_js(b, f"{S}.lastMishap?.what === 'disc'", 1), "it reaches her from behind", scene())
    ok &= check(scene() == "1", "and she goes over backwards, sat", scene())
    again()
    # A hop over it.
    off()
    slid(0)
    b.teleport(mid + 60, D12)
    b.key("left", True)
    wait_js(b, f"{S}.player.x - {H}.x < 46", 1.5)
    b.key("space", True)
    wait(0.4)
    b.key("space", False)
    wait(0.4)
    b.key("left", False)
    ok &= check(b.state()["mode"] == "play" and not scene(), "hopped: nothing", scene())
    # With the cake.
    b.eval(f"{W}.carryBox.take('cake'); 1")
    off()
    slid(0)
    b.teleport(mid + 60, D12)
    b.key("left", True)
    ok &= check(wait_js(b, f"!{W}.carry", 1.5), "run at with the cake: it goes over", b.eval(f"{W}.carry?.kind ?? null"))
    again()
    # Tangerines on the lane, at its ends, in its middle, two at once: always off it in the end, knocked the way the disc goes, and one disc.
    b.teleport(r1 + 130, D12)
    for at in ([mid], [r0 + 3], [r1 - 2], [r0 + 40, mid + 20], [r1 - 30]):
        b.eval(f"{S}.loose.all.slice().forEach(t => {S}.loose.remove(t)); 1")
        aim(0)
        for x in at:
            b.eval(f"{S}.loose.make({{ x: {x}, y: {D12} - 3, route: 'inside' }}, true); 1")
        for _ in range(4):
            aim(1)
            aim(0)
        lie = js(b, f"{S}.loose.all.map(t => [Math.round(t.img.x), t.resting, Math.round(t.img.y)])")
        discs = b.eval(f"{S}.worldLayer.list.filter(i => i.texture?.key === 'shuffle-disc').length")
        ok &= check(len(lie) == len(at) and discs == 1 and all(q[1] and abs(q[2] - D12 + 3) < 2 and (q[0] > r1 + 50 or q[0] < r0 - 45) for q in lie), f"tangerines {[round(x - r0) for x in at]} px along it: past the far player, on the deck; one disc", (lie, discs, (r0, r1)))
    n = b.state()["tangerines"]
    b.teleport(js(b, f"{S}.loose.all.map(t => t.img.x)")[0], D12)
    wait(0.8)
    ok &= check(b.state()["tangerines"] == n + 1, "hers to pick up", b.state())
    ok &= check(not b.errors, "no errors", b.errors[:2])
    b.shot("region8-shuffle")
    return ok


def scenario_region8__horn(b):
    """The horn's scene as remade (docs/horn-remake-log.md, the user, 2026-11-27): nobody on the top but Bumbot on the
    horn's bar; the cord pulses where E would pull; E from either side; the camera pans from the top to the sun deck, on
    to the bow and back to her; the officer's card lies where it will lie; the old lady's things stay; she is hers in
    under fourteen seconds."""
    S, W = "window.__ship", "window.__ship.world"
    b.open("?reset&play&at=funnel&did=engineer")
    wait(0.8)
    top = js(b, f"{W}.data.funnel.y")
    cord = js(b, f"{W}.story.cordAt.x")
    ok = check(js(b, f"{W}.story.hornCat.visible") and not js(b, f"{W}.people.list.some(q => q.on && q.y < {top} + 8)"),
               "on the top: Bumbot on the horn's bar, and nobody else")
    b.eval(f"(w => {{ w.def.swoop = 1000; w.nextAt = Infinity; }})({W}.story.funnelWind)")
    # (Toward the cord from whichever side she stands: from the funnel's start she is a few px either side of it, and a
    # walk to the right from its right side took her 21 px past, out of E's reach, under six browsers; 2026-12-03.)
    side = "right" if b.state()["x"] < cord else "left"
    hold_until(b, side, lambda s: abs(s["x"] - cord) < 8, 6)
    wait(0.5)
    hl = js(b, f"{S}.highlight.state()")
    ok &= check(any("horn_cord" in q["key"] and len(q["parts"]) == 2 for q in hl), "at the cord its rope and handle pulse", hl)
    # E in the air does nothing. (In a calm of the funnel's gusts with 2.5 s of it left: a hop in a blow carried her 30 to
    # 60 px past the cord, out of E's reach, whenever the page's load put her there in one; 2026-12-03.)
    wait_js(b, f"(G => {{ const g = G.def.gust, t = ({S}.time.now / 1000) % g.every; return t < g.every - g.blow - g.tell - 2.5; }})({W}.story.funnelGusts)", 9)
    b.key("space", True); wait(0.12); b.tap("e"); b.key("space", False); wait(0.9)
    ok &= check(b.state()["mode"] == "play", "E in the air: nothing", b.state())
    t0 = now()
    b.tap("e")
    wait(0.3)
    ok &= check(b.state()["mode"] == "scripted", "E at the cord: the scene", b.state())
    her = b.state()["x"]
    L = js(b, f"{W}.data.topdeck.lady")
    sun, places = L["viewX"], []
    pool = js(b, f"{W}.story.flocks.find(f => f.def.id === 'gull_bow_a').birds.map(q => q.x)")
    bow = (min(pool) + max(pool)) / 2        # (the kids' pool: the user, 2026-11-27, of the windscreen's rail)
    while now() < t0 + 16 and not (b.state()["mode"] == "play" and "horn" in flags(b)):
        wait(0.1)
        c = js(b, f"(c => Math.round(c.worldView.centerX))({S}.cameras.main)")
        place = "top" if abs(c - her) < 80 else "sun" if abs(c - sun) < 3 else "bow" if abs(c - bow) < 3 else "between"
        if not places or places[-1] != place:
            places.append(place)
    took = now() - t0
    ok &= check(took < 14.0, "she is hers again in under fourteen seconds", round(took, 2))
    ok &= check(places == ["top", "between", "sun", "between", "bow", "between", "top"], "the camera: from the top to the sun deck, on to the bow, and back to her, a pan each", places)
    wait(0.5)
    c = js(b, f"(c => [c.worldView.centerX, !!c._follow])({S}.cameras.main)")
    ok &= check(abs(c[0] - b.state()["x"]) < 60 and c[1], "the camera is on her again, and follows her", c)
    ok &= check(abs(b.state()["x"] - her) < 12 and b.state()["y"] == top, "she stands where she pulled", b.state())
    c = js(b, f"(c => [c.items[0].visible, c.items[0].x, c.x])({S}.progress.cards.find(c => c.card === 'off'))")
    ok &= check(c[0] and abs(c[1] - c[2]) < 12, "the Officer's card lies at its place on the sun deck", c)
    bags = js(b, f"(t => t.items.length === 4 && t.items.every(i => i.visible) && {W}.shown(t))({W}.things.find(t => t.id === 'prop_sunbed'))")
    ok &= check(bags, "the lounger, her two bags and her duffel stay where they were")
    ok &= check(not js(b, f"{W}.solids.some(q => q.id === 'blk_oldlady' && {W}.shown(q))"), "and are no block")
    o = js(b, f"{W}.story.oldLady.state()")
    ok &= check(not o["visible"] and not o["book"] and js(b, f"{W}.things.some(t => t.id === 'book_8' && {W}.shown(t))"),
                "the old lady is away; she never had her mojito: her book lies on the lounger", o)
    ok &= check(not js(b, f"{W}.shown({W}.things.find(t => t.id === 'src_cocktail'))"), "and the pool bar has no mojito for nobody")
    ok &= check(not js(b, f"{W}.story.hornCat.visible"), "Bumbot is off the horn")
    ok &= check(js(b, f"{S}.viewOverride") is None, "the decks are shown as she sees them again")
    b.shot("region8-horn-after")
    # From the cord's aft side, in a new game: the same scene, facing forward.
    b.open("?reset&play&at=funnel&did=engineer")
    wait(0.6)
    b.eval(f"(w => {{ w.def.swoop = 1000; w.nextAt = Infinity; }})({W}.story.funnelWind)")
    b.teleport(cord + 40, top)
    wait(0.4)
    b.hold("left", 0.25)
    wait(0.2)
    b.tap("e")
    ok &= check(wait_flag(b, "horn", 17) and wait_js(b, f"{S}.mode === 'play'", 3), "from the cord's aft side: the same scene", b.state())
    ok &= check(not b.errors, "no errors", b.errors[-2:])
    return ok


def scenario_region8__lady(b):
    """Deck 12's old lady (made again, the user, 2026-12-14; src/world/oldlady.js): nobody passes her before the horn, running, jumping or
    jumping in a dash, from either side; she glares at whoever comes near; a tangerine rolled at her or lobbed over her comes back to the
    side it was thrown from; E with nothing shows her wish again; with her mojito, from her feet's side, she has it, gives her book, sleeps,
    and is still no way past."""
    S, W = "window.__ship", "window.__ship.world"
    OL = f"{W}.story.oldLady"
    b.open("?reset&play&at=sundeck")
    wait(0.6)
    b.eval(f"(P => {{ P.learn('dash'); }})({S}.progress); {S}.save.tangerines = 20; {S}.refreshHud()")
    L = js(b, f"{W}.data.topdeck.lady")
    ok = True
    for way, sg in (("right", 1), ("left", -1)):
        ends = []
        for dash in (False, True):
            for off in (90, 110, 130):
                b.eval(f"{S}.save.tangerines = 20")
                b.teleport(L["x"] - sg * 190, D12)
                wait(0.3)
                b.key(way, True)
                hold_until(b, way, lambda s: (L["x"] - s["x"]) * sg < off, 3)
                b.key(way, True)
                if dash:
                    b.tap("d")
                b.key("space", True)
                wait(1.5)
                b.key("space", False)
                b.key(way, False)
                ends.append(round((b.state()["x"] - L["x"]) * sg))
        ok &= check(all(-L["half"] - 9 < e < -L["half"] for e in ends), f"going {'aft' if sg > 0 else 'forward'}: no jump, no dash passes her", ends)
        ok &= check(js(b, f"{OL}.glaring") and js(b, f"{OL}.clip") == "look", "and she glares", js(b, f"{OL}.state()"))
        backs = []
        for lob in (False, True):
            for m in (56, 90, 140):
                b.eval(f"(l => [...l.all].forEach(t => l.remove(t)))({S}.loose); {S}.save.tangerines = 20")
                b.teleport(L["x"] - sg * m, D12)
                b.eval(f"{S}.player.setFlipX({str(sg < 0).lower()})")
                wait(0.4)
                if lob:
                    b.key("up", True)
                b.tap("f")
                wait(0.1)
                b.key("up", False)
                wait(3.2)
                backs.append(js(b, f"{S}.loose.all.map(t => Math.round((t.img.x - {L['x']}) * {sg}))"))
        ok &= check(all(x < -L["half"] for q in backs for x in q), "a tangerine, rolled or lobbed, comes back off her, never left behind the wall", backs)
    b.eval(f"(l => [...l.all].forEach(t => l.remove(t)))({S}.loose)")
    b.teleport(L["x"] + 56, D12)
    wait(0.8)
    ok &= check(js(b, f"{W}.people.byId.npc_oldlady.bubbleShown"), "her wish over her head")
    b.tap("e")
    wait(0.4)
    ok &= check(b.state()["mode"] == "play" and "lady" not in flags(b), "E with nothing: her wish again, no more")
    b.eval(f"{W}.carryBox.take('cocktail')")
    wait(0.2)
    b.tap("e")
    seen = []
    end = now() + 16
    while now() < end and "lady" not in flags(b):
        c = js(b, f"{OL}.clip")
        if not seen or seen[-1] != c:
            seen.append(c)
        wait(0.05)
    ok &= check([c for c in seen if c in ("take", "sip", "sip2", "back", "give")] == ["take", "sip", "sip2", "back", "give"],
                "E with her mojito: she takes it, two sips, the glass back, her book held out", seen)
    ok &= check(carrying(b) is None and b.eval(f"{S}.save.books['8']") == "held", "the tray gone, her book hers", b.eval(f"{S}.save.books"))
    ok &= check(wait_js(b, f"{OL}.clip === 'doze'", 5), "she falls asleep")
    b.shot("region8-lady-asleep")
    b.hold(["left", "space"], 1.2)
    s = b.state()
    ok &= check(s["x"] > L["x"] + L["half"], "asleep she is no way past either: only the horn moves her", s["x"] - L["x"])
    ok &= check(not b.errors, "no errors", b.errors[-2:])
    return ok


def scenario_region8__tshirt(b):
    """His navy t-shirt (§4 2.1, thing 13; deck 12): not on the sun deck's lounger before the table scene; after it,
    folded on the first of the two new loungers (the user's placing: both 2 px down, the second 4 px aft), and E takes
    it, a thing of his."""
    S = "window.__ship"
    shirt = f"{S}.world.things.find(t => t.id === 'keep_tshirt')"
    loungers = ("JSON.stringify((() => { const out = []; const walk = l => { for (const o of l) { if (o.list) walk(o.list);"
                " if (o.frame?.name === 'sunlounger-long-w20') { const r = o.getBounds(); out.push([Math.round(r.x), Math.round(r.bottom)]); } } };"
                f" walk({S}.children.list); return out.sort((a, b) => a[0] - b[0]); }})())")
    b.open("?reset&play&at=deck12")
    wait(0.4)
    ok = check(not b.eval(f"!!({shirt}?.pick?.visible)"), "before the table scene: no shirt on the lounger")
    # (Deck 12's only, forward of the old lady's own: deck 10's first balcony has one too since thing 14.)
    got = [g for g in json.loads(b.eval(loungers)) if abs(g[1] - D12) < 8 and g[0] < exact_x(120)]
    ok &= check(got == [[exact_x(111.0) - 40, D12 + 2], [exact_x(112.8) - 36, D12 + 2]],
                "the two new loungers where the user put them", got)
    b.open("?reset&play&at=deck12&did=table")
    wait(0.4)
    pick = b.eval(f"[{shirt}.pick.visible, {shirt}.pick.x, {shirt}.pick.y]")
    ok &= check(pick == [True, exact_x(111.25), D12 - 10], "after it: folded on the first lounger's seat", pick)
    b.close_up("tshirt-lounger", exact_x(111.9), D12 - 20, 160, 60, 4)
    b.teleport(exact_x(111.25), D12)
    wait(0.3)
    b.tap("e")
    wait(0.4)
    ok &= check("keep:him:tshirt" in b.eval(f"{S}.save.keeps"), "E takes it, his", b.eval(f"{S}.save.keeps"))
    return ok


def scenario_region8__champs(b):
    """Champs Bar redecorated after the real bar (the user, 2026-12-17, 12N): its back one picture over the live sea, its two
    windows open and nothing else of it; the old pieces and the yellow plate gone; the fans at the counter's two ends and
    before the screen, clear of each other; the whole room walked from end to end."""
    S = "window.__ship"
    b.open("?reset&play&at=champs", start=None)
    wait(0.5)
    x0 = exact_x(82)
    ok = check(js(b, f"(k => k && [k.x, k.y, k.width, k.height])({S}.worldLayer.list.find(o => o.texture?.key === 'champs-room'))") == [x0, D12 - 128, 960, 128], "the room is one picture")
    glass = js(b, "(() => { const c = document.createElement('canvas'), i = window.__ship.textures.get('champs-room').getSourceImage(); c.width = i.width; c.height = i.height;"
                  " const g = c.getContext('2d'); g.drawImage(i, 0, 0); const d = g.getImageData(0, 0, i.width, i.height).data, P = window.__ship.cache.json.get('champs').panes, n = P.map(() => 0); let out = 0;"
                  " for (let y = 0; y < i.height; y++) for (let x = 0; x < i.width; x++) if (!d[(y * i.width + x) * 4 + 3]) {"
                  " const k = P.findIndex(([a, t, w, h]) => x >= a && x < a + w && y >= t && y < t + h); k < 0 ? out++ : n[k]++; } return [n, out, P]; })()")
    ok &= check(len(glass[0]) == 2 and all(0.85 * w * h < n < w * h for n, (_, _, w, h) in zip(glass[0], glass[2])) and glass[1] == 0, "its two windows are open to the sea between their mullions, and nothing else of it", glass[:2])
    left = js(b, f"{S}.worldLayer.list.filter(o => o.texture?.key === 'shipart' && o.visible && o.x > {x0} && o.x < {x0 + 960} && o.y > {D12 - 126} && o.y < {D12 + 6} && o.frame.name !== 'rope-barrier').map(o => o.frame.name)")
    plate = js(b, f"{S}.worldLayer.list.filter(o => (o.text || o.signText || '').startsWith('Champs')).length")
    ok &= check(not left and plate == 0, "the old pieces and the plate by the door gone", (left, plate))
    fans = js(b, f"['amb_champs_d', 'amb_champs_c', 'haz_fan_12_1'].map(id => {{ const p = {S}.world.people.byId[id]; return [Math.round(p.sprite.x) - {x0}, p.sprite.flipX]; }})")
    ok &= check(fans == [[340, False], [551, True], [614, False]], "a fan at each end of the counter, facing it, the third before the screen", fans)
    b.shot("region8-champs")
    b.teleport(exact_x(101), D12)
    s = hold_until(b, "left", lambda s: s["x"] < exact_x(84.4), 14)
    ok &= check(s["x"] < exact_x(84.4) and s["mode"] == "play", "and she walks it from end to end", s["x"] - x0)
    return ok


def scenario_region8__handheld(b):
    """His handheld (§4 2.1, thing 15; deck 12, Champs): not on the sofa before the table scene; after it, on the left
    seat cushion of the sofa under the aft windows (the user's), and E takes it, a thing of his. (The sofa navy and part of the
    room's picture since 2026-12-17.)"""
    S = "window.__ship"
    item = f"{S}.world.things.find(t => t.id === 'keep_handheld')"
    b.open("?reset&play&at=deck12")
    wait(0.4)
    ok = check(not b.eval(f"!!({item}?.pick?.visible)"), "before the table scene: no handheld on the sofa")
    b.open("?reset&play&at=deck12&did=table")
    wait(0.4)
    pick = b.eval(f"[{item}.pick.visible, {item}.pick.x, {item}.pick.y]")
    ok &= check(pick == [True, exact_x(97.9167), D12 - 18], "after it: on the sofa's left seat cushion", pick)
    seat = js(b, "(() => { const c = document.createElement('canvas'), i = window.__ship.textures.get('champs-room').getSourceImage(); c.width = i.width; c.height = i.height;"
                 " const g = c.getContext('2d'); g.drawImage(i, 0, 0); return Array.from(g.getImageData(" + f"{exact_x(97.9167) - exact_x(82)}, 112, 1, 1).data); }})()")
    ok &= check(seat[2] > seat[0] + 15, "the navy sofa under it", seat)
    b.close_up("handheld-sofa", exact_x(98.3), D12 - 24, 120, 60, 5)
    b.teleport(exact_x(97.9167), D12)
    wait(0.3)
    b.tap("e")
    wait(0.4)
    ok &= check("keep:him:handheld" in b.eval(f"{S}.save.keeps"), "E takes it, his", b.eval(f"{S}.save.keeps"))
    return ok


def scenario_region9(b):
    """Region 9 (docs/build-plan.md, step 9): the wedding at Champs' door, the cake from Cagney's
    (it sways and goes over; carried steadily it arrives), the party into the chapel and the
    ceremony there, the Spinnaker's bar and piano, the kids' pool's slide, the spa's steam, the
    officers' corridors, the bridge's beat with the alarm and the hatch, the captain's door, the
    kids' clubs' ball pit and fort, and the Library's odd book that opens the nook."""
    enter_region9(b)
    ok = True
    S, W = "window.__ship", "window.__ship.world"
    B = b.eval(f"{W}.data.bow")
    seen = lambda: save_list(b, "seen")
    got = lambda tid: any(t == tid or t.startswith(tid + "#") for t in save_list(b, "collected"))
    # The wedding: the door is roped off, the party beyond it; the cake on its table from the start.
    src = b.eval(f"{W}.things.find(t => t.id === 'src_cake').x")
    b.teleport(src + 8, D12)
    wait(0.3)
    ok &= check(b.eval(f"{W}.things.find(t => t.id === 'src_cake').items.every(i => i.visible)"), "the cake on its table from the start, the planner not met yet (the user, 2026-12-17)")
    pl = person(b, "npc_planner")
    # (From the lobby's side: at Champs' side the planner is in reach, and E is hers.)
    b.teleport(exact_x(82) + 60, D12)
    wait(0.3)
    b.hold("left", 0.6)
    s = b.state()
    ok &= check(s["x"] > exact_x(82) and not door_open(b, "part-door-12-82"), "Champs' door to the forward lobby: shut, the wedding's rope across it", s["x"] - exact_x(82))
    ok &= check(person(b, "amb_wed_bride")["on"] and not person(b, "amb_cer_bride")["on"], "the party waits in the lobby", person(b, "amb_wed_bride"))
    b.teleport(pl["x"] + 110, D12)
    wait(0.5)
    ok &= check(b.eval(f"{W}.people.byId.npc_planner.bubbleItems[0].visible"), "near the planner: her bubble, a cake", flags(b)[-3:])
    b.teleport(pl["x"] + 34, D12)
    wait(0.3)
    b.tap("e")
    wait(0.5)
    ok &= check("wedding" not in flags(b) and b.state()["mode"] == "play", "E without it: nothing yet")
    # No way past her, and no bounce (the user, 2026-12-17): run at, and jumped at.
    b.teleport(pl["x"] + 90, D12)
    b.key("left", True)
    wait(0.9)
    b.key("space", True)
    wait(0.5)
    b.key("space", False)
    wait(0.8)
    b.key("left", False)
    ok &= check(20 < b.state()["x"] - pl["x"] < 46 and b.state()["mode"] == "play" and not b.eval(f"{S}.lastMishap"), "the planner: run at and jumped at, she is stopped before her, no bounce", (b.state()["x"] - pl["x"], b.eval(f"{S}.lastMishap?.id")))
    b.shot("region9-planner")
    # The cake, balanced (the user, 2026-12-17): one cake, off its table while she has it; walked on it leans back till it goes over.
    box = f"{W}.carryBox"
    lean = lambda: b.eval(f"{box}.lean ?? 0")
    on_table = lambda: b.eval(f"{W}.things.find(t => t.id === 'src_cake').items.some(i => i.visible)")
    mess = lambda: b.eval(f"{S}.worldLayer.list.filter(i => i.texture?.key === 'cake-fall').map(i => [i.x, i.y, Number(i.frame.name), i.flipX])")
    b.teleport(src + 8, D12)
    wait(0.3)
    ok &= check(on_table(), "the cake on its table")
    b.tap("e")
    wait(0.3)
    ok &= check(carrying(b) == "cake" and not on_table(), "E at the cake on its table: in her hands, the table empty", (carrying(b), on_table()))
    b.eval("window.__ship.lockedUntil = 0; window.__ship.alert.setVisible(false)")
    # (In Champs: on the sun deck a gust adds to the lean, by its phase.)
    b.teleport(exact_x(100.5), D12)
    b.eval(f"{box}.lean = 0; 1")
    b.key("left", True)
    wait(2.0)
    w1 = lean()
    ok &= check(0.15 < w1 < 0.6, "walking left, it leans back little by little", w1)
    b.key("left", False)
    b.hold("right", 0.5)
    w2 = lean()
    ok &= check(abs(w2) < w1 - 0.1, "a step the way it leans rights it", (w1, w2))
    wait(1.5)
    ok &= check(abs(lean()) < 0.1, "standing still rights the rest", lean())
    b.eval(f"{box}.lean = 0.9; 1")
    b.key("left", True)
    ok &= check(wait_js(b, f"!{W}.carry", 3), "the key held on: it goes over")
    b.key("left", False)
    ok &= check(b.state()["mode"] == "scripted" and len(mess()) == 1 and not mess()[0][3], "back over her as it leant, she held while it falls", (b.state()["mode"], mess()))
    wait(1.4)
    ok &= check(b.state()["mode"] == "play" and mess() and mess()[0][2] == 14, "she is hers again, the mess on the floor", (b.state()["mode"], mess()))
    b.shot("region9-cake-fallen")
    b.teleport(src + 8, D12)
    wait(0.1)
    sigh, end = False, now() + 2.5
    while now() < end and not sigh:
        sigh = b.eval(f"{W}.people.byId.npc_pastrychef.sprite.anims.currentAnim?.key") == "people-pastrychef-sigh"
        wait(0.05)
    ok &= check(sigh, "the pastry chef sighs", b.eval(f"{W}.people.byId.npc_pastrychef.sprite.anims.currentAnim?.key"))
    ok &= check(not mess(), "out of the picture the mess is gone", mess())
    ok &= check(on_table(), "a fresh cake on the table")
    wait(1.8)
    # Knocked out of her hands: no hold, it goes over away from the knock. (Run by hand: whoever bumps her calls the same.)
    b.tap("e")
    wait(0.3)
    b.teleport(exact_x(130), D12)
    b.eval(f"{box}.spill({S}.player.x + 20); 1")
    wait(0.1)
    ok &= check(not carrying(b) and b.state()["mode"] == "play" and mess() and mess()[0][3], "knocked: it falls away from the knock, she is not held", (carrying(b), b.state()["mode"], mess()))
    wait(1.5)
    # Brought: the last stretch through Champs, a step back whenever it leans far.
    b.teleport(src + 8, D12)
    wait(0.3)
    b.tap("e")
    wait(0.3)
    b.teleport(pl["x"] + 440, D12)
    end = now() + 30
    while now() < end and b.state()["x"] > pl["x"] + 36 and carrying(b) == "cake":
        b.key("left", True)
        wait(0.05)
        if lean() > 0.6:
            b.key("left", False)
            b.key("right", True)
            while lean() > 0.12 and now() < end:
                wait(0.05)
            b.key("right", False)
    b.key("left", False)
    ok &= check(carrying(b) == "cake" and b.state()["x"] <= pl["x"] + 40, "balanced through Champs to the planner", (carrying(b), lean(), b.state()["x"] - pl["x"]))
    wait(0.3)
    b.tap("e")
    # The walk, gone through and made again 2026-12-17 (src/world/wedding.js): her hands down once the planner has it; nobody fades;
    # the other decks stay dark; the couple's own picture, and the planner's; the stand shoved along by the door.
    wait(1.0)
    dim = lambda: b.eval(f"{S}.deckDim.shown")
    ok &= check(not carrying(b) and b.eval(f"{S}.player.frame.name") not in b.eval(f"{S}.cache.json.get('her-meta').anims['carry-stand']"), "the planner has the cake, her own hands are down", b.eval(f"{S}.player.frame.name"))
    ok &= check(b.eval(f"{S}.worldLayer.list.filter(i => i.texture?.key === 'wedding' && i.visible).length") == 2, "the couple and the planner in their own pictures")
    seen_alpha, least = [], 1
    end = now() + 12
    party = ["amb_wed_a", "amb_wed_b", "amb_wed_c", "amb_wed_d", "amb_wed_groom", "amb_wed_bride", "npc_planner"]
    while now() < end and "wedding" not in flags(b):
        seen_alpha += b.eval(f"[{','.join(repr(q) for q in party)}].map(id => {W}.people.byId[id].sprite).filter(i => i.visible).map(i => i.alpha)")
        least = min(least, dim())
        if abs(now() - (end - 8)) < 0.06: b.shot("region9-wedding")
        wait(0.1)
    ok &= check(seen_alpha and min(seen_alpha) == 1, "nobody fades at the chapel's door", min(seen_alpha or [0]))
    ok &= check(least > 0.95, "the other decks stay dark all along", least)
    ok &= check(wait_flag(b, "wedding", 30), "E with the cake: the party files into the chapel", flags(b)[-3:])
    stand = b.eval(f"{S}.worldLayer.list.filter(i => i.frame?.name === 'rope-barrier' && i.visible && Math.abs(i.x - {exact_x(82)}) < 80).map(i => i.x - {exact_x(82)})")
    ok &= check(stand == [], "the PRIVATE EVENT stand is gone with the event", stand)
    ok &= check(not person(b, "amb_wed_bride")["on"] and not person(b, "npc_planner")["on"], "the lobby is clear")
    ok &= check(use_door(b, 12, 82, 1), "and Champs' door opens")
    b.hold("left", 1.0)
    ok &= check(9 in save_list(b, "regions"), "region 9: deck 12's forward lobby", b.state())
    # The chapel: the ceremony, the first time she looks in.
    ok &= check(not b.eval("window.__ship.checkpoints.some(c => c.id === 'cp_chapel')"), "(the chapel's lobby has no checkpoint since plan-the-rest §7e)")
    b.teleport(B["wedding"]["chapelX"], D12)
    wait(0.3)
    b.tap("e")
    wait(2.6)
    ok &= check(route(b) == "chapel" and person(b, "amb_cer_bride")["on"], "E at the chapel's door: the couple at the altar, the guests", route(b))
    b.shot("region9-ceremony")
    ok &= check(wait_flag(b, "ceremony", 12), "the ceremony: a kiss", flags(b)[-3:])
    ok &= check("sec_bouquet" not in save_list(b, "seen"), "watched only: no secret yet (it is the bouquet caught, `region9.ceremony`)")
    b.tap("e")
    wait(0.9)
    ok &= check(route(b) == "inside", "out again", route(b))
    ok &= check("bouquet" not in flags(b) and b.state()["mode"] == "play", "out of the door with the bouquet in the air: not hers", flags(b)[-3:])
    # The Spinnaker: two tangerines on the bar, a few notes on the piano.
    b.teleport(exact_x(57), D12)
    hold_until(b, "left", lambda s: s["x"] < exact_x(54.8), 4)
    ok &= check(got("tan_12_spinnaker"), "the Spinnaker's bar: its tangerines", save_list(b, "collected")[-3:])
    b.teleport(B["piano"]["x"] + 5, D12)
    wait(0.3)
    b.tap("e")
    wait(0.9)
    # (Her own clip at the keys since 2026-12-05, `piano-play`, her picture hidden while it plays.)
    play = f"[{S}.world.story.pianoPlay?.visible ?? false, {S}.player.visible]"
    ok &= check(b.state()["mode"] == "scripted" and b.eval(play) == [True, False], "E at the grand piano: she plays", b.eval(play))
    b.shot("region9-piano")
    # (Her songs are 8 to 13.5 s: wait until she is hers again.)
    t0 = now()
    while b.state()["mode"] != "play" and now() - t0 < 16:
        wait(0.2)
    ok &= check("sec_piano" in seen() and b.state()["mode"] == "play", "a few notes, and back")
    # The kids' pool: up the slide's ladder, down its chute, into the water.
    b.teleport(B["slide"]["ladderX"], D12)
    wait(0.3)
    b.tap("e")
    wait(0.9)
    b.shot("region9-slide")
    s = hold_until(b, [], lambda s: s["mode"] == "swim", 5)
    ok &= check(s["mode"] == "swim" and "sec_slide" in seen(), "E at the slide: down it and into the kids' pool", s)
    # The spa (deck 11): open now; the steam up from the sauna's coals (the user, 2026-11-22: no longer out of its door).
    b.teleport(exact_x(74) + 16, D11)
    b.tap("e")
    wait(0.2)
    ok &= check(door_open(b, "spa-door"), "the spa's door opens from the lobby now")
    st = B["steam"]
    b.teleport(st["x"], D11)
    ok &= check(scared(b, "Pfff", 7.0), "by the sauna's stove as its steam rises: fogged")
    # (Her gag, 17: out of the burst with her hair a huge puff, she fans herself, swoons and sits;
    # then her checkpoint.)
    GAG = "window.__ship.world.movers.find(m => m.constructor.name === 'Steam').pic"
    seen_gag, low = set(), False
    end = now() + 8
    while now() < end and b.state()["mode"] != "play":
        seen_gag.add(b.eval(f"{GAG}?.anims.currentAnim?.key ?? null"))
        low |= bool(b.eval(f"{GAG}?.anims.currentAnim?.key === 'gags-steam-swoon' && {GAG}.anims.currentFrame.index >= 5 && {GAG}.y === {D11 + 1}"))
        wait(0.1)
    ok &= check({"gags-steam-fan", "gags-steam-swoon"} <= seen_gag and b.state()["mode"] == "play",
                "her hair a puff, she fans herself and swoons; then she is back", sorted(k for k in seen_gag if k))
    ok &= check(low, "sat on the floor: 1 px lower than she stood")
    b.eval("window.__ship.lockedUntil = 0")
    rec = person(b, "amb_spa_reception")
    b.teleport(rec["x"] + 60, D11)
    wait(0.6)
    ok &= check(b.eval(f"{W}.people.byId.amb_spa_reception.sprite.anims.currentAnim?.key") == "people-spa_reception-bow", "the spa's receptionist bows")
    hold_until(b, "left", lambda s: s["x"] < rec["x"] - 34, 3)
    ok &= check(got("tan_11_spa"), "the tangerine on her desk", save_list(b, "collected")[-3:])
    b.shot("region9-spa")
    # Deck 10: the officers' corridor behind its gold door, an officer walking it, the bridge.
    go(b, 10, 78)
    ok &= check(use_door(b, 10, 74, 1), "the Officer's card opens the officers' corridor on deck 10")
    ok &= check(b.eval("window.__ship.world.movers.some(m => m.def?.id === 'haz_capofficer_10' && m.people[0].on)"), "an officer walks it")
    ok &= check(not b.eval("window.__ship.checkpoints.some(c => c.id === 'cp_officer')"), "(the officers' corridor has no checkpoint since plan-the-rest §7e)")
    # (Near-catch 6 as remade, 2026-11-25: src/world/bridge.js; its own checks are the case `region9.bridge`.)
    Q = f"{W}.story.bridge"
    ok &= check(js(b, f"{Q}.officer.visible && {Q}.officer.texture.key === 'bridge-stalk'"), "on the bridge the security officer is frozen mid-creep behind Bumbot")
    b.teleport(exact_x(40) + 16, D10)
    b.tap("e")
    wait(0.2)
    ok &= check(door_open(b, "bridge-door"), "the bridge's door")
    b.hold("left", 1.2)
    b.shot("region9-bridge")
    hold_until(b, "left", lambda s: s["mode"] == "scripted", 6)
    b.key("left", False)
    wait_js(b, f"{Q}.alarm", 6)
    wait(0.4)
    b.shot("region9-alarm")
    ok &= check(wait_flag(b, "bb6", 20), "near-catch 6: his net comes down on the alarm's button", flags(b)[-3:])
    ok &= check("alarm" in flags(b) and js(b, f"{Q}.ladder.visible && {Q}.lid.frame.name === {Q}.L.lid.frames - 1"), "the alarm; the hatch is open, its ladder down")
    ok &= check(js(b, f"{Q}.officer.visible && {Q}.officer.texture.key === 'bridge-netted'"), "the security officer sits under his own net, done for the day")
    b.teleport(exact_x(37.5) + 4, D10)
    wait(0.3)
    b.tap("e")
    wait(0.4)
    ok &= check(b.eval(f"{S}.save.books['10']") == "held", "the captain's book on the chart table: the tenth", b.eval(f"{S}.save.books"))
    b.eval("window.__ship.lockedUntil = 0; window.__ship.alert.setVisible(false)")
    # Deck 9: the officers' corridor, the captain's door.
    go(b, 9, 78)
    ok &= check(use_door(b, 9, 74, 1), "the Officer's card opens deck 9's officers' corridor")
    b.teleport(B["captain"]["x"] + 6, D9)
    wait(0.3)
    b.tap("e")
    wait(0.7)
    ok &= check(b.state()["mode"] == "scripted" and b.eval(f"{S}.player.anims.currentAnim?.key") == "her-knock", "E at the captain's door: a polite knock", b.eval(f"{S}.player.anims.currentAnim?.key"))
    b.shot("region9-knock")
    ok &= check(wait_js(b, f"{S}.mode === 'play'", 4) and "sec_captain" in seen(), "nobody answers")
    # (Then she turns to us and shrugs: the user, 2026-12-05.)
    ok &= check(b.eval(f"{S}.player.anims.currentAnim?.key") == "her-shrug", "she turns to us and shrugs", b.eval(f"{S}.player.anims.currentAnim?.key"))
    b.shot("region9-knock-shrug")
    # The fourteenth book, on the console table at the corridor's end (§4 2.1, 20; the user, 2026-11-21).
    bk = b.eval(f"(t => t && [t.x, t.y])({S}.world.things.find(t => t.id === 'book_14'))")
    b.teleport(bk[0], bk[1])
    wait(0.3)
    b.tap("e")
    wait_js(b, f"{S}.save.books['14'] === 'held'", 4)
    ok &= check(b.eval(f"{S}.save.books['14']") == "held", "the fourteenth book, on the console table at the corridor's end", b.eval(f"{S}.save.books"))
    # Deck 7: the kids' clubs behind the lobby's gold door: the ball pit, the fort.
    go(b, 7, 78)
    ok &= check(use_door(b, 7, 74, 1), "the Officer's card opens the kids' clubs")
    # (Splash Academy's siege and tag held still while this walks the room: their hits are `mishaps.stretches`' cases.)
    b.eval(f"(w => {{ const g = w.movers.find(m => m.def?.id === 'haz_siege'), t = w.movers.find(m => m.def?.id === 'haz_tag');"
           f" if (g) {{ g.lost = true; g.fly = null; }} if (t) t.frozenUntil = w.scene.time.now + 1e7; }})({S}.world)")
    pit = B["pit"]
    b.teleport(pit["x1"] + 40, D7)
    wait(0.3)
    b.hold("left", 0.5)
    s = b.state()
    ok &= check(s["x"] > pit["x1"] - 2, "the ball pit's padded wall stops her feet", s["x"] - pit["x1"])
    b.key("left", True)
    b.tap("space", 0.25)
    wait(0.7)
    x0 = b.state()["x"]
    wait(0.5)
    x1 = b.state()["x"]
    b.shot("region9-ballpit")
    ok &= check(b.eval(f"{S}.wading") and 25 < x0 - x1 < 60, "over it with a hop: she wades, at half her speed", (b.eval(f"{S}.wading"), x0 - x1))
    b.key("left", False)
    # (The hop may carry her over it: back to it through the balls.)
    wait(0.2)
    s = b.state()
    for q in pit["tangerines"]:
        s = b.state()
        hold_until(b, "right" if s["x"] < q["x"] else "left", lambda s: abs(s["x"] - q["x"]) < 6, 5)
    ok &= check(got("tan_7_ballpit") and got("tan_7_ballpit2"), "two of the balls are tangerines", save_list(b, "collected")[-3:])
    hold_until(b, "left", lambda s: s["x"] < pit["x0"] + 16, 5)
    b.key("left", True)
    b.tap("space", 0.25)
    wait(0.8)
    b.key("left", False)
    s = b.state()
    ok &= check(s["x"] < pit["x0"] and not b.eval(f"{S}.wading"), "and out over the far wall", s["x"] - pit["x0"])
    fort = b.eval(f"(t => ({{ x0: t.x0, x1: t.x1 }}))({W}.lows.find(t => t.id === 'haz_fort_7'))")
    b.teleport(fort["x1"] + 60, D7)
    wait(0.3)
    b.hold("left", 0.8)
    s = b.state()
    ok &= check(s["x"] > fort["x1"] - 4, "the pillow fort across Splash Academy stops her", s["x"] - fort["x1"])
    s = hold_until(b, ["down", "left"], lambda s: s["x"] < fort["x0"] - 24, 8)
    b.shot("region9-fort")
    ok &= check(s["x"] < fort["x0"], "on hands and knees she is through it", s["x"] - fort["x0"])
    # (Behind the fort since §7f P6: on through from the crawl to its kids' table, 29 m.)
    hold_until(b, "left", lambda s: s["x"] < exact_x(29.0) - 10, 4)
    ok &= check(got("tan_7_splash"), "a tangerine on the kids' table behind the fort", save_list(b, "collected")[-3:])
    # The fifteenth book, on top of Splash Academy's bookshelf (the user, 2026-11-27): E from the floor under it.
    bk = b.eval(f"(t => t && [t.x, t.y])({S}.world.things.find(t => t.id === 'book_15'))")
    b.teleport(bk[0], bk[1])
    wait(0.3)
    b.tap("e")
    wait_js(b, f"{S}.save.books['15'] === 'held'", 4)
    ok &= check(b.eval(f"{S}.save.books['15']") == "held", "the fifteenth book, on Splash Academy's bookshelf", b.eval(f"{S}.save.books"))
    # The Library's odd book: stuck while there are gaps on the shelf; with all fifteen back, the nook.
    N = B["nook"]
    b.teleport(N["x"] + 16, D6)
    wait(0.4)
    b.tap("e")
    wait(0.25)
    pulled = b.state()["mode"] == "scripted"
    wait(1.6)
    ok &= check(pulled and "nook" not in flags(b) and b.state()["mode"] == "play", "the odd book on the Library's bookcase: she pulls, it is stuck", (pulled, flags(b)[-2:]))
    b.eval("(s => { for (let n = 1; n <= 15; n++) s.save.books[n] = 'returned'; s.world.library.refresh(); s.progress.setFlag('books_all'); })(window.__ship)")
    wait(0.4)
    b.tap("e")
    b.shot("region9-oddbook")
    ok &= check(wait_flag(b, "nook", 8), "with all fifteen books back: it tips, and the bookcase slides aside", flags(b)[-2:])
    case = b.eval(f"(c => c && c.slide.x - c.home)({S}.world.story.cases)")
    ok &= check(case is not None and case > 50, "behind the other bookcase, the entrance open where it stood", case)
    b.teleport(N["x"], D6)
    wait(0.3)
    b.tap("e")
    wait(1.0)
    b.shot("region9-nook")
    ok &= check(route(b) == "nook", "E in the doorway: the reading nook", route(b))
    ok &= check(b.eval(f"!!{W}.things.find(t => t.id === 'pic_nook')"), "a frame on its wall")
    # Its armchair: all fourteen to read again (the user, 2026-11-22).
    chair = b.eval(f"(t => t && [t.x, t.y])({W}.things.find(t => t.id === 'chair_nook'))")
    b.teleport(chair[0], chair[1], "nook")
    wait(0.3)
    b.tap("e")
    wait_js(b, f"!!{W}.library.choosing", 4)
    row = b.eval(f"{W}.library.choosing && {W}.library.choosing.books.length")
    ok &= check(row == 15, "in its armchair, all fifteen books in the row", row)
    b.tap("escape")
    wait(1.5)
    ok &= check(not b.errors, "no errors", b.errors[:3])
    return ok


def scenario_region9__bridge(b):
    """Near-catch 6 as remade (2026-11-25, docs/near-catch-6-remake-log.md): the bridge's forward end. Bumbot on the
    console, the officer frozen mid-creep behind him, the escape hatch shut; she is taken, goes down on her heels and
    calls him softly; he comes to the alarm station's top; the officer's net comes down on its button as he springs;
    the hatch opens, its ladder comes down, he is up it; the officer sat under his own net; her way out up the hatch."""
    S, W = "window.__ship", "window.__ship.world"
    Q = f"{W}.story.bridge"
    b.open("?reset&play&at=bridge&did=horn")
    wait(0.5)
    R = js(b, f"{W}.data.bow.bridge")
    F, st, hatch = R["y"], R["stationX"], R["hatchX"]
    cat = f"{Q}.cat.sprite"
    frame = f"{S}.player.frame.name"
    A = js(b, f"{S}.cache.json.get('her-meta').anims")
    ok = check(js(b, f"{Q}.lid.frame.name === 0 && !{Q}.ladder.visible && {Q}.station.texture.key === 'bridge-station' && {W}.gates.find(g => g.needs === 'alarm').tiles.every(t => t.alpha === 0)"),
               "before: the hatch shut under the ceiling, no ladder, the alarm's button up")
    c0 = js(b, f"[{cat}.x, {cat}.y, {cat}.visible]")
    ok &= check(c0[2] and R["consoleX"] < c0[0] < st - 20 and c0[1] == F - 38, "Bumbot on the console's aft end", c0)
    o0 = js(b, f"[{Q}.officer.x + 64, {Q}.officer.texture.key, {Q}.officer.depth > {cat}.depth]")
    ok &= check(o0[1] == "bridge-stalk" and hatch + 20 < o0[0] < c0[0] - 30 and o0[2], "the officer frozen mid-creep behind him, in front of the console", o0)
    hold_until(b, "left", lambda s: s["mode"] == "scripted", 6)
    b.key("left", False)
    x0 = b.state()["x"]
    ok &= check(st + 50 <= x0 <= st + 62 and b.state()["y"] == F, "she is taken 60 px aft of the station", (x0, st))
    ok &= check(js(b, f"{S}.cameras.main.worldView.x") <= hatch - 55 and js(b, f"{S}.player.flipX"), "the picture has gone ahead of her on her way: the hatch well inside it as she is taken",
                js(b, f"{S}.cameras.main.worldView.x"))
    ok &= check(wait_js(b, f"{json.dumps(A['call-loop'])}.includes({frame})", 2), "down on her heels, a hand held out, beckoning", js(b, frame))
    ok &= check(wait_js(b, f"{S}.alert.visible && {S}.alert.text === 'Pss-pss-pss'", 1), "her soft call over her (not her cry)", js(b, f"{S}.alert.text"))
    b.shot("region9-bridge-call")
    ok &= check(wait_js(b, f"{cat}.x === {st} && {cat}.y === {F} - 37", 3), "he comes: onto the station's top, over its button")
    ok &= check(js(b, f"{Q}.station.texture.key") == "bridge-station" and not js(b, f"{Q}.alarm"), "the button still up")
    ok &= check(wait_js(b, f"{Q}.officer.texture.key === 'bridge-net'", 2), "the officer, come up behind him on tiptoe, swings")
    ok &= check(wait_js(b, f"{Q}.station.texture.key === 'bridge-station-down' && {Q}.alarm", 1) and js(b, f"{cat}.y") < F - 60,
                "the hoop comes down on the button as he springs clear: the button goes down, the alarm", js(b, f"{cat}.y"))
    b.shot("region9-bridge-clang")
    ok &= check(wait_js(b, f"{Q}.lamp.visible && {Q}.wash.fillAlpha > 0", 1), "the beacon lit, the red light")
    ok &= check(wait_js(b, f"{cat}.x < {R['consoleX']} && {cat}.y === {F} - 38 && {cat}.depth < {Q}.officer.depth && {cat}.flipX", 2),
                "Bumbot lands back on the console, forward of the officer, his head to the hatch", js(b, f"[{cat}.x, {cat}.y]"))
    ok &= check(wait_js(b, f"{Q}.lid.frame.name === {Q}.L.lid.frames - 1", 2), "the hatch's lid drops open")
    ok &= check(wait_js(b, f"{Q}.ladder.visible && {Q}.ladder.y === {R['ceil']} + {Q}.L.ladder.top", 2), "its ladder comes down, to the floor")
    ok &= check(wait_js(b, f"{Q}.climb.visible && !{cat}.visible", 1), "he runs for it: his climb")
    b.shot("region9-bridge-climb")
    ok &= check(wait_js(b, f"{json.dumps(A['look-up'])}.includes({frame})", 2), "she looks up after him")
    ok &= check(wait_js(b, f"{S}.mode === 'play'", 4) and b.state()["x"] == x0, "she is hers again where she stopped", b.state())
    ok &= check({"bb6", "alarm"} <= set(flags(b)) and js(b, f"{S}.player.flipX && !{Q}.climb.visible && !{cat}.visible"), "facing the ladder; Bumbot gone up the hatch", flags(b)[-3:])
    ok &= check(js(b, f"{Q}.officer.texture.key") == "bridge-netted" and js(b, f"{Q}.station.texture.key") == "bridge-station-down", "the officer sat under his own net; the button stays down")
    wait(1.0)
    ok &= check(js(b, f"{S}.cameras.main.followOffset.x") == 0, "the picture given back to her", js(b, f"{S}.cameras.main.followOffset.x"))
    wait(9)
    ok &= check(b.state()["mode"] == "play" and b.state()["x"] == x0, "ten seconds on: nothing more happens to her there", b.state())
    b.shot("region9-bridge-after")
    # Her way out: up the ladder into the hatch, the bridge kept open until she is out on the balcony.
    hold_until(b, "left", lambda s: s["x"] < hatch + 4, 4)
    b.key("left", False)
    b.key("up", True)
    ok &= check(wait_js(b, f"{S}.mode === 'ladder' && {S}.player.y < {R['ceil']} + 40", 4), "she climbs it", b.state())
    ok &= check(js(b, f"{S}.viewDeck") == 10 and js(b, f"{W}.herCut()")[2] == js(b, f"{Q}.mouth") and js(b, f"{Q}.top.visible"),
                "into the hatch: the bridge still open, her picture cut at the hatch's mouth, her head over the balcony's floor", js(b, f"[{S}.viewDeck, {W}.herCut()]"))
    b.shot("region9-bridge-out")
    ok &= check(wait_js(b, f"{S}.player.y === {R['ceil']} - 16", 3) and not js(b, f"{Q}.top.visible") and js(b, f"{W}.herCut()") is None, "out on the balcony forward of the spa, whole", b.state())
    b.key("up", False)
    return ok


def scenario_region9__bridge_jump(b):
    """Near-catch 6's line crossed in a jump: she comes straight down there and the scene begins as she lands."""
    S, W = "window.__ship", "window.__ship.world"
    Q = f"{W}.story.bridge"
    b.open("?reset&play&at=bridge&did=horn")
    wait(0.5)
    R = js(b, f"{W}.data.bow.bridge")
    b.teleport(R["stationX"] + 61 + 34, R["y"])
    wait(0.2)
    b.key("left", True)
    wait(0.12)
    b.tap("space")
    ok = check(wait_js(b, f"{S}.mode === 'scripted' && {S}.player.y < {R['y']} - 8", 2), "taken in the air across the line", b.state())
    b.key("left", False)
    x = b.state()["x"]
    ok &= check(wait_js(b, f"{Q}.playing", 2) and b.state()["x"] == x and b.state()["y"] == R["y"] and x > R["stationX"] + 40,
                "she comes straight down there, and the scene begins", (b.state(), x))
    ok &= check(wait_flag(b, "bb6", 12) and b.state()["x"] == x, "and runs to its end", flags(b)[-3:])
    return ok


def scenario_region9__sneezer(b):
    """The spa's salon made again and the man under the hood dryer (the user, 2026-12-15: 11DJ, 11DM, 11DO, 12%, mirrored; src/world/sneezer.js): the room as approved, his
    round; a slice on her eyes from the front, running, standing and in a jump, then her checkpoint (47); off her hair from behind; nothing in her dash; a tangerine off him."""
    S, D11, K = "window.__ship", floor_y(11), mover("haz_sneezer")
    st = lambda: b.eval(f"{K}.state()")
    hit = lambda: b.eval(f"{S}.lastMishap && {S}.lastMishap.id")
    b.open("?reset&play&at=salon11&did=bb1&tangerines=infinite", start=None)
    ok = check(abs(b.state()["x"] - exact_x(67.6)) < 4, "the start place", b.state()["x"])
    pieces = b.eval(f"{S}.worldLayer.list.filter(o => /^(salon-|hood-dryer|manicure)/.test(o.frame?.name ?? '')).map(o => [o.frame.name, o.x]).sort()")
    ok &= check(pieces == [["hood-dryer-lt", 3557], ["manicure-table-lt", 3469], ["salon-chair-lt", 3351], ["salon-station-lt", 3216.5], ["salon-station-lt", 3355.5]],
                "the new pieces at 12%, the old ones gone", pieces)

    def until(lo, hi):
        end = now() + 16
        while now() < end and not lo <= st()["t"] < hi:
            b.advance(1 / 60, draw=False)
        return lo <= st()["t"] < hi

    # His round, seen from out of the slices' reach.
    b.teleport(exact_x(60.2), D11)
    ok &= check(until(-2600, -2400), "asleep", st())
    seen, end = [], now() + 8.0
    while now() < end:
        b.advance(1 / 60, draw=False)
        q = st()
        k = ("ah" if q["speech"] else "achoo" if q["shout"] else "") + ":" + q["clip"]
        if not seen or seen[-1] != k:
            seen.append(k)
    ok &= check(seen[:7] == [":calm", "ah:sneeze", "achoo:sneeze", ":sneeze", ":bare", ":fresh", ":calm"], "asleep, his warning, the sneeze, his eyes shut, a fresh slice", seen)
    ok &= check(not hit(), "out of their reach nothing happens", hit())

    def meet(m, t, keys=(), tap=None, after=1.2):
        """Set down at m metres `t` ms from his sneeze, with the keys held; what hit her, and whether a slice was on her eyes."""
        b.eval(f"{S}.lastMishap = null")
        b.teleport(exact_x(57), D11)
        wait(0.3)
        until(t - 100, t - 40)
        b.teleport(exact_x(m), D11)
        for k in keys:
            b.key(k, True)
        if tap:
            while st()["t"] < tap[1]:
                b.advance(1 / 60, draw=False)
            b.tap(tap[0])
        worn, off, end = False, False, now() + after
        while now() < end:
            b.advance(1 / 60, draw=False)
            q = st()
            worn |= q["worn"] and b.eval(f"{K}.mask.visible")
            off |= any(c["off"] for c in q["slices"])
        for k in keys:
            b.key(k, False)
        return hit(), worn, off

    for what, m, t, keys, tap in (("running at him", 60.6, -500, ["right"], None), ("stood in front of him", 62.2, -300, [], None), ("in a jump", 61.0, -400, ["right"], ("space", -40))):
        if what.startswith("stood"):
            b.teleport(exact_x(57), D11)
            b.hold("right", 0.05)
        got = meet(m, t, keys, tap)
        ok &= check(got[0] == "47" and got[1], f"{what}: a slice on her eyes", got)
        if what.startswith("running"):
            b.shot("region9-sneezer")
        ok &= check(wait_js(b, f"{S}.mode === 'play' && !{S}.scareFrom", 8) and not st()["worn"], "then her checkpoint, the slice gone", (b.state()["x"] / 48 - 10, st()["worn"]))
    got = meet(63.9, -120, ["left"])
    ok &= check(got[0] is None and not got[1] and got[2], "from behind they bounce off her hair", got)
    for t in (-60, 60, 200):
        got = meet(61.4, t - 150, ["right"], ("d", t))
        ok &= check(got[0] is None and not got[1], f"her dash {t} ms from the sneeze: through them", got)
    for m, way in ((62.0, "right"), (64.75, "left")):
        b.teleport(exact_x(57), D11)
        until(1000, 1400)
        b.teleport(exact_x(m), D11)
        b.hold(way, 0.04)
        b.tap("f")
        off, end = False, now() + 1.5
        while now() < end:
            b.advance(1 / 60, draw=False)
            off |= bool(b.eval(f"{S}.loose.all.some(t => t.offMan)"))
        ok &= check(off and not hit(), "a tangerine bounces off him", (m, way, off))
    return ok


def scenario_region9__colour(b):
    """The salon's stylist and his client, the wrong colour (the user, 2026-12-15: 11DR; src/world/wrongcolour.js): a whole round, her hair through its colours and back;
    her phone scrolled on all the while, at rest only as she looks up; the mirrors swapped; passed both ways, in a jump, in the dash; a tangerine goes by."""
    S, D11, X = "window.__ship", floor_y(11), exact_x(57.3)
    K = mover("amb_wrong_colour")
    st = lambda: b.eval(f"{K}.state()")
    hit = lambda: b.eval(f"!!{S}.lastMishap")
    b.open("?reset&play&at=salon11&did=bb1&tangerines=infinite", start=None)
    b.teleport(exact_x(59.0), D11)
    M = b.eval(f"(({{ steps, up, flicks, thumbMs, rest }}) => ({{ steps, up, flicks, thumbMs, rest }}))({K}.meta)")
    total = sum(m for _, m in M["steps"]) / 1000
    ok = check(24 < total < 27, "a round's length", total)
    ok &= check(b.eval(f"!{S}.world.people.byId.amb_stylist && {S}.worldLayer.list.filter(o => o.frame?.name === 'salon-station-lt' && o.flipX).map(o => o.x).join()") == "3216.5",
                "the stylist of before gone, the forward table turned with them")
    seen, hair, scrolled, stuck, still = set(), [], set(), 0, 0
    last = None
    for _ in range(int((total + 0.5) * 60)):
        b.advance(1 / 60, draw=False)
        q = st()
        seen.add(q["step"])
        if not hair or hair[-1] != q["hair"]:
            hair.append(q["hair"])
        if q["up"]:
            still += q["phone"] >= M["rest"]
        else:
            scrolled.add(q["phone"])
            stuck = stuck + 1 if q["phone"] == last else 0
            ok &= stuck < 12
        last = q["phone"]
    ok = check(ok and len(seen) == len(M["steps"]), "the whole round, her finger never at rest but as she looks up", (len(seen), len(M["steps"]), stuck))
    i = hair.index("green")
    ok &= check(len(hair) >= 4 and all(c in ("red", "green", "blue", "pink") for c in hair) and hair[i:i + 3] == ["green", "blue", "pink"][:len(hair[i:i + 3])], "green, blue, pink, her own red", hair)
    ok &= check(len(scrolled) == M["flicks"] and still > 30, "the phone scrolled, then at rest", (len(scrolled), still))
    b.shot("region9-colour")
    for what, side, go in (("walking", 1, "left"), ("walking", -1, "right"), ("jumping", 1, "left"), ("dashing", -1, "right"), ("dashing", 1, "left")):
        b.teleport(X + side * 85, D11)
        wait(2.1)
        b.key(go, True)
        wait(0.1)
        before = st()["step"]
        if what == "jumping":
            b.tap("space")
        if what == "dashing":
            b.tap("d")
        wait(0.9)
        b.key(go, False)
        n = (st()["step"] - before) % len(M["steps"])
        ok &= check((b.state()["x"] - X) * side < 0 and not hit() and 4 <= n <= 22, f"{what} past to the {go}: nothing stops her, their round goes on", (b.state()["x"] - X, hit(), n))
    b.teleport(X + 80, D11)
    wait(0.5)
    b.hold("left", 0.05)
    b.tap("f")
    wait(2.0)
    q = b.eval(f"{S}.loose.all.map(t => t.img.x)")
    ok &= check(len(q) == 1 and q[0] < X and not hit(), "a tangerine goes by them and lies there", q)
    return ok


def scenario_region9__massage(b):
    """The spa's massage (deck 11; the user, 2026-11-22; src/world/spa.js). The masseur works on his guest round and round.
    E at her table: he goes behind it, she goes to the sauna's bench and sits there; Bumbusik lies down, gets her round and,
    the first time, Bumbot's massage gun (6); the guest comes back and lies down, and his round goes on. E at the empty
    table: he comes over, the guest stays lying on hers; no second gun."""
    S = "window.__ship"
    W = f"{S}.world"
    M, G, ST = f"{W}.people.byId.amb_masseur", f"{W}.people.byId.amb_massage_guest", f"{W}.story.spaState"
    gun = f"{S}.save.keeps.filter(k => k === 'keep:cat:massage').length"
    b.open("?reset&play&at=spa")
    wait(0.4)
    tables = b.eval(f"{W}.story.spaTables().map(t => t.x)")
    home = b.eval(f"{W}.story.spaTable().x")
    ok = check(len(tables) == 2, "two massage tables", tables)
    ok &= check(wait_js(b, f"{M}.sprite.anims.currentAnim?.key === 'people-masseur-mf-knead'", 20),
                "he kneads his guest's back, behind her table", b.eval(f"{M}.sprite.anims.currentAnim?.key"))
    ok &= check(b.eval(f"{gun}") == 0, "no massage gun in the gym any more: none yet")
    # At the guest's table.
    b.teleport(home - 30, floor_y(11) - 32)
    wait(0.3)
    b.tap("e")
    ok &= check(wait_js(b, f"{M}.behind && Math.abs({M}.x - {home}) < 1 && {G}.sprite.anims.currentAnim?.key === 'people-massage_guest-sit'", 20),
                "E: he stands behind her table, she sits on the sauna's bench", (b.eval(f"{M}.x"), b.eval(f"{G}.x")))
    bench = b.eval(f"(o => [o.x, o.y])(window.__ship.worldLayer.list.find(o => /^sauna-bench/.test(o.frame?.name ?? '')))")
    ok &= check(bench == [b.eval(f"{G}.x"), D11] and b.eval(f"{G}.sprite.y") == D11, "in the middle of the first bench, her feet on the floor", (bench, b.eval(f"[{G}.x, {G}.sprite.y]")))
    b.shot("region9-massage-sauna")
    ok &= check(wait_js(b, f"{gun} === 1", 90), "her massage, and his massage gun tossed to her", b.eval(f"{S}.save.keeps"))
    ok &= check(wait_js(b, f"!{ST}.busy", 40) and abs(b.eval(f"{G}.x") - home) < 1
                and b.eval(f"{G}.sprite.frame.name === {G}.meta.anims.up[0]"),
                "the guest back on her table, lying", (b.eval(f"{G}.x"), b.eval(f"{ST}.busy")))
    # At the empty table.
    other = [x for x in tables if abs(x - home) > 1][0]
    b.teleport(other - 20, floor_y(11) - 32)
    wait(0.3)
    b.tap("e")
    ok &= check(wait_js(b, f"{M}.behind && Math.abs({M}.x - {other}) < 1", 20), "E at the empty table: he comes behind it",
                b.eval(f"{M}.x"))
    ok &= check(abs(b.eval(f"{G}.x") - home) < 1, "the guest stays lying on hers", b.eval(f"{G}.x"))
    b.shot("region9-massage-other")
    ok &= check(wait_js(b, f"!{ST}.busy", 90) and abs(b.eval(f"{M}.x") - home) < 1, "done: he goes back to her table",
                b.eval(f"{M}.x"))
    ok &= check(b.eval(f"{gun}") == 1, "no second gun")
    return ok


def scenario_region9__officer(b):
    """Deck 9's officer measuring the officers' corridor (part 11's deck 9, item 7, the user, 2026-12-12; src/world/officer.js):
    her round (walk, turn to the door, bend, the tab on the frame, 3 m backed out bent over the tape, read, the end reeled
    back, straightened, on); the end flying back: at her front the spin (9a), at her back the shove (9e), a hop clears it;
    run into, she bounces her (10f); her dash with the tape out: she lets go; walking: she turns to look; a load near: out of
    her way; a tangerine thrown at her: measured, her out of the way meanwhile, and left where it lies; her walk smooth."""
    S = "window.__ship"
    W = f"{S}.world"
    K = f"{W}.movers.find(m => m.def?.id === 'haz_officer_9')"
    D9 = floor_y(9)
    st = lambda: b.eval(f"{K}.state()")
    door = round(exact_x(56.25))
    # (Held reading at the first door's measure, facing forward, 3 m out from it, `ms` before the let-go: the end then flies
    # from the tab on the door's aft frame back aft to her case.)
    def reading(ms=600):
        b.eval(f"(q => {{ const p = q.people[0]; q.leg = 0; q.stop = 0; q.phase = 'read'; q.k = 1200 - {ms}; q.hook = {door} + 30;"
               f" q.start = {door} + 48; p.x = {door} + 48 + 150; p.dir = -1; q.lookUntil = 0; q.criedUntil = 0; q.fruit = null; }})({K})")
    b.open("?reset&play&at=officer9&cards=all")
    wait(0.6)
    ok = check(js(b, f"(q => !!q && q.def.x0 === {round(exact_x(54))} && q.def.x1 === {round(exact_x(70))})({K})"),
               "her line: 54 to 70 m", js(b, f"(q => q && [q.def.x0, q.def.x1])({K})"))
    # Her round, she standing forward of it.
    seen, end = [], now() + 16
    while now() < end:
        k = st()
        if not seen or seen[-1] != k["phase"]:
            seen.append(k["phase"])
        if "rise" in seen and seen[-1] == "walk":
            break
        wait(0.1)
    want = ["walk", "turn", "bend", "hook", "back", "read", "reel", "rise", "turn", "walk"]
    ok &= check(seen[:len(want)] == want, "her round: to the door, the bend, the hook, backed out, read, the reel, up and on", seen)
    k = st()
    ok &= check(abs(k["x"] - (door + 48 + 150)) <= 6, "3 m backed out from the door's aft frame", k["x"] - (door + 48))
    # The end flying back: head-on (she faces it, west) the spin; at her back the shove; a hop over it, nothing.
    for face, want_id in (("left", "9a"), ("right", "9e")):
        b.wait_for(f"{S}.mode === 'play'", timeout=15)
        wait(2.5)
        b.teleport(door + 110, D9)
        b.tap(face, 0.03)
        wait(0.3)
        b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
        reading()
        hit, end = None, now() + 3
        while now() < end and not hit:
            wait(1 / 30)
            hit = js(b, f"{S}.lastMishap?.id ?? null")
        ok &= check(hit == want_id, f"its end at her {'front' if face == 'left' else 'back'}: {want_id}", hit)
    b.wait_for(f"{S}.mode === 'play'", timeout=15)
    wait(2.5)
    b.teleport(door + 110, D9)
    wait(0.3)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
    # (Her jump taken 0.15 s before the let-go: the end is under her 0.2 s after it, her feet then 50 px up.)
    reading(ms=150)
    b.key("space", True)
    wait(0.25)
    b.key("space", False)
    b.wait_for(f"{K}.state().phase === 'rise'", timeout=3)
    wait(0.6)
    ok &= check(not b.eval(f"{S}.lastMishap"), "a hop clears the end", b.eval(f"{S}.lastMishap?.id"))
    # Run into her: she bounces her (10f).
    b.wait_for(f"{S}.mode === 'play'", timeout=15)
    wait(2.5)
    b.eval(f"(q => {{ const p = q.people[0]; q.phase = 'turn'; q.k = -1e9; q.turnTo = 1; p.x = {round(exact_x(62))}; p.dir = 1; }})({K})")
    b.teleport(round(exact_x(62)) + 90, D9)
    wait(0.4)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
    b.key("left", True)
    hit, end = None, now() + 3
    while now() < end and not hit:
        wait(1 / 30)
        hit = js(b, f"{S}.lastMishap?.id ?? null")
    b.key("left", False)
    ok &= check(hit == "10f", "run into her: she bounces her (10f)", hit)
    # Her dash with the tape out: she lets go; walking, she turns to look.
    b.wait_for(f"{S}.mode === 'play'", timeout=15)
    wait(2.5)
    b.eval(f"{S}.save.verbs.push('dash'); {S}.save.tangerines = 5; {S}.lastMishap = null; {S}.safeUntil = 0")
    reading(ms=100000)
    b.teleport(door + 48 + 150 + 80, D9)
    wait(0.3)
    b.key("left", True)
    hold_until(b, "left", lambda q: q["x"] < door + 48 + 150 + 45, timeout=2)
    b.tap("d")
    phases = set()
    for _ in range(12):
        wait(0.05)
        phases.add(st()["phase"])
    b.key("left", False)
    ok &= check("reel" in phases or "rise" in phases, "her dash with the tape out: she lets go", phases)
    # A load near: out of her way.
    b.wait_for(f"{S}.mode === 'play'", timeout=15)
    wait(1.0)
    b.eval(f"(q => {{ const p = q.people[0]; q.phase = 'turn'; q.k = -1e9; q.turnTo = 1; p.x = {round(exact_x(62))}; p.dir = 1; }})({K})")
    b.teleport(round(exact_x(62)) + 40, D9)
    b.eval(f"{W}.carryBox.take('lunch')")
    wait(0.3)
    k = st()
    ok &= check(k["aside"] and not k["blocking"], "a load near: out of her way", (k["aside"], k["blocking"]))
    b.eval(f"{W}.carryBox.drop()")
    # Her walk: smooth, never a step back (the user: "between each step she weirdly glitches").
    b.eval(f"(q => {{ const p = q.people[0]; q.leg = 0; q.stop = 0; q.phase = 'walk'; q.k = 0; q.fruit = null; q.forFruit = false; p.x = {round(exact_x(54.2))}; p.dir = 1; }})({K})")
    b.teleport(round(exact_x(51)), D9)
    xs = []
    for _ in range(40):
        wait(1 / 60)
        xs.append(b.eval(f"{K}.people[0].x"))
    d = [round(xs[i + 1] - xs[i], 2) for i in range(len(xs) - 1)]
    ok &= check(all(0 < v < 1.5 for v in d), "her walk: forward every frame, smoothly (0.8 px a frame)", sorted(set(d)))
    # A tangerine thrown at her: she measures it, out of Bumbusik's way meanwhile, and leaves it lying.
    b.eval(f"(q => {{ const p = q.people[0]; q.leg = 0; q.stop = 1; q.phase = 'walk'; q.k = 0; q.fruit = null; q.forFruit = false; p.x = {round(exact_x(58.5))}; p.dir = 1; }})({K})")
    b.teleport(round(exact_x(61.5)), D9)
    b.tap("left", 0.03)
    wait(0.2)
    b.eval(f"{S}.save.tangerines = 5")
    b.tap("f")
    seen, aside, end = [], False, now() + 10
    while now() < end:
        k = st()
        if not seen or seen[-1] != k["phase"]:
            seen.append(k["phase"])
        if k["phase"] == "fRead":
            aside = aside or (k["aside"] and not k["blocking"])
        if "fRead" in seen and k["phase"] in ("walk", "turn") and not b.eval(f"{K}.forFruit"):
            break
        wait(0.1)
    left = b.eval(f"{S}.loose.all.some(t => t.measured && t.resting && t.img.active)")
    ok &= check("fBend" in seen and "fRead" in seen and aside and left,
                "a tangerine thrown at her: she measures it, out of her way meanwhile, and it lies there after", (seen, aside, left))
    return ok


def scenario_region9__p(b):
    """Deck 9's officers' corridor, item 8, P (the user, 2026-12-12; src/world/waltz.js, src/world/planes.js): the robot gone;
    the waltzing couple gliding and turning, their kneeling dip at each end held 1.5 s; standing they are too tall to hop,
    in the dip, and going down into it and coming up, they are passed (a sweep of take-offs, none hit: the user,
    2026-12-13); run or jumped into, she goes round them with their turn and sits dizzy (45), they dance on; her dash passes,
    they miss a step; a tangerine thrown at them waist high is shared (three bites, out of her way meanwhile), a lob over
    their heads too, a throw under their waists bounces off them and lies on her side; one on the floor stays;
    a load near, out of her way. The cadets throwing in turns; a plane at her head tangles in her hair (44), lower she sits
    (10f); crawling she is under a high one; in her dash one met head on goes back,
    one met from behind flies on, they stay in their doors; the atrium's open door hides the card reader behind it."""
    S = "window.__ship"
    W = f"{S}.world"
    WZ = f"{W}.movers.find(m => m.def?.id === 'haz_waltz_9')"
    PL = f"{W}.movers.find(m => m.def?.id === 'haz_planes_9')"
    D9 = floor_y(9)
    ws = lambda: b.eval(f"{WZ}.state()")
    ps = lambda: b.eval(f"{PL}.state()")

    def fresh():
        b.wait_for(f"{S}.mode === 'play'", timeout=20)
        wait(2.2)
        b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0; {S}.save.tangerines = 9")

    def couple(phase, x, k=0):
        b.eval(f"(q => {{ const p = q.people[0]; q.phase = '{phase}'; q.k = {k}; q.walked = 0; q.dir = 1; p.x = {x}; q.criedUntil = 0; q.bouncedAt = 0; q.graceUntil = 0; }})({WZ})")

    def run_to(x):
        """Running left (the key held: `hold_until` lets go of it) until she is at `x`."""
        b.key("left", True)
        end = now() + 4
        while now() < end and js(b, f"{S}.player.x") > x:
            wait(1 / 60)

    def hit_within(sec):
        hit, end = None, now() + sec
        while now() < end and not hit:
            wait(1 / 60)
            hit = js(b, f"{S}.lastMishap?.id ?? null")
        return hit

    b.open("?reset&play&at=waltz9&cards=all")
    wait(0.6)
    ok = check(js(b, f"!{W}.movers.find(m => m.def?.id === 'haz_robot_9')"), "deck 9's robot is gone", "")
    # Their round: glide, the dip at the aft end (down, held 1.5 s, up), back the other way.
    couple("glide", round(exact_x(39)))
    seen, end = [], now() + 12
    while now() < end:
        k = ws()
        if not seen or seen[-1] != k["phase"]:
            seen.append(k["phase"])
        if "up" in seen and k["phase"] == "glide":
            break
        wait(0.05)
    ok &= check(seen[:5] == ["glide", "down", "held", "up", "glide"] and ws()["dir"] == -1,
                "their round: the glide, the dip at the end (down, held, up), and back the other way", (seen, ws()["dir"]))
    # Run into them gliding: their round with her (45), and they dance on.
    mid = round(exact_x(37))
    couple("glide", mid)
    b.teleport(mid + 80, D9)
    wait(0.3)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
    b.key("left", True)
    hit = hit_within(3)
    b.key("left", False)
    rounds = set()
    for _ in range(50):
        wait(0.1)
        r = ws()["round"]
        rounds.add(r and r["stage"])
    ok &= check(hit == "45" and {"round", "out", "dazed"} <= rounds and ws()["phase"] == "glide",
                "run into them: round them with their turn, out and sat dizzy (45); they dance on", (hit, rounds, ws()["phase"]))
    # Standing they are too tall to hop: a jump at them from 60 px meets them.
    fresh()
    couple("glide", mid)
    b.eval(f"{WZ}.def.v = 0")
    b.teleport(mid + 110, D9)
    wait(0.3)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
    run_to(mid + 60)
    b.key("space", True)
    hit = hit_within(1.2)
    b.key("space", False)
    b.key("left", False)
    ok &= check(hit == "45", "standing, a hop over them meets them (45)", hit)
    # The dip hopped: a sweep of take-offs over it, held still in its dip.
    clear, tried = [], []
    for d in range(40, 112, 8):
        fresh()
        couple("held", mid, k=-1e9)
        b.teleport(mid + d + 70, D9)
        wait(0.25)
        b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
        run_to(mid + d)
        b.key("space", True)
        hit = hit_within(1.3)
        b.key("space", False)
        b.key("left", False)
        tried.append(d)
        if not hit:
            clear.append(d)
    ok &= check(clear == tried, "in the dip they are passed: no take-off (px from their middle) meets them", (clear, tried))
    # Coming up out of the dip (held at its middle frame, the fourth of eight), a hop passes too.
    passed = []
    for d in (48, 80):
        fresh()
        couple("up", mid)
        b.eval(f"(q => {{ const st = q.step.bind(q); q.step = (p, ms) => {{ q.k = 400; return st(p, 0); }}; }})({WZ})")
        b.teleport(mid + d + 70, D9)
        wait(0.25)
        b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
        run_to(mid + d)
        b.key("space", True)
        passed.append(not hit_within(1.3))
        b.key("space", False)
        b.key("left", False)
    ok &= check(all(passed), "coming up out of the dip they are passed too", passed)
    # And walked through, in the dip and from its first frame going down: out of her way, washed as such.
    fresh()
    couple("held", mid, k=-1e9)
    b.teleport(mid + 60, D9)
    wait(0.25)
    run_to(mid - 60)
    b.key("left", False)
    walked = js(b, f"{S}.player.x") <= mid - 50 and not js(b, f"{S}.lastMishap")
    couple("down", mid)
    wait(1 / 30)
    k = ws()
    ok &= check(walked and k["phase"] == "down" and not k["blocking"],
                "in the dip they are walked through; from its first frame out of her way", (walked, k["phase"], k["blocking"]))
    b.eval(f"{WZ}.def.v = 0.5")
    # Her dash through them: passed, they miss a step. (A page of its own: what the sweep left is not this case's.)
    b.open("?reset&play&at=waltz9&cards=all")
    wait(0.6)
    b.eval(f"{S}.save.tangerines = 9")
    couple("glide", mid)
    b.eval(f"{S}.save.verbs.push('dash')")
    b.teleport(mid + 90, D9)
    wait(0.3)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
    run_to(mid + 50)
    b.key("d", True)
    wait(1 / 60)
    b.key("d", False)
    phases = set()
    for _ in range(6):
        wait(0.05)
        phases.add(ws()["phase"])
    b.key("left", False)
    for _ in range(14):
        wait(0.05)
        phases.add(ws()["phase"])
    ok &= check("miss" in phases and not js(b, f"{S}.lastMishap"), "her dash passes them; they miss a step",
                (phases, js(b, f"{S}.lastMishap"), js(b, f"(s => [Math.round(s.player.x - {mid}), s.mode, s.save.tangerines, s.lungeUntil, Math.round(s.time.now), s.save.verbs.includes('dash')])({S})")))
    # A tangerine thrown at them waist high: caught and shared, three bites, out of her way meanwhile.
    fresh()
    couple("glide", mid)
    b.eval(f"{WZ}.def.v = 0")
    b.teleport(mid + 70, D9)
    b.tap("left", 0.03)
    wait(0.3)
    b.tap("f")
    seen, aside, bites, end = [], False, set(), now() + 8
    while now() < end:
        k = ws()
        if k["phase"] == "eat":
            aside = aside or (k["aside"] and not k["blocking"])
            bites.add(k["bite"] if k["fruitVisible"] else "gone")
        if not seen or seen[-1] != k["phase"]:
            seen.append(k["phase"])
        if "eat" in seen and k["phase"] == "glide":
            break
        wait(0.05)
    ok &= check("eat" in seen and aside and {"tangerine", "tangerine-bit1", "tangerine-bit2", "gone"} <= bites,
                "a tangerine thrown at them waist high: shared, three bites, out of her way meanwhile", (seen, aside, sorted(bites)))
    # A lob over their heads from 160 px: caught too. A throw from 130 px under their waists: off them, lying on her side.
    for lob, d, label in ((True, 160, "a lob over their heads: caught"), (False, 130, "a throw under their waists: off them, lying on her side")):
        b.open("?reset&play&at=waltz9&cards=all&tangerines=infinite")
        wait(0.5)
        couple("glide", mid)
        b.eval(f"{WZ}.def.v = 0")
        b.teleport(mid + d, D9)
        b.tap("left", 0.03)
        wait(0.3)
        if lob:
            b.key("up", True)
        b.tap("f")
        if lob:
            b.key("up", False)
        res, end = None, now() + 4
        while now() < end and not res:
            wait(1 / 60)
            if ws()["phase"] == "eat":
                res = "caught"
            t = js(b, f"(t => t && t.resting ? [!!t.offThem, Math.round(t.img.x - {mid})] : null)({S}.loose.all[0])")
            if t:
                res = t
        ok &= check(res == "caught" if lob else (isinstance(res, list) and res[0] and 20 <= res[1] <= 50), label, res)
    b.open("?reset&play&at=waltz9&cards=all")
    wait(0.5)
    fresh()
    couple("glide", mid)
    b.eval(f"{WZ}.def.v = 0")
    # One lying on the floor by them stays (the user: "it stays there, and is pickable").
    b.eval(f"{S}.loose.make({{ x: {mid + 26}, y: {D9 - 5} }}, true)")
    wait(1.0)
    left = js(b, f"{S}.loose.all.some(t => t.resting && t.img.active && Math.abs(t.img.x - {mid + 26}) < 8)")
    ok &= check(left and ws()["phase"] != "eat", "one lying on the floor by them stays there", (left, ws()["phase"]))
    b.eval(f"{WZ}.def.v = 0.5")
    # A load near: out of her way.
    couple("glide", mid)
    b.teleport(mid + 40, D9)
    b.eval(f"{W}.carryBox.take('lunch')")
    wait(0.3)
    k = ws()
    ok &= check(k["aside"] and not k["blocking"], "a load near: out of her way", (k["aside"], k["blocking"]))
    b.eval(f"{W}.carryBox.drop()")
    # The cadets: they throw in turns.
    b.open("?reset&play&at=cadets9&cards=all")
    wait(0.5)
    b.eval(f"{S}.safeUntil = 1e12")             # (she stands in their lane: the planes pass her for this check)
    turns, end = [], now() + 30
    while now() < end and len(turns) < 3:
        k = ps()
        if k["phase"] == "throw" and (not turns or turns[-1] != k["turn"]):
            turns.append(k["turn"])
        wait(0.05)
    ok &= check(turns[:3] in ([0, 1, 0], [1, 0, 1]), "the cadets throw in turns", turns)
    b.eval(f"{S}.safeUntil = 0")
    # A plane at her head: tangled in her hair (44); lower: she sits (10f). (Stood in the path of his next plane: near his
    # door it is at her head, near her door low.)
    doors = ps()["doors"]
    for x, want, label in ((doors[0] + 70, "44", "a plane at her head: in her hair (44)"),
                           (doors[1] - 40, "10f", "a plane lower: she sits (10f)")):
        b.open("?reset&play&at=cadets9&cards=all")
        wait(0.6)
        b.eval(f"(q => {{ q.planes.forEach(pl => pl.img.destroy()); q.planes = []; q.phase = 'wait'; q.k = -1e9; q.turn = 0; }})({PL})")
        b.teleport(x, D9)
        b.tap("left" if x > doors[0] + 100 else "left", 0.03)
        wait(0.2)
        b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0; (q => {{ q.k = 1e9; }})({PL})")
        hit = hit_within(5)
        ok &= check(hit == want, label, hit)
    # Crawling she is under a high plane.
    b.open("?reset&play&at=cadets9&cards=all")
    wait(0.6)
    b.eval(f"(q => {{ q.planes.forEach(pl => pl.img.destroy()); q.planes = []; q.phase = 'wait'; q.k = -1e9; q.turn = 0; }})({PL})")
    b.teleport(doors[0] + 70, D9)
    b.key("down", True)
    wait(0.4)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0; (q => {{ q.k = 1e9; }})({PL})")
    hit = hit_within(3.5)
    b.key("down", False)
    ok &= check(not hit, "crawling, she is under a high plane", hit)
    # Her dash (the user, 2026-12-13): they stay in their doors; a plane met head on goes back to its thrower, one met from
    # behind flies on; neither hits her.
    for x, key, back, label in ((doors[1] - 70, "left", True, "a plane met head on in her dash goes back to its thrower"),
                                (doors[0] + 14, "right", False, "one met from behind flies on to the other's door")):
        b.open("?reset&play&at=cadets9&cards=all&tangerines=infinite")
        wait(0.6)
        b.eval(f"(q => {{ q.planes.forEach(pl => pl.img.destroy()); q.planes = []; q.phase = 'wait'; q.k = -1e9; q.turn = 0; }})({PL})")
        b.teleport(x, D9)
        b.tap(key, 0.03)
        wait(0.2)
        homes = [p["x"] for p in ps()["people"]]
        b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0; {PL}.k = 1e9")
        dashed, last, stayed, end = False, None, True, now() + 6
        while now() < end:
            k, her = ps(), b.eval(f"{S}.player.x")
            stayed = stayed and [p["x"] for p in k["people"]] == homes
            if k["planes"]:
                last = k["planes"][0]
                if not dashed and (0 < her - last["x"] < 110 if back else last["x"] - her > 50):
                    b.tap("d", 0.02)
                    dashed = True
            elif dashed:
                break
            wait(0.03)
        hit = b.eval(f"{S}.lastMishap && {S}.lastMishap.id")
        near = last and (last["x"] < doors[0] + 80 if back else last["x"] > doors[1] - 40)
        ok &= check(dashed and last["back"] == back and near and not hit, label, (last, hit))
        ok &= check(stayed, "and they stay in their doors", homes)
    # The atrium's forward glass door: its open leaf hides the card reader on the column behind it (the user, 2026-12-13).
    b.open("?reset&play&at=scooter9&cards=all")
    wait(0.4)
    reader = lambda: js(b, f"(q => [q.open, ...q.behind.map(i => i.visible)])({S}.bulkheads.find(q => q.id === 'part-door-9-82'))")
    shut = reader()
    b.teleport(exact_x(82) - 18, D9)
    b.tap("e")
    wait(0.2)
    ok &= check(shut == [False, True, True] and reader() == [True, False, False], "the open door hides the card reader behind it", (shut, reader()))
    return ok


def scenario_region9__glass(b):
    """Deck 12's tall glass wall (the user, 2026-12-14): by the kids' pool from the lounge's wall to the lobby's, and along the sun
    deck and the court, on our side from outside too; the pool deck's two gulls fly their round over its beam; the two afloat on
    the kids' pool fly up as she swims at them, and are down on the water once she is past, or at rest beside one."""
    from build_ship_map import glass_walls_12
    S = "window.__ship"
    b.open("?reset&play&at=sundeck", start=None)
    wait(0.5)
    ok = check(glass_walls_12() == [(exact_x(57.5) - 8, exact_x(67)), (exact_x(110), exact_x(164))], "the wall's two runs", glass_walls_12())
    b.hold("right", 3.2)
    wait(1.5)
    ys = []
    for _ in range(130):                                   # (a whole round of theirs, 12 s)
        b.advance(0.1, draw=False)
        ys += b.eval(f"{S}.world.foodGulls.gull_pool.birds.map(q => {D12} - q.sprite.y)")
    ok &= check(96 < min(ys) and max(ys) < 130, "the pool's gulls fly just over the wall's beam, 96 px up", [round(min(ys)), round(max(ys))])
    b.open("?reset&play&at=spinnaker&cards=all", start=None)
    wait(0.5)
    b.hold("right", 3)
    b.tap("e")
    wait(1)
    up = f"{S}.world.story.flocks.find(f => f.def.id === 'gull_bow_a').birds.filter(q => q.float).map(q => Math.round({D12} - q.sprite.y))"
    ok &= check(max(b.eval(up)) < 0, "the two afloat sit on the water", b.eval(up))
    seen, over = [], []
    b.key("right", True)
    for _ in range(80):
        b.advance(0.05, draw=False)
        x, mode, h = b.eval(f"{S}.player.x"), b.eval(f"{S}.mode"), b.eval(up)
        seen.append(h)
        # (Her head by a gull's middle in the water: it is up.)
        over += [k for q, k in zip((exact_x(59.6875), exact_x(61.25)), h) if mode == "swim" and abs(q - x) < 14]
    b.key("right", False)
    ok &= check(len(over) > 4 and min(over) > 24, "each is up as she swims under it", over)
    wait(1)
    ok &= check(b.state()["mode"] == "swim" and max(b.eval(up)) < 0, "both down again, she at rest at the pool's end", b.eval(up))
    # The other three: the rim's as she comes out of the lounge, not through its shut door; the mushroom's two as she runs under.
    b.open("?reset&play&at=spinnaker&cards=all", start=None)
    wait(0.5)
    b.hold("right", 3)
    rest = f"{S}.world.story.flocks.find(f => f.def.id === 'gull_bow_a').birds.slice(0, 3).map(q => Math.round({D12} - q.sprite.y))"
    ok &= check(b.eval(rest)[0] < 3, "she at the shut door: the rim's gull stands", b.eval(rest))
    b.tap("e")
    wait(0.4)
    b.hold("right", 0.3)
    ok &= check(b.eval(rest)[0] > 60, "out of the door: it is up over her head", b.eval(rest))
    b.eval(f"{S}.spawnAt({{ x: {exact_x(66.4)}, y: {D12}, route: 'inside' }})")
    wait(1)
    ok &= check(b.eval(rest)[0] < 3, "she is away: it is down again", b.eval(rest))
    b.key("left", True)
    s = hold_until(b, [], lambda s: s["x"] < exact_x(64.75), 4)
    two = b.eval(rest)[1:]
    b.key("left", False)
    ok &= check(min(two) > 80, "under the mushroom: its two gulls are up", two)
    wait(1.5)
    ok &= check(max(b.eval(rest)[1:]) < 63, "and sit on it again, she standing by", b.eval(rest))
    # The outside view (O) from the spa: its door's edge is not on the closed hull; back in play it is as it was.
    doors = f"{S}.bulkheads.filter(q => q.key).map(q => q.wall.alpha)"
    b.eval(f"{S}.spawnAt({{ x: {exact_x(70)}, y: {D11}, route: 'inside' }})")
    wait(1.5)
    before = b.eval(doors)
    b.tap("o")
    wait(0.5)
    ok &= check(max(before) == 1 and max(b.eval(doors)) == 0, "in the outside view no door of the spa's or the bridge's on the hull", [before, b.eval(doors)])
    b.tap("o")
    wait(0.5)
    ok &= check(b.eval(doors) == before, "and back in play they are as they were", b.eval(doors))
    return ok


def scenario_region9__spinnaker(b):
    """The Spinnaker Lounge redecorated (the user, 2026-12-15): its room one picture over the live sea, the old furniture out of it;
    her four songs at the piano in the user's order, round and round, one strike a note; the bandstand's lamps and beams alive while
    she plays, calm else; and every note of each song's tune really in its sound (sent key by key, more than half were lost). The two
    guests on its seats: the lady turns pages and looks up, the old man sips, each on a round of their own; nothing of hers disturbs them."""
    S = "window.__ship"
    L = f"{S}.world.spinnaker"
    b.open("?reset&play&at=spinnaker", start=None)
    wait(0.5)
    x0 = exact_x(44)
    got = js(b, f"""(() => {{ const n = {S}.worldLayer.list, k = n.find(o => o.texture?.key === 'spinnaker-room');
        return [k && [k.x, k.y, k.width, k.height], n.filter(o => o.texture?.key === 'shipart' && o.x > {x0} && o.x < {x0 + 640}
            && o.y > {D12 - 128} && o.y < {D12 + 4}).map(o => o.frame.name.replace(/-(bg|lt|w\\d+)$/, '')).filter(f => !/^(grand-piano|bandstand|door-deck)$/.test(f))]; }})()""")
    ok = check(got == [[x0, D12 - 128, 648, 128], []], "the room is one picture, only the piano and the guitar with its amp of the map's in it", got)
    glass = js(b, "(() => { const c = document.createElement('canvas'), i = window.__ship.textures.get('spinnaker-room').getSourceImage(); c.width = i.width; c.height = i.height;"
                  " const g = c.getContext('2d'); g.drawImage(i, 0, 0); const d = g.getImageData(0, 0, i.width, i.height).data, L = window.__ship.cache.json.get('spinnaker').panes;"
                  " let a = 0, b = 0; for (let y = 0; y < i.height; y++) for (let x = 0; x < i.width; x++) if (!d[(y * i.width + x) * 4 + 3]) (x >= L[0] && x < L[2] && y >= L[1] && y < L[3]) ? a++ : b++; return [a, b]; })()")
    ok &= check(glass[0] > 8000 and glass[1] == 0, "its panes are open to the sea, and nothing else of it", glass)
    rest = js(b, f"{L}.state()")
    ok &= check(rest["level"] == 0, "the lamps calm", rest)
    # The guests: where they sit, and their rounds (their waits are drawn anew: a wait for each clip, not a time).
    who = {i: js(b, f"(p => ({{ x: p.x - {x0}, stand: p.meta.stand, anims: p.meta.anims }}))({S}.world.people.byId.{i})") for i in ("amb_lounge_her", "amb_lounge_him")}
    ok &= check([who[i]["x"] for i in who] == [43, 184], "the lady on the cream armchair, the old man on the navy sofa", [who[i]["x"] for i in who])
    frame = lambda i: js(b, f"(q => [q.frame.name, q.flipX])({S}.world.people.byId.{i}.sprite)")

    def clips(seconds):
        seen = {i: {"still": 0} for i in who}
        end = now() + seconds
        while now() < end:
            wait(0.05)
            for i, w in who.items():
                f, flip = frame(i)
                k = next((c for c, fr in w["anims"].items() if f in fr), "still" if f == w["stand"] else "?") + (" turned" if flip else "")
                seen[i][k] = seen[i].get(k, 0) + 1
        return seen
    got = clips(30)
    ok &= check(set(got["amb_lounge_her"]) == {"still", "page", "look"} and set(got["amb_lounge_him"]) == {"still", "sip"}, "she turns pages and looks up, he sips, and between they are still", got)
    b.teleport(exact_x(48.6), D12)
    b.tap("d")
    got = clips(3)
    ok &= check(all(not k.endswith(("turned", "?")) for q in got.values() for k in q), "her cry beside them does not disturb them", got)
    songs = b.eval("(async () => (await import('/src/sfx.js')).SPINNAKER_SONGS)()", settle=True)
    ok &= check([s["name"] for s in songs] == ["Jingle Bells", "Feliz Navidad", "Outlander", "Завтра"], "four songs, in the user's order", [s["name"] for s in songs])
    b.teleport(exact_x(53.02) - 5, D12)
    wait(0.4)
    heard, shown = [], []
    for k in range(5):
        n0 = js(b, f"[{L}.state().notes, window.__sfx.counts.pianoSong || 0]")
        b.tap("e")
        wait(1.6)
        st = js(b, f"{L}.state()")
        t0 = now()
        while b.state()["mode"] != "play" and now() - t0 < 16:
            wait(0.2)
        n1 = js(b, f"[{L}.state().notes, window.__sfx.counts.pianoSong || 0]")
        heard.append(b.eval(f"{S}.world.story.song.name"))
        shown.append([st["level"] == 1, st["tints"] != rest["tints"], n1[0] - n0[0] == len(songs[k % 4]["tune"]), n1[1] - n0[1]])
    ok &= check(heard == [songs[k % 4]["name"] for k in range(5)], "E: the next song each time, and round again", heard)
    ok &= check(all(q == [True, True, True, 1] for q in shown), "the lamps alive, their colours moving on, a strike for each note, the song one sound", shown)
    wait(1)
    ok &= check(js(b, f"{L}.state().level") == 0, "she is done: the lamps calm again", js(b, f"{L}.state().level"))
    # The tune read back out of each song's own sound: at each note's moment, the strongest pitch of the tune's range.
    import numpy as np
    for i, s in enumerate(songs):
        B = s["beat"]
        raw = b.eval(f"""(async () => {{ const [l] = await window.__sfx.render('pianoSong', [{i}], {sum(q[1] for q in s['tune']) * B + 1:.2f}, 22050);
            const o = Int16Array.from(l, v => Math.max(-1, Math.min(1, v)) * 32767), u = new Uint8Array(o.buffer); let t = '';
            for (let k = 0; k < u.length; k += 8192) t += String.fromCharCode(...u.subarray(k, k + 8192)); return btoa(t); }})()""", settle=True)
        x, at, bad = np.frombuffer(base64.b64decode(raw), dtype=np.int16).astype(float), 0, []
        for m, beats in s["tune"]:
            a, n = int((at * B + 0.025) * 22050), int(22050 * min(0.16, beats * B * 0.85))
            f, hz = np.abs(np.fft.rfft(x[a:a + n] * np.hanning(n), 32768)), np.fft.rfftfreq(32768, 1 / 22050)
            power = {k: f[np.abs(hz / (440 * 2 ** ((k - 69) / 12)) - 1) < 0.018].max() for k in range(60, 90)}
            if max(power, key=power.get) != m:
                bad.append((at, m, max(power, key=power.get)))
            at += beats
        ok &= check(not bad, f"{s['name']}: all {len(s['tune'])} notes of its tune sound", bad)
    ok &= check(not b.errors, "no errors", b.errors[:3])
    return ok


def scenario_region9__pick(b):
    """His guitar pick (§4 2.1, thing 16; deck 12, the Spinnaker Lounge): not on the amp before the table scene; after it,
    on the amp on the bandstand, resting on its wide edge (the user's), and E takes it, a thing of his. The lounge as it is since
    2026-12-15: the guitar and its amp by the piano, 2 px down, the piano 1 px down, its keys' end 8 px in front of where she plays."""
    S = "window.__ship"
    item = f"{S}.world.things.find(t => t.id === 'keep_pick')"
    pieces = ("JSON.stringify((() => { const out = {}; const walk = l => { for (const o of l) { if (o.list) walk(o.list);"
              " const f = o.frame?.name; if (typeof f === 'string' && /^(bandstand-lt|grand-piano-lt)$/.test(f)"
              " && o.visible && Math.abs(o.y - %d) < 30) { const r = o.getBounds(); out[f] = [Math.round(r.x), Math.round(r.bottom)]; } } };"
              f" walk({S}.children.list); return out; }})())") % D12
    b.open("?reset&play&at=deck12")
    wait(0.4)
    ok = check(not b.eval(f"!!({item}?.pick?.visible)"), "before the table scene: no pick on the amp")
    got = json.loads(b.eval(pieces))
    want = {"bandstand-lt": [2964, D12 + 2], "grand-piano-lt": [exact_x(53.02) + 8, D12 + 1]}
    ok &= check(all(got.get(k) == v for k, v in want.items()), "the guitar by the piano and the piano where the user has them",
                got)
    b.open("?reset&play&at=deck12&did=table")
    wait(0.4)
    pick = b.eval(f"[{item}.pick.visible, {item}.pick.x, {item}.pick.y]")
    ok &= check(pick == [True, exact_x(51.8333), D12 - 16], "after it: on the amp's top, point up", pick)
    b.close_up("pick-amp", 2977, D12 - 24, 120, 60, 5)
    b.teleport(exact_x(51.8333), D12)
    wait(0.3)
    b.tap("e")
    wait(0.4)
    ok &= check("keep:him:pick" in b.eval(f"{S}.save.keeps"), "E takes it, his", b.eval(f"{S}.save.keeps"))
    return ok


def enter_region10(b):
    """A save at region 10's door: region 9 done (the wedding, the bridge's beat, the alarm), she
    stands on the bridge by the hatch's ladder."""
    enter_region9(b)
    b.eval("(P => { ['wedding', 'ceremony', 'bb6', 'alarm'].forEach(f => P.setFlag(f)); })(window.__ship.progress)")
    wait(1.2)
    b.eval("window.__ship.world.refresh(); window.__ship.lockedUntil = 0; window.__ship.alert.setVisible(false)")
    b.teleport(b.eval("window.__ship.world.gates[0].x") + 40, D10)
    wait(0.4)


def out_of_the_hatch(b):
    """Up the bridge's hatch onto the balcony forward of the spa, and the sunset's scene watched
    to its end."""
    b.teleport(b.eval("window.__ship.world.gates[0].x"), D10)
    b.hold("up", 3.4)
    b.hold("left", 0.3)
    if b.state()["y"] != D11:
        return False
    return wait_flag(b, "sunset", 30)


def open_parasol(b):
    """A jump, and jump pressed again in the air as she starts to come down and held: the parasol
    opens and stays open while it is held (the user, 2026-11-19: a jump from the floor held on does
    not open it). The caller lets go of space."""
    b.tap("space", 0.1)
    wait_js(b, "window.__ship.player.body.velocity.y > 0", 2)
    b.key("space", True)


def glide_to_the_bow(b):
    """From the balcony forward of the spa: over its front rail and down under the parasol to the
    mooring deck, the two gulls kept out of her way (`finale` flies into one)."""
    F = b.eval("window.__ship.world.data.finale")
    b.eval("(c => { c.parked = true; c.birds.forEach(g => { g.x = 0; }); })(window.__ship.world.story.crossers)")
    hold_until(b, "left", lambda s: s["x"] < F["balcony"]["x0"] + 10, 5)
    b.key("left", True)
    open_parasol(b)              # over the rail, and jump again in the air: the parasol
    hold_until(b, [], lambda s: s["x"] < exact_x(12) or s["mode"] != "play", 16)
    b.key("left", False)
    hold_until(b, [], lambda s: s["mode"] != "play" or (s["y"] >= D7 - 34 and b.eval("window.__ship.grounded")), 16)
    b.key("space", False)
    wait(0.4)
    return b.state()


def catch_him(b):
    """On the mooring deck: up to a few metres from Bumbot, and then still, until he is in her arms."""
    cat = "window.__ship.world.story.tipCat"
    hold_until(b, "left", lambda s: s["x"] - b.eval(f"{cat}.x") < 4.5 * 48, 8)
    return wait_flag(b, "catch", 30)


def home_with_him(b):
    """The end of the way home: along deck 8 to cabin 8206, in, the scene, the win screen and a
    key; true once the day after has come."""
    H = b.eval("window.__ship.world.data.finale.home")
    b.teleport(exact_x(52), D8)
    wait(0.5)
    hold_until(b, "left", lambda s: s["x"] < H["x0"] + 59 + 3, 10)
    wait(0.3)
    b.tap("e")
    if not wait_js(b, "!!window.__ship.world.story.winItems", 25):
        return False
    wait(2.8)
    b.shot("finale-win")
    b.tap("e")
    return wait_flag(b, "home", 8)


def scenario_finale__vase(b):
    """The wedding bouquet in its vase on cabin 8206's desk (the user, 2026-12-17): there as she comes home with Bumbot and after, only if she caught it; seen, before the room's picture."""
    W, ok = "window.__ship.world", True
    vase = lambda: b.eval(f"(t => [t.img.visible, t.img.depth > window.__ship.worldLayer.list.find(i => i.texture?.key === 'cabin-8206').depth])({W}.things.find(t => t.id === 'prop_bouquet_vase'))")
    for did, there in (("bouquet", False), ("catch", False), ("catch,bouquet", True), ("catch,home,bouquet", True)):
        b.open(f"?reset&play&at=cabin&did={did}", start=None)
        wait(1.0)
        ok &= check(vase() == [there, True], f"the vase, {did}: {'there' if there else 'not there'}", vase())
    return ok


def scenario_finale(b):
    """Region 10 and the end (docs/build-plan.md, step 10): out of the hatch and the sunset; a
    glide into a gull and a jump past the tip, each back to the balcony; a glide made; Bumbot backs
    off, darts past her, and comes when she stands still; the catch; the way home with him in her
    arms (the mooring deck's door, the fort gone, nothing that scares, no hands for anything); the
    cabin, the win screen, the day after."""
    W = "window.__ship.world"
    S = f"{W}.story"
    ok = True
    enter_region10(b)
    F = b.eval(f"{W}.data.finale")
    B, Mo, H = F["balcony"], F["mooring"], F["home"]
    ok &= check(b.eval("window.__ship.dusk") == 0 and not b.eval(f"{S}.tipCat.visible"), "midday on the bridge; nobody at the tip of the bow yet")
    # Out of the hatch: the sky turns, the camera goes to the tip and back.
    b.teleport(b.eval(f"{W}.gates[0].x"), D10)
    b.hold("up", 3.4)
    b.hold("left", 0.3)
    s = b.state()
    ok &= check(s["y"] == D11 and 10 in save_list(b, "regions"), "up the hatch's ladder to the balcony forward of the spa", s)
    ok &= check(wait_js(b, "window.__ship.mode === 'scripted'", 3), "the sunset's scene begins", b.state())
    wait(6.0)
    b.shot("finale-sunset")
    ok &= check(b.eval("window.__ship.dusk") > 0.9, "the sky has turned", b.eval("window.__ship.dusk"))
    ok &= check(abs(b.eval("window.__ship.cameras.main.midPoint.y") - D7) < 80, "the camera is down at the tip of the bow")
    ok &= check(wait_flag(b, "sunset", 20), "and comes back to her", flags(b))
    wait(0.1)
    ok &= check(cam_level(b) == 41.5, "at once at its level over the floor", cam_level(b))
    ok &= check(b.state()["mode"] == "play" and b.eval(f"{S}.tipCat.visible") and abs(b.eval(f"{S}.tipCat.x") - Mo["catX"]) < 3,
                "Bumbot sits at the tip", b.eval(f"[{S}.tipCat.x, {S}.tipCat.visible]"))
    ok &= check(b.eval(f"{S}.crossers.birds.every(g => g.sprite.visible)"), "two gulls cross the air under the balcony")
    b.eval("window.__ship.lockedUntil = 0")

    def fresh_lull():
        wait_js(b, f"({W}.scene.time.now / 1000) % {F['gust']['every']} < 0.4", 6)

    # The wind: in the air, a gust carries her aft. (From a blow's start: waiting for "blow" alone could catch its end.)
    wait_js(b, f"{S}.finaleWind.phase({W}.scene.time.now) === 'tell'", 6)
    wait_js(b, f"{S}.finaleWind.phase({W}.scene.time.now) === 'blow'", 2)
    b.eval("window.__ship.player.body.velocity.y = -330")
    x0 = b.state()["x"]
    wait(0.45)
    ok &= check(b.state()["x"] > x0 + 12, "a gust carries her aft in the air", (x0, b.state()["x"]))
    wait(1.2)
    pocket = b.state()["tangerines"]
    b.eval("window.__ship.save.tangerines = 0; window.__ship.refreshHud()")   # (with one on her the gull takes it instead: 1.2a)
    # A glide into a gull: "Swooped", and back on the balcony.
    b.eval(f"(c => {{ c.parked = true; c.birds[1].x = 0; window.__iv = setInterval(() => {{ c.birds[0].x = window.__ship.player.x; }}, 16); }})({S}.crossers)")
    fresh_lull()
    hold_until(b, "left", lambda s: s["x"] < B["x0"] + 10, 5)
    b.key("left", True)
    open_parasol(b)
    s = hold_until(b, [], lambda s: s["mode"] != "play", 9)
    b.key("left", False)
    b.key("space", False)
    gag = "window.__ship.children.list.some(o => o.texture?.key === 'gags' && o.visible)"
    ok &= check(s["mode"] == "scripted" and alert(b) == "Whoa-whoa-whoa!" and s["y"] > D11 + 100 and b.eval(gag),
                "flown into a gull: the parasol blown inside out, she drops kicking (gag 22)", (s, alert(b)))
    wait(0.5)
    b.shot("finale-gull")
    b.eval(f"window.__ship.save.tangerines = {pocket}; window.__ship.refreshHud()")
    b.eval(f"(c => {{ clearInterval(window.__iv); c.birds[0].x = 0; }})({S}.crossers)")
    wait_js(b, "window.__ship.mode === 'play'", 6)
    wait(0.4)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["y"] == D11 and abs(s["x"] - B["backX"]) < 4, "and she is back on the balcony", s)
    # Over the rail at the tip: the sea; back on the balcony too.
    b.teleport(Mo["x0"] + 60, D7)
    wait(0.4)
    b.key("left", True)
    for _ in range(8):
        b.tap("space", 0.25)
        wait(0.35)
        if b.state()["mode"] != "play":
            break
    b.key("left", False)
    s = hold_until(b, [], lambda s: s["mode"] != "play", 6)
    ok &= check(s["mode"] == "scripted" and s["x"] < exact_x(0.5), "past the tip: overboard", s)
    wait(4.5)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["y"] == D11 and abs(s["x"] - B["backX"]) < 4, "and back on the balcony", s)
    # (That jump at the tip sent Bumbot off already: back to his place, as if she had not been.)
    b.eval(f"(st => {{ st.tip.spooks = 0; st.tipCat.x = {Mo['catX']}; st.tipCat.setFlipX(true); }})({S})")
    # The glide made.
    fresh_lull()
    s = glide_to_the_bow(b)
    ok &= check(s["mode"] == "play" and s["y"] == D7 and s["x"] < Mo["wallX"], "the parasol carries her down to the mooring deck", s)
    b.shot("finale-landed")
    ok &= check("catch" not in flags(b), "Bumbot is not hers yet")
    # Coming at him, he backs off; cornered at the tip, he darts past her.
    cat = lambda: b.eval(f"Math.round({S}.tipCat.x)")
    hold_until(b, "left", lambda s: b.eval(f"{S}.tip.spooks") >= 1, 12)
    wait(0.6)
    ok &= check(b.eval(f"{S}.tip.spooks") >= 1 and cat() < Mo["catX"] - 20, "she comes at him: he backs off along the deck", (cat(), b.state()))
    hold_until(b, "left", lambda s: cat() > s["x"], 8)
    wait(1.2)
    s = b.state()
    ok &= check(cat() > s["x"] + 100, "cornered at the tip, he darts past her", (cat(), s))
    ok &= check(not alert(b), "and nothing says how he is caught: hers to find out", alert(b))
    b.shot("finale-dart")
    b.eval("window.__ship.lockedUntil = 0")
    # Standing still: he comes; three seconds of it and the catch.
    b.hold("right", 0.25)
    c0 = cat()
    wait(2.2)
    ok &= check(cat() < c0 - 15 and "catch" not in flags(b), "she stands still: he comes, a few steps at a time", (c0, cat()))
    ok &= check(wait_js(b, "window.__ship.mode === 'scripted'", 4), "three seconds of it: the catch's scene")
    wait(2.0)
    b.shot("finale-arms")
    ok &= check(wait_js(b, "window.__ship.holding", 12), "he jumps into her arms")
    b.shot("finale-catch")
    ok &= check(wait_flag(b, "catch", 12), "the catch", flags(b))
    wait(1.6)
    ok &= check(b.state()["mode"] == "play" and b.eval("window.__ship.player.texture.key") == "her-cat", "she stands with Bumbot in her arms", b.state())
    ok &= check(not b.eval(f"{S}.tipCat.visible") and not b.eval(f"{S}.crossers.birds[0].sprite.visible"), "nobody at the tip, no gulls in the air")
    ok &= check(not alert(b), "and nothing says where to", alert(b))
    b.shot("finale-held")
    # With him in her arms the tip's rail is a wall to the sky: hops at it leave her on the deck (the user, 2026-12-03).
    b.teleport(Mo["x0"] + 60, D7)
    b.key("left", True)
    for _ in range(8):
        b.tap("space", 0.25)
        wait(0.35)
    b.key("left", False)
    wait(1.0)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["y"] == D7 and s["x"] >= Mo["railX"] and b.eval("window.__ship.holding"),
                "with him in her arms she cannot hop over the tip's rail", (s, Mo["railX"]))
    # The way home: the mooring deck's door, the kids' club with its fort put away; nothing scares.
    b.eval("window.__ship.lockedUntil = 0")
    s = hold_until(b, "right", lambda s: s["x"] > exact_x(27), 16)
    ok &= check(s["x"] > exact_x(27) and s["y"] == D7, "through the mooring deck's door into deck 7", s)
    s = hold_until(b, "right", lambda s: s["x"] > exact_x(35), 10)
    ok &= check(s["x"] > exact_x(35), "the pillow fort is put away: she walks through where it was", s)
    b.shot("finale-kids")
    v = b.eval("window.__ship.player.body.velocity.x")
    b.key("right", True)
    wait(0.5)
    v = b.eval("window.__ship.player.body.velocity.x")
    b.tap("d")
    wait(0.2)
    ok &= check(90 < v < 125 and not b.state()["lunging"], "a calm walk with him, and no lunge", (v, b.state()))
    b.key("right", False)
    b.hold("down", 0.4)
    ok &= check(not b.eval("window.__ship.crawling"), "no crawling with him in her arms")
    b.eval("window.__ship.scareContact(window.__ship.player.x + 10, 'cart')")
    wait(0.3)
    ok &= check(b.state()["mode"] == "play", "nothing scares her on the way home", b.state())
    # Deck 7's forward lobby: not down its stairs with him (the user, 2026-12-03), up them as ever.
    (fx, fy), _ = flight_feet("stairs-forward-7-8")
    b.teleport(fx, fy)
    b.hold("down", 0.8)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["y"] == D7, "with him in her arms she does not go down the forward stairs from deck 7", s)
    b.hold("up", 0.5)
    ok &= check(b.state()["mode"] == "stairs" or b.state()["y"] < D7, "and up them she does", b.state())
    # The forward lobbies closed aft of the stairs while she holds him (the user, 2026-12-03): deck 7's wedding guests at
    # the lift, deck 8's art auction (its card lights), deck 8's stairs up refused; her way forward on deck 8 open.
    lift = lambda: b.eval("!!window.__ship.liftAt(window.__ship.player.x, window.__ship.player.y)")
    b.teleport(exact_x(78.4), D7)
    s = hold_until(b, "right", lambda s: s["x"] > exact_x(80.5), 2.5)
    ok &= check(s["x"] < exact_x(79.71) and not lift(), "deck 7: the wedding guests' wall stops her short of the lift", s)
    ok &= check(all(person(b, p) and person(b, p)["on"] for p in ("eve_wed_a", "eve_wed_b", "eve_wed_c", "eve_wed_d"))
                and not any(person(b, p)["on"] for p in ("amb_cer_a", "amb_cer_b", "amb_cer_c", "amb_cer_d")),
                "the four wedding guests wait at the lift, away from the Chapel")
    b.tap("e")
    wait(0.4)
    ok &= check(b.state()["mode"] == "play", "  and E there calls no lift", b.state())
    b.teleport(exact_x(75.4), D8)
    b.hold("up", 0.8)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["y"] == D8, "deck 8: not up the stairs, the gala portraits on them", s)
    b.eval("window.__ship.lockedUntil = 0")
    s = hold_until(b, "right", lambda s: s["x"] > exact_x(80.5), 3)
    lb = b.eval("window.__ship.lastBlocked")
    ok &= check(s["x"] < exact_x(78.45) and not lift() and lb and "AUCTION" in lb["text"],
                "deck 8: the auction's rope stops her short of the lift, its card lit", (s, lb))
    # (Deck 8's one-way door into her corridor, propped open for good as she came out of the shaft in play: the region
    # helpers skip the shaft.)
    b.eval("(s => { const d = s.bulkheads.find(d => d.id === 'part-door-8-74'); if (!s.save.opened.includes(d.id)) s.save.opened.push(d.id); s.propOpen(d); })(window.__ship)")
    s = hold_until(b, "left", lambda s: s["x"] < exact_x(73.5), 4)
    ok &= check(s["x"] < exact_x(73.5) and s["y"] == D8, "  and forward, to her corridor, is open", s)
    # The game closed and opened again on the way home: still evening, he is still in her arms.
    b.open("?play")
    wait(1.2)
    ok &= check(b.eval("window.__ship.holding") and b.eval("window.__ship.dusk") == 1 and b.eval("window.__ship.player.texture.key") == "her-cat",
                "the game opened again on the way home: evening still, Bumbot still in her arms",
                (b.eval("window.__ship.holding"), b.eval("window.__ship.dusk")))
    # Deck 8: nobody waits outside her cabin (the user, 2026-12-03); the cabin; the win screen; the day after.
    b.teleport(exact_x(52), D8)
    wait(0.6)
    # (Placed by the story, wherever she is: the planner's place is in the chapel, shown only while she is in it.)
    # (The steward is at his work since 2026-12-13: he has wheeled his trolley off.)
    own = ("npc_stagemanager", "npc_engineer_break", "amb_cer_planner")
    placed = lambda pid: b.eval(f"(p => !!p && !p.gone && !(p.until && {W}.cond(p.until)) && !(p.after && !{W}.cond(p.after)))({W}.people.byId['{pid}'])")
    ok &= check(b.eval(f"!Object.keys({W}.people.byId).some(k => k.startsWith('amb_home_'))") and all(placed(p) for p in own),
                "nobody waits outside her cabin: those she helped stay at their own places", [(p, placed(p)) for p in own])
    hold_until(b, "left", lambda s: s["x"] < H["x0"] + 59 + 3, 8)
    wait(0.3)
    b.tap("e")
    wait(1.2)
    ok &= check(route(b) == "cabin" and b.state()["mode"] == "scripted", "into cabin 8206: the scene", (route(b), b.state()))
    ok &= check(person(b, "npc_husband_home") and person(b, "npc_husband_home")["on"], "her husband is waiting there")
    ok &= check(wait_js(b, f"!!{S}.winItems", 25), "Bumbot curls up on the bed; the win screen")
    wait(2.8)
    b.shot("finale-win")
    ok &= check(not b.eval("window.__ship.holding") and b.eval(f"{S}.bedCat.visible"), "he is on the bed, out of her arms")
    # (Its last line names the key, or the controller's button when that is in use: the user, 2026-11-29.)
    go = f"{S}.world.story.winItems.at(-1).text"
    ok &= check(b.eval(go).startswith("Press E"), "the win screen's line: Press E", b.eval(go))
    b.eval("window.__ship.controls.device = 'pad'")
    wait(0.1)
    ok &= check(b.eval(go).startswith("Press X"), "with the controller in use: Press X", b.eval(go))
    b.eval("window.__ship.controls.device = 'keys'")
    wait(0.1)
    b.tap("e")
    ok &= check(wait_flag(b, "home", 8), "a key: the game goes on", flags(b))
    wait(2.2)
    b.shot("finale-next-day")
    s = b.state()
    # (After the ending the evening goes on, the user, 2026-11-23: the ending's state.)
    ok &= check(s["mode"] == "play" and b.eval("window.__ship.dusk") == 1 and b.eval("window.__ship.player.texture.key") == "her",
                "after the ending: still sunset, she is up, on her own", (s, b.eval("window.__ship.dusk")))
    ok &= check(b.eval(f"{S}.bedCat.visible") and person(b, "npc_husband_home")["on"] and not person(b, "npc_husband")["on"],
                "Bumbot sleeps on the bed; her husband stays on the sofa, his table empty")
    ok &= check(not b.eval(f"{W}.things.find(t => t.id === 'haz_fort_7').items[0].visible"), "the kids' fort still down for the night")
    ok &= check(all(placed(p) for p in own), "those she helped are still at their own places", [(p, placed(p)) for p in own])
    # E by him from the floor: a purr, and the bed seen close (§4 2.4, the user's); on the bed E is her reading.
    # (Book 5 still lies on the bed in this run, by him: the first E takes it, as in play.)
    cat = b.eval(f"{S}.bedCat.x")
    b.teleport(cat - 6, floor_y(8), route="cabin")
    b.tap("e")
    wait(0.6)
    ok &= check(b.eval(f"!!{W}.save.books[5]"), "E by him first takes book 5 off the bed", None)
    b.tap("e")
    wait(0.6)
    seen = "(() => { const s = window.__ship; const k = s.textures.exists('bed-seen') && s.textures.get('bed-seen').getSourceImage(); return [!!s.viewing, k ? k.width : 0]; })()"
    got = b.eval(seen)
    # (Held while it shows, since 2026-12-17: the key that closes it was her jump or her dash too.)
    x = b.state()["x"]
    ok &= check(b.state()["mode"] == "scripted" and got == [True, 400], "E by him from the floor: a purr, the bed seen close, she held", got)
    b.shot("finale-bed-seen")
    b.tap("e")
    wait(0.6)
    ok &= check(not b.eval("window.__ship.viewing") and b.state()["mode"] == "play" and b.state()["x"] == x,
                "  and a key closes it, she hers again where she stood", b.state())
    ok &= check(not b.errors, "no errors", b.errors[:3])
    return ok


def scenario_sound(b):
    """Step 12, the sound. Nobody hears anything here: what the game asked to be played is counted
    (`sfx.counts`), and what the ambience is set to where she stands is read."""
    S, SC = "window.__sfx", "window.__ship.soundscape"

    def count(name):
        return b.eval(f"{S}.counts[{json.dumps(name)}] || 0")

    b.open("?reset&play")
    wait(0.5)
    if b.eval(f"{S}.muted"):                    # (left muted by a run that broke off)
        b.eval(f"{S}.toggle()")
    # Every effect the code names is one that exists.
    names = set(sum(b.eval(f"Object.values({S}.groups)"), []))
    api = {"at", "listen", "speaker", "ambience", "toggle", "unlock", "render", "counts", "log", "groups", "layers", "demos", "muted",
           "enabled", "running", "hold", "loop", "preload", "looping",   # (loop, preload: the recordings, src/world/choir.js)
           "freeze"}   # (the pause screen's: everything held still, 2026-12-10)
    used = {}
    for path in (ROOT / "src").rglob("*.js"):
        if path.name == "sfx.js":
            continue
        text = path.read_text(encoding="utf-8")
        for m in re.finditer(r"\bsfx(?:\.at\((?:[^()]|\([^()]*\))*\))?\s*\??\.(\w+)\s*(?:\?\.)?\(", text):
            used.setdefault(m.group(1), path.name)
        # (A held one by its name, `sfx.hold('whirr')`; and the tables of sounds on clips' frames and at the intro's
        # moments, each entry's effect named last: `[4, 'sip']`, `['dive', 0.3, 'swell']`.)
        for m in re.finditer(r"\.hold\('(\w+)'", text):
            used.setdefault(m.group(1), path.name)
        for m in re.finditer(r"\b(?:CLIP_SOUNDS|HER_SOUNDS|CUES)\s*=\s*\{", text):
            depth, i = 0, m.end() - 1
            while True:
                depth += {"{": 1, "}": -1}.get(text[i], 0)
                i += 1
                if depth == 0:
                    break
            for n in re.finditer(r",\s*'(\w+)'\s*\]", text[m.end():i]):
                used.setdefault(n.group(1), path.name)
    unknown = {n: f for n, f in used.items() if n not in names and n not in api}
    ok = check(not unknown, "every effect the game asks for exists", unknown)
    spare = sorted(names - set(used))
    print(f"        ({len(names)} effects, {len(names) - len(spare)} of them used; not used: {', '.join(spare) or 'none'})")
    ok &= check(b.eval(f"{S}.enabled") and not b.eval(f"{S}.muted"), "sound is on")
    # She runs until her third step sounds, not for a set time: this runs in real time, slower with other browsers open.
    n = count("step")
    hold_until(b, "right", lambda s: count("step") - n >= 3, timeout=4)
    wait(0.2)
    ok &= check(b.eval(f"{S}.running"), "the audio runs once a key has been pressed")
    ok &= check(count("step") - n >= 3, "her footsteps as she runs", count("step") - n)
    ok &= check(b.eval(f"{SC}.floor()") == "carpet", "inside, on carpet", b.eval(f"{SC}.floor()"))
    j, l = count("jump"), count("land")
    b.tap("space", 0.2)
    wait(0.9)
    ok &= check(count("jump") == j + 1 and count("land") == l + 1, "a jump and its landing", (count("jump") - j, count("land") - l))
    lv = b.eval(f"{SC}.levels()")
    ok &= check(lv["engine"] > 0.8 and lv["sea"] < 0.2 and lv.get("air", 0) > 0.5,
                "low in the ship: the engines and the ventilation, hardly any sea", lv)
    # M mutes, and M again brings it back.
    b.tap("m")
    wait(0.2)
    ok &= check(b.eval(f"{S}.muted") and b.eval("window.__ship.soundSign.alpha") > 0.9, "M mutes it, and its sign shows")
    b.shot("sound-muted")
    b.tap("m")
    wait(0.2)
    ok &= check(not b.eval(f"{S}.muted") and count("soundOn") == 1, "M again brings it back")
    # An elevator's ride: its doors, its car, its bell.
    b.teleport(LIFT_X, D4)
    b.tap("e")
    wait(0.5)
    b.tap("up")
    wait(0.1)
    b.tap("e")
    wait(3.2)
    got = [count(k) for k in ("doorSlide", "liftMove", "liftDing")]
    ok &= check(b.state()["y"] == D5 and got[0] >= 2 and got[1] == 1 and got[2] == 1, "an elevator: its doors, its car, its bell", got)
    # From outside, the sea.
    b.tap("o")
    wait(0.5)
    lv = b.eval(f"{SC}.levels()")
    ok &= check(lv["sea"] == 1 and lv["wind"] > 0.3, "from outside: the sea and the wind", lv)
    b.tap("o")
    wait(0.4)
    # Up on deck 12, out in the open: planks under her, the wind, less of the engines.
    b.open("?reset&play&at=sundeck&cards=all")
    wait(0.6)
    lv = b.eval(f"{SC}.levels()")
    ok &= check(b.eval(f"{SC}.floor()") == "deck" and lv["wind"] > 0.6 and lv["sea"] > 0.3 and lv["engine"] < 0.2,
                "on deck 12 in the open: planks, the wind, the sea below", (b.eval(f"{SC}.floor()"), lv))
    # A ladder's rungs, and the roof's metal.
    b.teleport(LADDER_X, D12)
    n = count("rung")
    hold_until(b, "up", lambda s: s["mode"] == "play" and s["y"] <= ROOF_Y, 6)
    wait(0.3)
    ok &= check(count("rung") - n >= 3 and b.eval(f"{SC}.floor()") == "metal", "a ladder's rungs, then the roof's metal",
                (count("rung") - n, b.eval(f"{SC}.floor()"), b.state()))
    # And the tools' way: an effect rendered without being played is not silence.
    res = b.send("Runtime.evaluate", awaitPromise=True, returnByValue=True,
                 expression=f"{S}.render('horn', [1], 1.5, 22050).then(([l]) => l.reduce((m, v) => Math.max(m, Math.abs(v)), 0))")
    peak = res.get("result", {}).get("value", 0)
    ok &= check(0.1 < peak < 0.95, "the horn, rendered, is loud and not clipped", peak)
    ok &= check(not b.errors, "no errors", b.errors[:3])
    return ok


def scenario_sound__walls(b):
    """What stands between a sound and her (the user, 2026-12-09: "let's implement the door/wall muffling"; the lifeboat
    "is its own area"; "The shaft is also its own area ... add muffled sounds from deck 8 when we're passing the look-out
    grills"). She is put at a place, her ears set as the game sets them, and one sound asked from another: whether the
    sound module played it, and muffled (`sfx.playedCount`, `sfx.muffledCount`)."""
    S, X = "window.__ship", "window.__sfx"
    b.open("?reset&play")
    wait(0.5)
    if b.eval(f"{X}.muted"):
        b.eval(f"{X}.toggle()")
    b.tap("right")
    # (The audio context starts on a key, on the browser's own clock.)
    end = time.time() + 5
    while not b.eval(f"{X}.running") and time.time() < end:
        time.sleep(0.1)
    ok = check(b.eval(f"{X}.running"), "the audio runs")
    b.eval(f"{S}.scareContact = () => false")
    names = iter(["door", "knock", "oh", "flap", "tick", "beep", "plop", "giggle", "shush", "howl", "clink", "thump", "creak", "rattle",
                  "page", "take", "give", "done", "card", "bubble", "doorShut", "clang", "book", "pour", "scrape", "sparkle"] * 4)

    def how(ear, sound, before=""):
        """`ear`, `sound`: (x, y, route). `before`: done once she is there, before the sound."""
        (ex, ey, er), (qx, qy, qr) = ear, sound
        time.sleep(0.04)        # (the same effect twice within 30 ms is one: the module's own rule)
        got = b.eval(f"""(() => {{ const s = {S}, x = {X};
            s.spawnAt({{ x: {ex}, y: {ey}, route: {json.dumps(er)} }}); {before}
            s.cameras.main.preRender(); s.soundscape.ears();
            const k = x.playedCount, m = x.muffledCount;
            x.at({qx}, {qy}, {json.dumps(qr)}).{next(names)}();
            return [x.playedCount - k, x.muffledCount - m]; }})()""")
        return "silent" if not got[0] else "muffled" if got[1] else "clear"

    shut = f"for (const d of {S}.bulkheads) {S}.setBulkheadOpen(d, false);"
    # A door across a deck: deck 7's two by the Arcade (186 and 194 m).
    a, c = x_of(186), x_of(194)
    v = (how((a - 96, D7, "inside"), (a + 96, D7, "inside"), shut), how((a + 96, D7, "inside"), (a - 96, D7, None), shut))
    ok &= check(v == ("muffled", "muffled"), "a shut door across the deck muffles a sound, either way", v)
    v = how((a - 96, D7, "inside"), (a + 96, D7, "inside"), f"{shut} {S}.setBulkheadOpen({S}.bulkheads.find(d => d.id === 'part-door-7-186'), true);")
    ok &= check(v == "clear", "the same door open: heard as it is", v)
    v = how((a - 96, D7, "inside"), (c + 96, D7, "inside"), shut)
    ok &= check(v == "silent", "two shut doors: not heard", v)
    v = (how((a - 96, D7, "inside"), (a - 200, D7, "inside"), shut), how((a - 96, D7, "inside"), (a + 96, D6, "inside"), shut))
    ok &= check(v == ("clear", "silent"), "no door between: clear; the deck below: not heard", v)
    # A room behind a door: the laundry (deck 4).
    r = b.eval(f"(d => [d.x0, d.floor, d.width])({S}.world.rooms.laundry.def)")
    rx, ry = r[0] + 60, r[1]
    v = (how((rx, ry, "laundry"), (rx + 60, ry, "inside")), how((rx + 60, ry, "inside"), (rx, ry, "laundry")),
         how((rx, ry, "laundry"), (rx + 30, ry, "laundry")), how((rx, ry, "laundry"), (rx + 30, ry, None)),
         how((rx, ry, "laundry"), (r[0] + r[2] + 200, ry, None)), how((rx, ry, "laundry"), (rx + 60, ry, "store")))
    ok &= check(v == ("muffled", "muffled", "clear", "clear", "muffled", "silent"),
                "a room: the corridor muffled in it and it in the corridor; its own clear; another room's not heard", v)
    # The lifeboat: its own area.
    lb = b.eval(f"(d => [d.x0, d.floor])({S}.world.rooms.lifeboat.def)")
    lx, ly = lb[0] + 60, lb[1]
    v = (how((lx, ly, "lifeboat"), (lx + 150, ly, "inside")), how((lx, ly, "lifeboat"), (lx + 150, ly, "promenade")),
         how((lx, ly, "lifeboat"), (lx + 20, ly, None)), how((lx + 150, ly, "inside"), (lx, ly, "lifeboat")),
         how((lx + 150, ly, "promenade"), (lx, ly, "lifeboat")), how((lx, ly, "lifeboat"), (lx + 20, ly, "lifeboat")))
    ok &= check(v == ("silent",) * 5 + ("clear",), "the lifeboat: nothing in, nothing out, its own clear", v)
    # The shaft: its own area; over a grille, deck 8 below it comes up muffled.
    d = b.eval(f"{S}.world.data.duct")
    xs = sorted([g["x"] for g in d["grilles"]] + [d["exitX"]])
    gx = xs[len(xs) // 2]
    # (Between two grilles, as far from both as the shaft allows.)
    lo, hi = max(zip(xs, xs[1:]), key=lambda t: t[1] - t[0])
    off = (lo + hi) // 2
    v = (how((off, d["lower"], "duct"), (off, D9, "inside")), how((off, d["lower"], "duct"), (off, D8, "inside")),
         how((off, D9, "inside"), (off, d["lower"], "duct")), how((off, d["lower"], "duct"), (off + 40, d["lower"], "duct")))
    ok &= check(v == ("silent", "silent", "silent", "clear"), "the shaft between its grilles: nothing in, nothing out, its own clear", v)
    v = (how((gx, d["lower"], "duct"), (gx + 60, D8, "inside")), how((gx, d["lower"], "duct"), (gx + 60, D8, None)),
         how((gx, d["lower"], "duct"), (gx + 60, D9, "inside")), how((gx, d["lower"], "duct"), (gx + 60, D8, "promenade")))
    ok &= check(v == ("muffled", "muffled", "silent", "silent"), "over a grille: deck 8 below comes up muffled, nothing else", v)
    # The ship's side, as it was.
    px = b.eval(f"{S}.world.data.outside.platforms.find(p => p.id === 'promenade').x0") + 600
    v = (how((px, D6, "promenade"), (px + 60, D6, "inside")), how((px, D6, "inside"), (px + 60, D6, "promenade")),
         how((px, D6, "promenade"), (px + 60, D6, "promenade")))
    ok &= check(v == ("silent", "silent", "clear"), "the ship's side: the promenade and the deck inside it do not hear each other", v)
    b.eval(shut)
    ok &= check(not b.errors, "no errors", b.errors[:3])
    return ok


def scenario_gamepad(b):
    # The Xbox controller (§3.1), a fake one: everything the keyboard does in play, the welcome
    # menu, the intro's skip and the whole-ship view.
    b.fake_pad()
    try:
        b.open("?reset&play&tangerines=infinite")
        s0 = b.state()
        b.stick(1, 0)
        wait(0.6)
        s = b.state()
        ok = check(s["x"] > s0["x"] + 40, "the left stick runs her", s)
        b.stick(0.9, 0.45)            # tilted a little down while running
        wait(0.2)
        c = b.controls()
        ok &= check(c["right"] and not c["down"], "running with the stick tilted down isn't 'down'", c)
        b.stick(0.3, 0.9)
        wait(0.2)
        ok &= check(b.controls()["down"], "pointed down, it is")
        b.stick(0, 0)
        wait(0.3)
        y0 = b.state()["y"]
        b.pad("A", True)
        wait(0.25)
        ok &= check(b.state()["y"] < y0 - 20, "A jumps", b.state())
        b.pad("A", False)
        wait(0.8)
        door = "part-door-4-74"
        b.teleport(b.eval(f"window.__ship.bulkheads.find(d => d.id === '{door}').x") - 16, D4)
        b.pad_tap("X")
        ok &= check(b.eval(f"window.__ship.bulkheads.find(d => d.id === '{door}').open"), "X opens a door")
        b.eval("window.__ship.save.verbs.push('dash')")      # the lunge is learned at near-catch 1
        b.pad_tap("B")
        ok &= check(b.eval("window.__ship.isLunging()"), "B cries out and lunges")
        # The rumble (§3.1): the lunge's burst on the controller in use.
        wait(0.1)
        ok &= check([120, 0.3] in [r[1:3] for r in b.eval("window.__rumbles")], "and the controller rumbles with it",
                    b.eval("window.__rumbles"))
        n = len(b.eval("window.__rumbles"))
        b.tap("left")                  # back on the keyboard: no rumble
        b.eval("window.__ship.scareFall()")
        wait(0.2)
        ok &= check(len(b.eval("window.__rumbles")) == n, "playing on the keyboard, nothing rumbles", b.eval("window.__rumbles")[n:])
        wait(3.0)
        b.pad_tap("Y")                 # the controller again
        b.eval("window.__ship.scareFall()")
        wait(0.2)
        ok &= check([260, 1] in [r[1:3] for r in b.eval("window.__rumbles")[n:]], "a scare's fall rumbles hard",
                    b.eval("window.__rumbles")[n:])
        wait(3.0)
        # The throw is the right trigger (the user, 2026-11-28); Y does nothing now.
        b.eval("window.__ship.save.tangerines = 3; window.__ship.throwing = null")
        b.pad_tap("Y")
        ok &= check(not b.eval("!!window.__ship.throwing") and b.eval("window.__ship.save.tangerines") == 3, "Y throws nothing")
        b.pad_tap("RT")
        ok &= check(bool(b.eval("!!window.__ship.throwing")), "RT throws a tangerine")
        wait(1.0)
        wait(0.4)
        b.pad_tap("RS")
        wait(0.4)
        ok &= check(bool(b.eval("!!window.__ship.overview")), "the right stick's click shows the whole ship")
        z0 = b.eval("window.__ship.cameras.main.zoom")
        b.pad_tap("RB")
        wait(0.3)
        ok &= check(b.eval("window.__ship.cameras.main.zoom") > z0, "RB zooms in")
        b.pad_tap("LB")
        wait(0.3)
        ok &= check(b.eval("window.__ship.cameras.main.zoom") < z0 * 1.2, "LB zooms out")
        b.pad_tap("B")
        wait(0.4)
        ok &= check(not b.eval("!!window.__ship.overview"), "B leaves it")
        b.pad_tap("RS")
        wait(0.4)
        b.pad_tap("RS")
        wait(0.4)
        ok &= check(not b.eval("!!window.__ship.overview"), "and so does the right stick's click again")
        b.pad_tap("RS", 0.1)
        # Mute stays on the keyboard only (the user, 2026-11-15): no button changes the sound.
        muted = b.eval("window.__ship.controls.state.mute")
        ok &= check(not muted, "no button mutes")
        b.pad_tap("B")

        # The welcome menu and the intro: A picks PLAY, Menu skips the intro.
        b.open("?reset", start=None)
        stage = "(window.__ship.intro ? window.__ship.intro.stage : 'none')"
        ok &= check(b.eval(stage) == "welcome", "the welcome screen", b.eval(stage))
        b.pad_tap("A")
        wait(0.6)
        ok &= check(b.eval(stage) == "running", "A starts the game: the intro runs", b.eval(stage))
        b.pad_tap("MENU")
        wait(1.0)
        ok &= check(b.eval(stage) in ("done", "none"), "Menu skips the intro", b.eval(stage))

        # The press that closes a window is not the game's too (the user, 2026-12-17: B out of the pause screen dashed, A in it
        # jumped): the pause screen, the whole ship, cabin 8206's desk; let go and pressed again, it is.
        b.open("?reset&play&at=wake4&tangerines=infinite")
        S = "window.__ship"
        b.eval(f"{S}.save.verbs.push('dash')")
        b.eval(f"(s => {{ window.__went = []; const cry = s.tryCry.bind(s); s.tryCry = t => {{ window.__went.push('dash'); cry(t); }};"
               f" s.events.on('postupdate', () => {{ if (s.player.body.velocity.y < -100) window.__went.push('jump'); }}); }})({S})")
        b.teleport(b.eval(f"{S}.world.things.find(t => t.id === 'look_wake').x") - 10, D4)
        paused = "window.__game.scene.isActive('pause')"

        def pause():
            b.pad_tap("MENU"); wait(0.3)

        def load():
            pause()
            b.pad_tap("DOWN"); wait(0.1)
            b.pad_tap("A"); wait(0.1)

        windows = [("the pause screen", pause, "B", paused), ("\"Load from last checkpoint\"", load, "A", paused),
                   ("the whole ship", lambda: b.pad_tap("RS"), "B", f"!!{S}.overview"),
                   ("the desk", lambda: b.eval(f"{S}.world.seenClose('desk')"), "B", f"!!{S}.viewing"),
                   ("the desk", lambda: b.eval(f"{S}.world.seenClose('desk')"), "A", f"!!{S}.viewing")]
        for what, opens, button, shown in windows:
            for held in (0.1, 0.5):
                opens(); wait(0.8)
                was = b.eval(shown)
                b.eval("window.__went.length = 0")
                b.pad_tap(button, held); wait(0.8)
                got = [was, b.eval(shown), b.eval("window.__went.length")]
                ok &= check(got == [True, False, 0], f"{button} held {held} s closes {what}, and does nothing in the game", got)
        hold_until(b, [], lambda s: s["mode"] == "play", 5); wait(0.5)
        for button, does in (("B", "dash"), ("A", "jump")):
            pause()
            b.pad_tap("B"); wait(0.6)
            b.eval("window.__went.length = 0")
            b.pad_tap(button); wait(0.2)
            ok &= check(does in b.eval("window.__went"), f"pressed again, {button} is her {does}", b.eval("window.__went.slice(0, 3)"))
            wait(1.0)

        # A controller the browser puts in another slot still plays.
        b.fake_pad(False)
        b.fake_pad(index=1)
        b.open("?reset&play")
        s0 = b.state()
        b.stick(-1, 0)
        wait(0.6)
        b.stick(0, 0)
        s = b.state()
        ok &= check(s["x"] < s0["x"] - 40, "a pad in the second slot runs her too", s)
    finally:
        b.fake_pad(False)
    return ok


# --- The mishaps (docs/plan-the-rest.md §3 1.3, 2026-11-19) -----------------------------------------
# A case for each scenario of docs/plan-three-uses.md §1.6 that had no check of its own, or one by her
# word alone: made through the thing's own code (the person's touch, the round's hit, the hazard met in
# play), each with none on her and then with two: the scenario, its gag's clip, her checkpoint after,
# the count as it was and nothing left lying (1.2a). 7b and 13b cannot happen (the chair stands, a door
# hits her only facing it): kept in the table, not here. Region 1's papers, suitcase, dog and vacuum,
# 7a, 13a, 14a, 17, 19, 21 and 23 are checked in their regions' scenarios.

MS = "window.__ship"
# (Every gag clip played, in order, and every trip back to a checkpoint: what the cases read.)
WATCH = ("(() => { const S = window.__ship; window.__clips = []; window.__respawns = 0; window.__hits = [];"
         " if (window.__watching) return; window.__watching = true;"
         " const A = Phaser.Animations.AnimationState.prototype, play = A.play;"
         " A.play = function (key, ...rest) { const k = typeof key === 'string' ? key : key?.key;"
         " if (/^(gags?|towels|drill)-/.test(k || '')) window.__clips.push(k); return play.call(this, key, ...rest); };"
         " const r = S.respawn; S.respawn = function (...a) { window.__respawns++; return r.apply(this, a); };"
         " const h = S.scareContact; S.scareContact = function (x, w, o) { const id = h.call(this, x, w, o);"
         " window.__hits.push([w, id, this.mode, Math.round(this.time.now)]); return id; }; })()")
# (A gag of hers, as against the world's own clips: a door's swing, the towels' fall.)
HER_GAG = r"^(gag-|gags-(jog|ball|tray|sprinkler|dnd|gull|chair|steam|flare|stairs|parasol|door-(squash|slide))|towels-(run|bury)|drill-(drop|crawl))"


def mishap_hit(b, label, n, act, want, clip, within=4.0, fresh=None):
    """`act()` makes the hit; then: the scenario `want`, a clip matching `clip` (None: no gag of hers,
    the built fall), and her checkpoint after with `n` on her as before and nothing lying. `fresh()`
    first: a new game."""
    if fresh:
        fresh()
    b.eval(f"{MS}.save.tangerines = {n}; {MS}.refreshHud(); {MS}.lastMishap = null; {MS}.safeUntil = 0; {MS}.flinchUntil = 0")
    b.eval(WATCH)
    act()
    hit = wait_js(b, f"!!{MS}.lastMishap && {MS}.mode !== 'play'", within)
    back = wait_js(b, f"{MS}.mode === 'play' && window.__respawns > 0", 15)
    # (Its clips read once she is back: a gag may play its own after its first, as the tiptoe after the hands.)
    got = b.eval(f"[{MS}.lastMishap?.id ?? null, window.__clips.slice(), window.__hits.slice()]")
    gag = any(re.match(clip, c) for c in got[1]) if clip else not any(re.match(HER_GAG, c) for c in got[1])
    ok = check(hit and got[0] == want and gag, f"{label}, {n} on her: {want}, {clip or 'the built fall'}", got)
    s = b.state()
    ok &= check(back and s["tangerines"] == n and b.eval(f"{MS}.loose.all.length") == 0,
                f"{label}: then her checkpoint, {n} on her as before, nothing lying", s)
    wait(1.0)       # (her step out of the checkpoint's door turns her: done before the next hit is set up)
    return ok


def both(b, label, act, want, clip, within=4.0, fresh=None):
    """The hit with none on her, then with two (1.2a: the same gag, the count as it was)."""
    ok = mishap_hit(b, label, 0, act, want, clip, within, fresh)
    return ok & mishap_hit(b, label, 2, act, want, clip, within, fresh)


def touch(b, pid, floor, route, face, v, his_dir, walking):
    """She and someone of the people 30 px ahead of her on his round: her facing (1 east) and speed, his
    way and whether he walks; then their touch, as the game makes it (`world.touched`)."""
    # (Their own touch held off until this one: he stands, and the cool-down covers the teleport.)
    b.eval(f"(S => {{ const p = S.world.people.byId.{pid}; p.pausedUntil = S.time.now + 600000; S.world.touchCool = S.time.now + 600000; }})({MS})")
    x = person(b, pid)["x"] - 30
    b.teleport(x, floor, route)
    wait(0.3)
    b.eval(f"(S => {{ const p = S.world.people.byId.{pid}; p.x = S.player.x + 30; p.dir = {his_dir};"
           f" p.pausedUntil = {'0' if walking else 'S.time.now + 600000'}; S.world.people.place(p);"
           f" S.player.setFlipX({'true' if face < 0 else 'false'}); S.player.body.setVelocityX({v}); S.world.touchCool = 0;"
           f" S.world.touched(p); }})({MS})")


def scenario_mishaps__porter(b):
    """The porter and his cart (deck 4). On her feet, the usual falls (the user, 2026-11-29: "Let's do the floor gags
    our usual floor gags, as with others. And only the jumps will end on top"): 8a she runs into the cart and bounces
    off it, 8b it pushes into her front, 8c it reaches her back and she trips forward (the built fall), 8d she runs
    into his back. In a jump that meets his bags she ends on them at once: coming down on them facing him, draped (the
    loop alone); going up into their front, the two frames before it; her back to him, sat on them and wheeled on. His
    cart stands where it stood, and he keeps his colours through his gag."""
    b.open("?play&at=deck4")
    ok = True
    P = f"{MS}.world.people.byId.haz_porter"
    for want, face, v, his, walking, clip in [("8a", 1, 120, -1, False, "^gag-cart-bounce"), ("8b", 1, 0, -1, True, "^gag-cart-push"),
                                               ("8c", -1, 0, -1, True, None), ("8d", 1, 120, 1, False, "^gag-cart-bounce")]:
        ok &= both(b, f"the porter ({want})", lambda: touch(b, "haz_porter", D4, "inside", face, v, his, walking), want, clip)
    seen = {}

    def jump(dx, keys, face, after, near=None):
        """He at the middle of his beat, coming forward; she `dx` px from him, `keys` held, Space after `after` s, or
        (`near`) when her middle is that many px from his cart's."""
        x0 = b.eval(f"({P}.walk.a + {P}.walk.b) / 2")
        b.eval(f"(p => {{ p.x = {x0}; p.dir = -1; p.pausedUntil = {MS}.time.now + 600000; {MS}.world.people.place(p); {MS}.world.touchCool = 0; }})({P})")
        b.teleport(x0 + dx, D4)
        wait(0.6)
        b.eval(f"{MS}.player.setFlipX({'true' if face < 0 else 'false'}); {P}.pausedUntil = 0; {MS}.lastMishap = null;")
        for k in keys:
            b.key(k, True)
        t0 = now()
        while near is not None and now() - t0 < 3 and b.eval(f"{P}.x - 24 - {MS}.player.x") > near:
            wait(1 / 60)
        if near is None:
            wait(after)
        b.key("space", True)
        t0 = now()
        cart = None
        while now() - t0 < 2.5 and not b.eval(f"!!{MS}.lastMishap"):
            # (Where his cart stands, the frame before the hit.)
            cart = b.eval(f"{P}.x")
            wait(1 / 60)
        for k in list(keys) + ["space"]:
            b.key(k, False)
        wait(0.4)
        seen.update(cart=cart, after=b.eval(f"{P}.x"), wash=b.eval(f"{P}.washK ?? 0"), mode=b.eval(f"{MS}.mode"),
                    up=b.eval(f"{MS}.scareFrom && {D4} - {MS}.scareFrom.y"))

    ok &= mishap_hit(b, "a jump down onto his bags, facing him", 0, lambda: jump(-140, ["right"], 1, 0.0), "8a", "^gag-cart-kick")
    ok &= check(not any(c == "gag-cart-land-drape" for c in b.eval("window.__clips")) and seen["up"] > 36,
                "draped over them at once, caught at their top (her feet over 36 px), no frame before it", (b.eval("window.__clips"), seen))
    ok &= check(abs(seen["after"] - seen["cart"]) < 1.5 and seen["wash"] == 0, "his cart where it stood, he in his colours", seen)
    ok &= mishap_hit(b, "a jump up into his bags' front", 0, lambda: jump(-150, ["right"], 1, 0, near=30), "8a", "^gag-cart-land-drape")
    ok &= check(abs(seen["after"] - seen["cart"]) < 1.5, "his cart where it stood", seen)
    ok &= mishap_hit(b, "a hop as his cart comes up behind her", 0, lambda: jump(-52, [], -1, 0.05), "8c", "^gag-cart-land-sit")
    ok &= check(seen["after"] < seen["cart"] - 5 and seen["wash"] == 0, "sat on them, he wheels her on with no stop, in his colours", seen)
    return ok


def scenario_mishaps__stewards(b):
    """The two paper rounds' stewards on deck 5 (the user's play, 2026-11-29: "Remove the wash from her and make her an
    obstacle too"; "Both of them"): in full colour; run into, she bounces off (10f); a hop over them is clear; they
    never walk into her standing in their way; with a load near they stand aside, their backs turned, and she is by;
    eating a tangerine thrown to them they are passable ("when they eat, they become passable")."""
    b.open("?play&at=deck5")
    ok = True
    for mid, who in (("haz_papers_5b", "the stewardess"), ("haz_papers_5", "the steward")):
        M5 = f"{MS}.world.movers.find(m => m.def?.id === '{mid}')"

        def set_up(dx, way=1, walking=False):
            """The steward at the middle of the round, no paper to come; she `dx` px from them."""
            b.eval(f"(m => {{ m.x = (m.def.x0 + m.def.x1) / 2; m.dir = {way}; m.next = 99; m.until = {'0' if walking else f'{MS}.time.now + 600000'};"
                   f" for (const q of m.papers) q.img.setVisible(false); m.papers.length = 0; }})({M5})")
            x = b.eval(f"{M5}.x")
            b.teleport(x + dx, D5)
            wait(1.2)
            return x

        x = set_up(-90)
        got = b.eval(f"(m => [m.p.inWay, m.p.blocking, m.p.washK ?? 0])({M5})")
        ok &= check(got == [True, True, 0], f"{who}: in her way, in full colour", got)

        def into():
            set_up(-90)
            b.key("right", True)
            wait_js(b, f"!!{MS}.lastMishap", 3)
            b.key("right", False)
        ok &= both(b, f"into {who}", into, "10f", "^gag-cart-bounce")
        x = set_up(-110)
        b.eval(f"{MS}.lastMishap = null")
        why = walk_to(b, 5, (x - 480) / 48 + 1.6, hops=[(x - 480 - 56) / 48], limit=8)
        ok &= check(why == "" and b.eval(f"!{MS}.lastMishap"), f"a hop over {who}: past", (why, b.eval(f"{MS}.lastMishap")))
        # (Standing in their way: they wait, 40 px short at the most; she is not touched.)
        x = set_up(60, way=1, walking=True)
        b.eval(f"{MS}.lastMishap = null")
        wait(2.5)
        at = b.eval(f"{M5}.x")
        ok &= check(x <= at < x + 60 - 14 and b.eval(f"!{MS}.lastMishap"), f"{who} does not walk into her standing in the way", (x, at))
        # (With the lunch: aside, back turned, and she walks by.)
        x = set_up(-110)
        b.eval(f"{MS}.world.carryBox.take('lunch'); {MS}.lastMishap = null")
        why = walk_to(b, 5, (x - 480) / 48 + 1.6, limit=8)
        got = b.eval(f"[!!{MS}.world.carry, {MS}.lastMishap?.id ?? null]")
        ok &= check(why == "" and got == [True, None], f"with the lunch she is by {who}, who stands aside", (why, got))
        b.eval(f"{MS}.world.carryBox.give(); {MS}.world.refresh()")
        wait(0.3)
        # (A tangerine thrown to them, F with real keys: they eat it, and she walks through them.)
        x = set_up(-70)
        b.eval(f"{MS}.save.tangerines = 1; {MS}.refreshHud(); {MS}.player.setFlipX(false); {MS}.lastMishap = null")
        b.tap("f")
        eats = wait_js(b, f"!!{M5}.eating", 4)
        why = walk_to(b, 5, (x - 480) / 48 + 1.6, limit=8) if eats else "not eating"
        got = b.eval(f"[{M5}.p.blocking, {MS}.lastMishap?.id ?? null]")
        ok &= check(eats and why == "" and got == [False, None], f"{who} eating a thrown tangerine: she walks through", (eats, why, got))
        b.eval(f"{MS}.save.tangerines = 0; {MS}.refreshHud()")
        wait_js(b, f"!{M5}.eating", 12)
    return ok


def scenario_mishaps__air(b):
    """Met in a jump, a person throws her back there and then (the user, 2026-12-15: "I jump onto an NPC, bump into them in mid
    air, slide down, and then the bounce gag plays"; the ship scene's `throwBack`): at the hit the clip's frames in the air, one
    picture of her, away from them; sat where she lands, on the floor; short of a wall behind her."""
    b.open("?play&at=deck5")
    ok = True
    D5 = floor_y(5)
    b.eval(f"""(() => {{ const S = {MS}; window.__air = null;
        S.events.on('postupdate', () => {{ const A = window.__air; if (!A) return;
            const pics = S.worldLayer.list.filter(o => o.texture?.key === 'her-mishaps' && o.visible);
            A.push([S.endThrow ? 'air' : S.mode === 'play' ? 'play' : S.respawning ? 'fade' : 'down', S.player.x, S.player.body.bottom,
                    pics.length + (S.player.visible ? 1 : 0), pics[0]?.y ?? null, !!S.lastMishap, window.__airP?.x ?? null]); }}); }})()""")

    def jump(who, gap, hold, side=-1, at=None):
        """From `gap` px short of them, running: Space at once, held `hold` s. What was shown, frame by frame, till the fade."""
        b.wait_for(f"{MS}.mode === 'play' && !{MS}.respawning", timeout=15)
        P = f"{MS}.world.people.byId.{who}"
        if at is not None:
            b.eval(f"(p => {{ p.x = {at}; p.sprite.x = {at}; }})({P})")
        b.teleport(b.eval(f"{P}.x") + side * 120, D5)
        wait(1.3)
        b.eval(f"(S => {{ const p = {P}; S.lastMishap = null; S.safeUntil = 0; S.world.touchCool = 0; window.__air = []; window.__airP = p;"
               f" for (const m of S.world.movers) if (m.people?.includes(p)) m.graceUntil = m.bouncedAt = 0;"
               f" S.player.body.reset(p.x + {side * gap}, {D5}); S.player.setFlipX({str(side > 0).lower()}); S.player.body.setVelocityX({-side * 140}); }})({MS})")
        key = "right" if side < 0 else "left"
        b.key(key, True)
        b.key("space", True)
        wait(hold)
        b.key("space", False)
        wait(0.7)
        b.key(key, False)
        wait(0.6)
        got = b.eval("window.__air")
        x = b.eval(f"{P}.x")
        b.eval("window.__air = null")
        return got, x

    for who, label in (("haz_host_5_1", "the Seven Seas' host"), ("haz_waiter", "the Seven Seas' waiter")):
        for side in (-1, 1):
            for gap, hold, when in ((34, 0.4, "on the way up"), (92, 0.4, "coming down")):
                got, x = jump(who, gap, hold, side)
                first = next((i for i, q in enumerate(got) if q[5]), None)
                if first is None:
                    # (The waiter walks: over him or short of him is no hit, and no fault.)
                    ok &= check(who == "haz_waiter" or when == "coming down", f"{label}, {when}: no hit", (side, gap))
                    continue
                air = [q for q in got if q[0] == "air"]
                after = got[first:]
                on_floor = got[first][2] > D5 - 1
                sat = next((q for q in after if q[0] == "down"), None)
                ok &= check(on_floor or (after[0][0] == "air" and 2 <= len(air) <= 24), f"{label}, {when}, side {side}: thrown back at the hit, down in 0.4 s", (len(air), after[0]))
                ok &= check(all(q[3] == 1 for q in after if q[0] in ("air", "down")), f"{label}, {when}, side {side}: one picture of her all the way", [q for q in after if q[3] != 1][:3])
                # (Away from him: back the way she came, or on past him when she was over his middle already.)
                away = 1 if got[first][1] >= got[first][6] else -1
                ok &= check(sat and abs(sat[2] - D5) < 0.5 and (sat[1] - got[first][1]) * away > -3, f"{label}, {when}, side {side}: sat on the floor, away from him", (got[first][1], got[first][6], sat))
    # A wall behind her: she sits clear of it.
    b.teleport(exact_x(203.2), D5)
    wait(0.4)
    b.key("left", True)
    wall, was = None, None
    for _ in range(40):
        wait(0.25)
        wall = b.state()["x"]
        if was is not None and abs(wall - was) < 0.5:
            break
        was = wall
    b.key("left", False)
    home = b.eval(f"{MS}.world.people.byId.haz_host_5_1.x")
    got, x = jump("haz_host_5_1", 30, 0.4, at=wall + 48)
    sat = next((q for q in got if q[0] == "down"), None)
    ok &= check(sat and sat[1] - wall >= 18, "a wall 18 px behind her: she is not thrown into it", (wall, sat))
    b.eval(f"{MS}.world.people.byId.haz_host_5_1.x = {home}")
    return ok


def scenario_mishaps__robe(b):
    """Deck 4's lady in her bathrobe, a standing line of one since 2026-11-29 (F8: "Yes, make her turn"): in her
    colours; run into, she bounces off (10f); a hop over her is clear."""
    b.open("?play&at=deck4-aft")
    R = f"{MS}.world.people.byId.haz_robe_4_1"
    # (The vacuum that crosses her spot held forward of it.)
    b.eval(f"(v => {{ v.minX = {exact_x(119)}; v.maxX = {exact_x(124)}; v.sprite.x = {exact_x(120)}; }})({MS}.vacuums[0])")
    x = b.eval(f"{R}.x")
    b.teleport(x + 110, D4)
    wait(1.2)
    got = b.eval(f"(p => [p.inWay, p.blocking, p.washK ?? 0, !!p.meta.back])({R})")
    ok = check(got == [True, True, 0, True], "she stands in her way, in her colours, with a back view", got)

    def into():
        b.teleport(x + 110, D4)
        wait(1.2)
        b.key("left", True)
        wait_js(b, f"!!{MS}.lastMishap", 3)
        b.key("left", False)
    ok &= both(b, "into the lady in her bathrobe", into, "10f", "^gag-cart-bounce")
    b.teleport(x + 110, D4)
    wait(1.2)
    b.eval(f"{MS}.lastMishap = null")
    why = walk_to(b, 4, (x - 480) / 48 - 1.6, hops=[(x - 480 + 54) / 48], limit=8)
    ok &= check(why == "" and b.eval(f"!{MS}.lastMishap"), "a hop over her: past", (why, b.eval(f"{MS}.lastMishap")))
    return ok


def scenario_mishaps__seller(b):
    """Deck 7's popsicle seller on the Stardust balcony (row 91, 2026-12-05): walking his round he is in her way, in his
    colours; run into, she bounces off (10f); a hop over him is clear; at a stop, his back to us, he is out of her way."""
    b.open("?play&at=popcorn7")
    Q = f"{MS}.world.movers.find(m => m.def?.id === 'haz_seller_7')"
    P = f"{Q}.people[0]"
    # (Held still in the middle of his round, facing forward, between his stops.)
    mid = b.eval(f"({Q}.def.x0 + {Q}.def.x1) / 2")
    b.eval(f"(p => {{ p.x = {mid}; p.waitUntil = 1e12; p.lookUntil = 0; }})({P})")
    x = b.eval(f"{P}.x")
    b.teleport(x - 110, D7)
    wait(1.2)
    got = b.eval(f"(p => [p.blocking, p.washK ?? 0, !!p.meta.back])({P})")
    ok = check(got == [True, 0, True], "walking his round he is in her way, in his colours, with a back view", got)

    def into():
        b.teleport(x - 110, D7)
        wait(1.2)
        b.key("right", True)
        wait_js(b, f"!!{MS}.lastMishap", 3)
        b.key("right", False)
    ok &= both(b, "into the popsicle seller", into, "10f", "^gag-cart-bounce")
    b.teleport(x - 110, D7)
    wait(1.2)
    b.eval(f"{MS}.lastMishap = null")
    why = walk_to(b, 7, (x - 480) / 48 + 1.6, hops=[(x - 480 - 54) / 48], limit=8)
    ok &= check(why == "" and b.eval(f"!{MS}.lastMishap"), "a hop over him: past", (why, b.eval(f"{MS}.lastMishap")))
    # At a stop, the popsicle held out to the guest: his back to us, out of her way, and she walks through.
    b.eval(f"(p => {{ p.waitUntil = 0; }})({P})")
    stopped = wait_js(b, f"{P}.lookUntil > {MS}.time.now", 20)
    clip = b.eval(f"{P}.sprite.anims.currentAnim?.key ?? ''")
    ok &= check(stopped and "seller" in clip and "hand" in clip and not b.eval(f"{P}.blocking"),
                "at a stop: the popsicle held out, his back to us, out of her way", (stopped, clip, b.eval(f"{P}.blocking")))
    return ok


def scenario_mishaps__popsicle(b):
    """Deck 7's dropped popsicle (row 92, 2026-12-05): lime, in its lime melt between the little girl's seat and the next
    (219.625 to 220.125 m), the swan's puddle's code: standing on it is nothing; run onto, a slip (1), none on her or two;
    a hop over it is clear."""
    b.open("?play&at=popcorn7")
    Q = f"{MS}.world.movers.find(m => m.def?.id === 'haz_seller_7')"
    # (The seller held at his forward stop, out of the way.)
    b.eval(f"(q => {{ const p = q.people[0]; p.x = q.def.x0; p.waitUntil = 1e12; p.lookUntil = 0; }})({Q})")
    pop = f"{MS}.world.movers.find(m => m.def?.id === 'haz_popsicle_7')"
    b.teleport(exact_x(218.6), D7)
    wait(0.4)
    got = b.eval(f"(m => [m.pic?.frame.name, m.pic?.visible, m.pic?.alpha, m.g.alpha])({pop})")
    ok = check(got == ["popsicle-lying", True, 1, 1], "the popsicle lies in its melt", got)
    b.teleport(exact_x(219.875), D7)
    wait(0.6)
    ok &= check(b.state()["mode"] == "play" and b.eval(f"!{MS}.lastMishap"), "standing on it is nothing", b.state())

    def onto():
        b.teleport(exact_x(218.3), D7)
        wait(0.3)
        b.key("right", True)
        wait(0.9)
        b.key("right", False)
    ok &= both(b, "run onto the dropped popsicle (1)", onto, "1", None)
    b.teleport(exact_x(218.3), D7)
    wait(0.3)
    b.eval(f"{MS}.lastMishap = null")
    why = walk_to(b, 7, 221.3, hops=[219.875 - 44 / 48], limit=10)
    ok &= check(why == "" and b.eval(f"!{MS}.lastMishap"), "a hop over it: past", (why, b.eval(f"{MS}.lastMishap")))
    return ok


def scenario_mishaps__lamp(b):
    """The Stardust balcony's stage tech on his ladder at the lamp (row 93, 2026-12-06): stood under the lamp as the tell
    begins, the discharge shocks her (29, her gag `shock`), none on her or two; in the quiet she stands there unharmed;
    beside it, at the three empty seats' ends (226.4 and 227.6 m, under neither bolt), a whole discharge passes her by."""
    b.open("?reset&play&at=lamp7")
    wait(0.4)
    L = f"{MS}.world.movers.find(m => m.def?.id === 'haz_lamp_7')"
    lx = b.eval(f"{L}.def.x")
    ok = check(abs(lx - exact_x(227.0)) < 1 and b.eval(f"{L}.man.texture.key") == "stagetech", "the lamp over the middle seat, he on his ladder", lx)

    def under():
        wait_js(b, f"(m => m.phase({MS}.time.now)[0] === 'tell')({L})", 6)
        b.teleport(lx, D7)

    ok &= both(b, "the lamp's discharge", under, "29", "^gag-shock", within=4, fresh=lambda: (b.open("?reset&play&at=lamp7"), wait(0.4)))
    b.open("?reset&play&at=lamp7")
    wait(0.4)
    wait_js(b, f"(m => {{ const [ph, c] = m.phase({MS}.time.now); return ph === 'quiet' && c < 0.2; }})({L})", 6)
    b.teleport(lx, D7)
    b.eval(f"{MS}.lastMishap = null")
    wait(1.0)
    ok &= check(b.eval(f"{MS}.lastMishap") is None and b.state()["mode"] == "play", "in the quiet she stands under it unharmed", b.eval(f"{MS}.lastMishap"))
    for m in (226.4, 227.6):
        wait_js(b, f"(m => m.phase({MS}.time.now)[0] === 'tell')({L})", 6)
        b.teleport(exact_x(m), D7)
        b.eval(f"{MS}.lastMishap = null")
        wait_js(b, f"(m => m.phase({MS}.time.now)[0] === 'quiet')({L})", 4)
        ok &= check(b.eval(f"{MS}.lastMishap") is None and b.state()["mode"] == "play", f"at {m} m a whole discharge passes her by", b.eval(f"{MS}.lastMishap"))
    return ok


def scenario_mishaps__tarp(b):
    """The boat walkway's tarp (row 78 made over, 2026-12-06): run aft into it while its flap is out, it wraps her head,
    a nuisance (the user: "Drop the respawn"): she is held for its clip and goes on from where it leaves her, no hit, her
    tangerines as they were, no word; the stack is solid: stopped at either end on the floor, hopped onto and stood on;
    jumped over while it is out, the flap is cleared; standing within its reach at rest, the gust waits."""
    T = f"{MS}.world.movers.find(m => m.def?.id === 'haz_tarp_7')"
    fresh = lambda: (b.open("?reset&play&at=tarp7"), wait(0.4))     # noqa: E731
    fresh()
    left = b.eval(f"{T}.def.left")
    ok = check(abs(left + 100 - exact_x(138.6)) < 1 and b.eval(f"{T}.pic.texture.key") == "tarp", "the tarp's stack at 138.6 m", left)
    for n in (0, 2):
        fresh()
        b.eval(f"{MS}.save.tangerines = {n}; {MS}.refreshHud(); {MS}.lastMishap = null; window.__respawns = 0")
        wait_js(b, f"(t => t.state === 'blow' && t.step({MS}.time.now) >= 3)({T})", 8)
        hold_until(b, ["right"], lambda st: b.eval(f"{T}.state") == "gag", 4)
        during = b.eval(f"[{T}.state, {T}.gag.visible, {T}.key, {T}.pic.frame.name === {T}.meta.bare, {MS}.mode, {MS}.player.visible]")
        ok &= check(during[:2] == ["gag", True] and str(during[2]).startswith("wrap") and during[3] and during[4] == "scripted" and not during[5],
                    f"{n} on her: run into its flap, its clip on her, she held, the stack bare", during)
        back = wait_js(b, f"{MS}.mode === 'play' && {T}.state === 'rest'", 5)
        st = b.state()
        want = left - 64 + b.eval(f"{T}.meta.herEnd")
        ok &= check(back and b.eval(f"{MS}.lastMishap") is None and b.eval("window.__respawns || 0") == 0 and abs(st["x"] - want) < 2
                    and st["tangerines"] == n and b.eval(f"{MS}.player.visible") and not b.eval(f"{T}.gag.visible"),
                    f"{n} on her: then she goes on from where it leaves her, no hit, no checkpoint, {n} on her", [st, want])
    # It answers her coming (the user: "really hard to get trapped in this"): run at from any moment of its round, caught.
    caught = []
    for k in range(6):
        fresh()
        wait(0.8 * k)
        hold_until(b, ["right"], lambda st: b.eval(f"{T}.state") == "gag" or st["x"] > left + 90, 4)
        caught.append(b.eval(f"{T}.state") == "gag")
        wait_js(b, f"{MS}.mode === 'play'", 5)
    ok &= check(all(caught), "run at from six moments of its round, caught every time", caught)
    # The stack is solid: stopped at its forward end, and at its aft end coming forward.
    fresh()
    wait_js(b, f"({T}).state === 'rest'", 8)
    b.teleport(left + 80, D7, "promenade")
    hold_until(b, ["right"], lambda st: False, 1.0)
    x = b.state()["x"]
    ok &= check(x < left + 102 and b.state()["y"] == D7, "walked aft into the stack, stopped at its forward end", x)
    b.teleport(left + 290, D7, "promenade")
    hold_until(b, ["left"], lambda st: False, 1.0)
    x = b.state()["x"]
    ok &= check(x > left + 250 and b.state()["y"] == D7, "walked forward into it from aft, stopped at its aft end", x)
    # Hopped onto and stood on.
    b.key("left", True)
    wait(0.05)
    b.tap("space", 0.3)
    wait(0.9)
    b.key("left", False)
    wait(0.5)
    st = b.state()
    ok &= check(st["y"] == D7 - 44 and left + 102 < st["x"] < left + 250, "hopped onto it, she stands on its top", st)
    # Jumped over while it is out: cleared.
    fresh()
    edge = b.eval(f"{T}.edge")
    b.teleport(edge - 70, D7, "promenade")
    wait(0.3)
    wait_js(b, f"(t => t.state === 'blow' && t.step({MS}.time.now) >= 6)({T})", 8)
    b.key("right", True)
    wait(0.12)
    b.tap("space", 0.3)
    wait(1.2)
    b.key("right", False)
    ok &= check(b.eval(f"{T}.state") != "gag" and b.state()["mode"] == "play", "jumped over while it is out, cleared",
                [b.eval(f"{T}.state"), b.state()])
    # Standing within its reach at rest: the gust waits.
    fresh()
    wait_js(b, f"({T}).state === 'rest'", 8)
    b.teleport(edge + 40, D7, "promenade")
    wait(4.0)
    ok &= check(b.eval(f"{T}.state") == "rest", "standing within its reach, the gust waits", b.eval(f"{T}.state"))
    b.teleport(edge - 400, D7, "promenade")
    ok &= check(bool(wait_js(b, f"({T}).state === 'blow'", 5)), "once she has left it (well forward of it), it blows again", b.eval(f"{T}.state"))
    return ok


def scenario_mishaps__jogger(b):
    """The jogger on the promenade (deck 6): 9a she runs into him head-on, 9b he runs into her front, 9c
    into her back, 9d she runs into his back."""
    b.open("?play&at=promenade")
    ok = True
    for want, face, v, his, walking, clip in [("9a", 1, 120, -1, False, "^gags-jog-spin"), ("9b", 1, 0, -1, True, "^gags-jog-bowled"),
                                               ("9c", -1, 0, -1, True, "^gags-jog-shoved"), ("9d", 1, 120, 1, False, "^gag-cart-bounce")]:
        ok &= both(b, f"the jogger ({want})", lambda: touch(b, "haz_jogger", D6, "promenade", face, v, his, walking), want, clip)
    return ok


def scenario_mishaps__breakfast(b):
    """The breakfast round (deck 5): 10a she walks into the stewardess's tray, 10b it meets her back; her
    trolley: 10c over it, 10d back off it (the stewardess just past it), 10e wheeled into her back (the
    built fall); 10f the stewardess, her hands empty."""
    b.open("?play&at=deck5")
    BK = f"{MS}.world.movers.find(m => m.constructor.name === 'Breakfast')"
    y = b.eval(f"{BK}.def.y")
    ok = True

    def bump(face, tray):
        b.eval(f"{BK}.bumpedAt = {MS}.time.now")     # (its own hits held off over the teleport)
        b.teleport(b.eval(f"{BK}.x") - 20, y)
        wait(0.3)
        b.eval(f"(k => {{ const S = {MS}; k.x = S.player.x + 20; k.holding = {str(tray).lower()}; k.giving = false; k.bumpedAt = -1e9;"
               f" S.player.setFlipX({'true' if face < 0 else 'false'}); k.bump(S.player, S.time.now); }})({BK})")

    def trolley(face, v, step, crowded):
        x = b.eval(f"(k => k.cartX - ((k.cart.width - 6) / 2 + {MS}.player.body.width / 2) + 1)({BK})")
        b.eval(f"{BK}.bumpedAt = {MS}.time.now")
        b.teleport(x, y)
        wait(0.3)
        b.eval(f"(k => {{ const S = {MS}; S.player.x = k.cartX - ((k.cart.width - 6) / 2 + S.player.body.width / 2) + 1;"
               f" k.x = k.cartX + {40 if crowded else -200}; k.bumpedAt = -1e9; S.player.setFlipX({'true' if face < 0 else 'false'});"
               f" S.player.body.setVelocityX({v}); k.trolleyHit(S.player, S.time.now, {step}, 1 / 60); }})({BK})")

    ok &= both(b, "the stewardess's tray in front (10a)", lambda: bump(1, True), "10a", "^gag-tray-sit")
    ok &= both(b, "the stewardess's tray at her back (10b)", lambda: bump(-1, True), "10b", "^gag-tray-sit")
    ok &= both(b, "the stewardess, her hands empty (10f)", lambda: bump(1, False), "10f", "^gag-cart-bounce")
    ok &= both(b, "into the trolley, no one past it (10c)", lambda: trolley(1, 120, 0, False), "10c", "^gag-trolley-trip")
    ok &= both(b, "into the trolley, the stewardess past it (10d)", lambda: trolley(1, 120, 0, True), "10d", "^gag-cart-push")
    ok &= both(b, "the trolley wheeled into her back (10e)", lambda: trolley(-1, 0, -2, False), "10e", None)
    return ok


def scenario_mishaps__jet(b):
    """The kid's jet (deck 11, after near-catch 5): 11a in her face, 11b in her back; the wet gag (16's)."""
    b.open("?play&at=jet11&did=bb5")
    L = b.eval(f"{MS}.world.data.lido")
    K = f"{MS}.world.people.byId.npc_kid"
    ok = True

    def squirt(face):
        b.teleport(L["kidA"] + 70, D11)
        wait(0.2)
        b.eval(f"(k => {{ k.x = {L['kidA'] + 190}; k.dir = -1; k.mode = 'patrol'; k.nextSquirt = 0; k.pauseUntil = 0;"
               f" {MS}.player.setFlipX({'true' if face < 0 else 'false'}); }})({K})")

    ok &= both(b, "the kid's jet in her face (11a)", lambda: squirt(1), "11a", "^gags-sprinkler", within=5)
    ok &= both(b, "the kid's jet in her back (11b)", lambda: squirt(-1), "11b", "^gags-sprinkler", within=5)
    return ok


def scenario_mishaps__light(b):
    """The stage's swinging light (deck 6, after near-catch 3): 12a facing it as it comes (9a's spin), 12b
    with her back to it (9c's belly-flop)."""
    b.open("?play&at=light6&did=bb3")
    LT = f"{MS}.world.movers.find(m => m.constructor.name === 'SwingLight')"
    ok = True

    def under(front):
        # (Once the lamp has turned at the aft end of its swing, she stands just forward of the bottom
        # of its arc, facing aft or not: it meets her from aft. Aft of the bottom is the open trap door.)
        cx = b.eval(f"{LT}.def.x")
        end = now() + 8
        while now() < end:
            a = b.eval(f"{LT}.lamp?.x ?? 0")
            wait(1 / 60)
            c = b.eval(f"{LT}.lamp?.x ?? 0")
            if b.eval(f"!!{LT}.lamp?.swinging") and c < a and c > cx + 45:
                break
        b.teleport(cx - 10, D6)
        b.eval(f"{MS}.player.setFlipX({'false' if front else 'true'})")

    ok &= both(b, "the stage's light, facing it (12a)", lambda: under(True), "12a", "^gags-jog-spin", within=3)
    ok &= both(b, "the stage's light at her back (12b)", lambda: under(False), "12b", "^gags-jog-shoved", within=3)
    return ok


def scenario_mishaps__ball(b):
    """The court's balls (deck 12): 14a in her face, 14b on the back of her head."""
    b.open("?play&at=court")
    bl = b.eval(f"{MS}.world.data.topdeck.balls[0]")
    ok = True

    # (The round runs on the game's clock: the shot passes her toward the hoop, the rebound hops back the other way. Placed
    # whenever the page had loaded, the first ball at her was the rebound as often as not, at her back (14b for 14a,
    # 2026-11-28): she is placed as the round starts, the ball still in the player's hands.)
    BL = f"{MS}.world.movers.find(m => m.constructor.name === 'Balls' && m.def.x === {bl['x']})"

    def stand(face):
        wait_js(b, f"(B => B.clock({MS}.time.now) < B.tR - 0.25)({BL})", bl["period"] + 1)
        b.teleport(bl["x"] + 80, D12)
        b.eval(f"{MS}.player.setFlipX({'true' if face < 0 else 'false'})")

    ok &= both(b, "a ball off the hoop, facing it (14a)", lambda: stand(-1), "14a", "^gags-ball-back", within=9)
    ok &= both(b, "a ball off the hoop, her back to it (14b)", lambda: stand(1), "14b", "^gags-ball-front", within=9)
    return ok


def scenario_mishaps__things(b):
    """Met in play from their start places, checked till now by her word alone: the room-service tray (3),
    the drill's boat (15), a sprinkler (16), the towel stack (18)."""
    ok = True

    def run(place, key, extra="", first=None):
        # (A new game for each (`fresh`): the towel stack stays fallen once it has fallen.)
        def act():
            if first:
                first()
            hold_until(b, key, lambda s: s["mode"] != "play", 6)
            b.key(key, False)
        return dict(act=act, fresh=lambda: b.open(f"?play&reset&at={place}{extra}"))

    DR = f"{MS}.world.story.drill"
    lull = lambda: wait_js(b, f"(a => a.idle && a.t > 8.3)({DR}.at({MS}.time.now))", 14)
    # (Deck 9's sprinkler: she sets off as it starts to rain. Waiting for "raining" alone caught the rain's last moment
    # as often as not, by how long the page took to load (its clock sets the sprinkler's phase); she came under it dry
    # and ran on into the swinging door at 159.6 m, 13a: off first, then on, a whole round's room each.)
    SP = f"{MS}.world.movers.filter(m => m.constructor.name === 'Sprinkler').sort((a, c) => Math.abs(a.def.x - {MS}.player.x) - Math.abs(c.def.x - {MS}.player.x))[0]"
    rain = lambda: (wait_js(b, f"(m => m.phase({MS}.time.now) !== 'on')({SP})", 6)
                    and wait_js(b, f"(m => m.phase({MS}.time.now) === 'on')({SP})", 6))
    ok &= both(b, "the room-service tray (3)", want="3", **run("trays10", "right"), clip="^gags-tray-ride", within=6)
    ok &= both(b, "the drill's boat (15)", want="15", **run("drill7", "right", "&cards=all", lull), clip="^drill-drop", within=8)
    ok &= both(b, "deck 9's sprinkler (16)", want="16", **run("sprinkler9", "right", first=rain), clip="^gags-sprinkler", within=8)
    ok &= both(b, "the towel stack (18)", want="18", **run("towels9", "left"), clip="^towels-(run|bury)", within=6)
    return ok


def scenario_mishaps__stretches(b):
    """Part 11's things placed anew (plan-the-rest §7f, 1 to 8), each met in play: the gym's balls (25, and a hop over one); deck 4's towel stack (18) and second
    vacuum (5a), deck 5's red suitcase in the atrium once the lunch is delivered (6a, run into: its own red clips), Bliss's fog (17), the Seven Seas'
    trays before it (3); then the trays gone and the suitcase there once the lunch is delivered."""
    ok = True
    W = f"{MS}.world"

    def run(query, key, first):
        def act():
            first()
            hold_until(b, key, lambda s: s["mode"] != "play", 8)
            b.key(key, False)
        return dict(act=act, fresh=lambda: b.open(f"?play&reset{query}"))

    def at(x, y, west):
        b.teleport(x, y)
        b.eval(f"{MS}.player.setFlipX({'true' if west else 'false'})")
    # (Deck 4's towel steward, 45, walks 172.4 to 180.4 m since deck 4's fill: held at his aft end for this case.)
    held = f"{W}.movers.find(m => m.def?.id === 'haz_towelman_4').people.forEach(p => {{ p.x = {exact_x(180.4)}; p.lookUntil = 0; p.waitUntil = 1e12; }})"
    stack = lambda: (b.eval(held), at(exact_x(169.6) + 150, D4, True))
    # (The second vacuum, coming forward at her.)
    vac = lambda: (b.eval(f"(v => {{ v.sprite.x = {exact_x(237)}; v.dir = -1; }})({MS}.vacuums[1])"), at(exact_x(229), D4, False))
    R = f"{W}.movers.find(m => m.def?.id === 'haz_suitcase_5')"
    case = lambda: (b.eval(f"{R}.phase = Math.PI / 2 - 0.5"),
                    at(b.eval(f"{R}.mid - {R}.half * Math.cos(Math.PI / 2 - 0.5)") + 46, D5, True))
    trays = lambda: at(exact_x(236.4) + 120, D5, True)
    ok &= both(b, "deck 4's towel stack (18)", want="18", **run("&at=deck4-aft", "left", stack), clip="^towels-(run|bury)", within=6)
    ok &= both(b, "deck 4's second vacuum (5a)", want="5a", **run("&at=deck4-aft", "right", vac), clip="^gag-vacuum", within=6)
    ok &= both(b, "deck 5's red suitcase (6a)", want="6a", **run("&did=lunch&at=atrium-floor", "left", case), clip="^gag-redcase", within=6)
    ok &= both(b, "the Seven Seas' trays (3)", want="3", **run("&at=pass5", "left", trays), clip="^gags-tray-ride", within=6)
    # (The gym's purple ball (8), run into as it rolls aft at her: at her front, she trips forward onto her belly, 25a.)
    GB = f"{W}.movers.find(m => m.def?.id === 'haz_gymball_1')"
    gym = lambda: (b.eval(f"{GB}.phase = Math.PI / 2 - 0.5"),
                   at(b.eval(f"{GB}.mid - {GB}.half * Math.cos(Math.PI / 2 - 0.5)") + 46, D11, True))
    ok &= both(b, "the gym's ball, at her front (25a)", want="25a", **run("&at=gym", "left", gym), clip=None, within=6)
    # (Rolled into her back as she stands facing aft, ahead of it: on her bottom, 25b.)
    back = lambda: (b.eval(f"{GB}.phase = Math.PI / 2 - 0.5"),
                    at(b.eval(f"{GB}.mid - {GB}.half * Math.cos(Math.PI / 2 - 0.5)") + 30, D11, False))
    ok &= both(b, "the gym's ball, at her back (25b)", want="25b", act=back, clip=None, within=6, fresh=lambda: b.open("?play&reset&at=gym"))
    # (The night watch (9), deck 10's officers' corridor: his tray, run into going forward to the bridge (3), its clatter
    # opening his door; his door, E at it (23), he in its doorway, shrieking.)
    DN = f"{W}.movers.find(m => m.def?.id === 'haz_dnd_10f')"
    nw_tray = lambda: at(exact_x(48.4) + 60, D10, True)
    ok &= both(b, "the night watch's tray (3)", want="3", **run("", "left", nw_tray), clip="^gags-tray-ride", within=6)
    def nw_door():
        dx = b.eval(f"{DN}.def.x")
        at(dx + 10, D10, True)
        wait(0.3)
        b.tap("e")
    ok &= both(b, "the night watch's door (23)", want="23", act=nw_door, clip="^gags-dnd", within=4, fresh=lambda: b.open("?play&reset"))
    b.open("?play&reset")
    nw_door()
    wait(0.4)
    ok &= check(b.eval(f"(w => !w.gone && w.sprite.visible && /shriek/.test(w.sprite.anims.currentAnim?.key || ''))({DN}.who)"),
                "the night watch in his doorway, shrieking", b.eval(f"(w => [w.gone, w.sprite.visible, w.sprite.anims.currentAnim?.key])({DN}.who)"))
    # (His tray's clatter opens his door: run into it with nothing in her hands.)
    b.open("?play&reset")
    b.eval(f"{MS}.safeUntil = 0")
    nw_tray()
    b.key("left", True)
    opened = wait_js(b, f"{DN}.busy", 4)
    b.key("left", False)
    ok &= check(opened, "his tray's clatter opens his door")
    # (The second round, §7f 11, 15; 13, the Stardust balcony's lamp, taken out 2026-12-05.)
    # The Photo Gallery's three browsers: in the gallery, shuffling, in her way.
    b.open("?play&reset")
    at(exact_x(149.0), D6, False)
    wait(1.5)
    G = b.eval(f"{W}.people.list.filter(p => p.id.startsWith('haz_gallery')).map(p => [p.who, Math.round(p.x), p.blocking])")
    ok &= check(len(G) == 3 and all(exact_x(150.3) <= x <= exact_x(158.8) for _, x, _ in G) and any(bl for *_, bl in G),
                "the gallery's three browsers, between its pillars, in her way", G)
    # Deck 9's officers' corridor (item 8, 2026-12-12: the second robot gone, "one robot is enough"): the waltzing couple
    # 31 to 40 m, the cadets' doors at about 44 and 52 m, the officer's round aft of them, 54 to 70.
    b.teleport(exact_x(40), D9)
    wait(1.0)
    lines = b.eval(f"""(m => ({{ robot: !!m.find(q => q.def?.id === 'haz_robot_9'),
        waltz: (q => q && [q.def.x0, q.def.x1])(m.find(q => q.def?.id === 'haz_waltz_9')),
        planes: (q => q && q.def.doors)(m.find(q => q.def?.id === 'haz_planes_9')),
        officer: (q => [q.def.x0, q.def.x1])(m.find(q => q.def?.id === 'haz_officer_9')) }}))({W}.movers)""")
    ok &= check(not lines["robot"] and lines["waltz"] == [exact_x(31), exact_x(40)] and lines["planes"] == [exact_x(44), exact_x(52)]
                and lines["officer"][0] >= exact_x(54) - 1,
                "deck 9's corridor: no robot, the couple (31 to 40 m), the cadets (44, 52 m), the officer aft of them", lines)
    # (A hop clears a ball: held still in its lane's middle, she runs at the blue one and jumps 40 px short of it.)
    b.open("?play&reset&at=gym")
    GB2 = f"{W}.movers.find(m => m.def?.id === 'haz_gymball_2')"
    b.eval(f"(m => {{ m.parked = true; m.x = m.mid; m.sprite.setX(m.mid); }})({GB2})")
    bx = b.eval(f"{GB2}.x")
    at(bx + 90, D11, True)
    b.eval(f"{MS}.lastMishap = null")
    b.key("left", True)
    hold_until(b, [], lambda st: st["x"] < bx + 40, 3)
    b.key("space", True)
    wait(0.35)
    b.key("space", False)
    hold_until(b, [], lambda st: st["x"] < bx - 50, 3)
    b.key("left", False)
    st = b.state()
    ok &= check(st["x"] < bx - 50 and st["mode"] == "play" and not b.eval(f"{MS}.lastMishap"),
                "the gym's blue ball: a hop clears it", (bx, st, b.eval(f"{MS}.lastMishap?.id")))
    # (Both in their own colours, each turning: its picture changes as it rolls.)
    b.eval(f"{GB2}.parked = false")
    f0 = b.eval(f"[{GB}.sprite.frame.name, {GB2}.sprite.frame.name]")
    wait(0.5)
    f1 = b.eval(f"[{GB}.sprite.frame.name, {GB2}.sprite.frame.name]")
    ok &= check(f0[0].startswith("gym-ball-purple-") and f0[1].startswith("gym-ball-blue-") and f0[0] != f1[0] and f0[1] != f1[1],
                "the gym's balls: purple and blue, each turning as it rolls", (f0, f1))
    # (Bliss's old couple at the twist, where its fog machine was until 2026-12-15: run into, they standing. `region2.bliss`.)
    TW = f"{W}.movers.find(m => m.def?.id === 'haz_twist_6')"
    twist = lambda: (at(exact_x(114.6), D6, False), b.eval(f"(m => {{ m.k = 100; m.graceUntil = m.bouncedAt = 0; }})({TW})"))
    ok &= both(b, "Bliss's old couple at the twist (10f)", want="10f", **run("", "right", twist), clip="^gag-cart-bounce", within=8)
    # (The boat walkway's gull by the drill (6): she lingers by it; with none on her its gag (20), with two it takes one.)
    walk_gull = lambda: (b.teleport(exact_x(181.0) + 20, D7, "promenade"), b.eval(f"{MS}.player.setFlipX(true)"))
    ok &= mishap_hit(b, "the walkway's gull (20)", 0, walk_gull, "20", "^gags-gull", within=14, fresh=lambda: b.open("?play&reset"))
    b.open("?play&reset")
    b.eval(f"{MS}.save.tangerines = 2; {MS}.refreshHud(); {MS}.lastMishap = null; {MS}.safeUntil = 0")
    b.eval(WATCH)
    walk_gull()
    took = wait_js(b, f"{MS}.lastMishap?.id === '20'", 14)
    wait(0.3)
    s = b.state()
    ok &= check(took and s["tangerines"] == 1 and b.eval("window.__respawns") == 0 and b.eval(f"{MS}.loose.all.length") == 0,
                "the walkway's gull, two on her: it takes one, her place kept", (b.eval(f"{MS}.lastMishap?.id"), s))
    # Before the lunch: the trays there, the suitcase not; after it, the other way round.
    b.open("?play&reset&at=pass5")
    T = f"{W}.movers.filter(m => /^haz_trays_5/.test(m.def?.id || ''))"
    ok &= check(b.eval(f"{T}.every(m => !m.gone && m.items[0].visible) && {R}.away && !{R}.sprite.visible"),
                "before the lunch: the Seven Seas' trays lie there, the atrium's suitcase is not there")
    b.eval(f"{MS}.progress.setFlag('lunch')")
    wait(0.3)
    ok &= check(b.eval(f"{T}.every(m => m.gone && !m.items[0].visible) && !{R}.away && {R}.sprite.visible"),
                "once the lunch is delivered: the trays gone, the suitcase rolling")
    ok &= check(b.eval(f"{R}.sprite.frame.name") == "suitcase-rolling-red", "and it is the red one")
    # Splash Academy's kids (the user's "1 and 2", 2026-11-27). The pillow siege: standing at the king's toes, the
    # knight's lob comes down on her head (26, her gag with the pillow on it), none on her and two.
    SG = f"{W}.movers.find(m => m.def?.id === 'haz_siege')"
    def siege():
        b.eval(f"(m => {{ m.holder = 0; m.phase = 'wait'; m.k = 0; m.fly = null; m.lost = false; }})({SG})")
        at(b.eval(f"{SG}.kids[1].x - 14"), D7, True)
    ok &= both(b, "Splash Academy's pillow (26)", want="26", act=siege, clip="^gag-pillow-sit", within=6, fresh=lambda: b.open("?play&reset"))
    # In a jump (the user, 2026-12-07): the pillow on her head from the hit until she lands, then the gag from its frame with it
    # there.
    b.open("?play&reset")
    siege()
    at(exact_x(36.2), D7, True)
    b.eval(f"{MS}.lastMishap = null")
    wait_js(b, f"{SG}.fly && {SG}.fly.u > 0.62 && Math.abs({SG}.pillow.x - {MS}.player.x) < 40", 6)
    b.key("space", True)
    hit = wait_js(b, f"!!{MS}.gagPending", 2)
    b.key("space", False)
    wait(0.15)
    hat = b.eval(f"(h => {{ const p = {MS}.popups.headOf({MS}.player), o = {MS}.worldLayer.list.find(o => o.frame?.name === 'splash-pillow' && o.visible && o.depth > {MS}.player.depth && o.depth < {MS}.player.depth + 0.01);"
                 f" return o && p ? [Math.abs(o.x - p.x), Math.abs(o.y - p.top)] : null; }})()")
    air = b.eval(f"!!{MS}.gagPending")
    f0 = wait_js(b, f"{MS}.worldLayer.list.some(o => o.anims?.currentAnim?.key === 'gag-pillow-sit')", 3)
    at0 = b.eval(f"{MS}.worldLayer.list.find(o => o.anims?.currentAnim?.key === 'gag-pillow-sit')?.anims.currentFrame.index")
    ok &= check(hit and air and hat and hat[0] < 4 and hat[1] < 6 and f0 and at0 >= 3, "the pillow in a jump: on her head until she lands, the gag from there", (hit, air, hat, at0))
    # Tag: in the lane, where the one ahead is running, she is run into (27, the built sit-down).
    TG = f"{W}.movers.find(m => m.def?.id === 'haz_tag')"
    def tag():
        b.eval(f"(m => {{ m.phase = 'chase'; m.frozenUntil = 0; m.hitAt = 0; m.lead = 0; m.kids[0].x = {exact_x(42.0)}; m.kids[0].dir = 1;"
               f" m.kids[1].x = {exact_x(41.5)}; m.kids[1].dir = 1; }})({TG})")
        at(exact_x(43.0), D7, True)
    ok &= both(b, "Splash Academy's tag (27)", want="27", act=tag, clip=None, within=4, fresh=lambda: b.open("?play&reset"))
    # A hop clears a kid: running at the one ahead as he runs at her, she jumps 60 px short of him (the user, 2026-11-27:
    # over one, "it's like I'm hitting some wall above them").
    b.open("?play&reset")
    b.eval(f"(m => {{ m.phase = 'chase'; m.frozenUntil = 0; m.lead = 0; const L = m.kids[0], C = m.kids[1]; L.x = {exact_x(41.9)}; L.dir = 1;"
           f" C.x = {exact_x(41.4)}; C.dir = 1; }})({TG})")
    at(exact_x(44.5), D7, True)
    b.eval(f"{MS}.lastMishap = null")
    b.key("left", True)
    hold_until(b, [], lambda st: st["x"] - b.eval(f"{TG}.kids[0].x") < 60, 3)
    b.key("space", True)
    wait(0.35)
    b.key("space", False)
    hold_until(b, [], lambda st: st["x"] < b.eval(f"{TG}.kids[0].x") - 40 or st["mode"] != "play", 3)
    b.key("left", False)
    ok &= check(b.eval(f"{MS}.lastMishap?.id ?? null") is None, "a hop clears a tag kid running at her", b.eval(f"{MS}.lastMishap"))
    # Her cry near them: tag's two freeze; the siege's nearer one ducks.
    b.open("?play&reset")
    at(exact_x(43.0), D7, True)
    wait(0.5)
    b.eval(f"{MS}.world.shout({MS}.player.x, {MS}.player.y, 'inside')")
    wait(0.2)
    ok &= check(b.eval(f"{TG}.frozenUntil > {MS}.time.now && {TG}.kids.every(p => /freeze/.test(p.sprite.anims.currentAnim?.key || ''))"),
                "her cry by the tag: both freeze like statues")
    at(b.eval(f"{SG}.kids[1].x + 40"), D7, True)
    wait(0.3)
    b.eval(f"{MS}.world.shout({MS}.player.x, {MS}.player.y, 'inside')")
    wait(0.2)
    ok &= check(b.eval(f"{SG}.kids[1].ducking"), "her cry by the king: he ducks")
    # The evening of the catch: all four gone to bed.
    b.eval(f"{MS}.progress.setFlag('catch')")
    wait(0.5)
    ok &= check(b.eval(f"[...{SG}.kids, ...{TG}.kids].every(p => !p.on && !p.sprite.visible)"), "after the catch, all four have gone to bed")
    # On the way home, Bumbot in her arms (a game started at the catch): book 15 is hers with E.
    b.open("?play&reset&did=catch")
    wait(0.5)
    bk = b.eval(f"(t => t && [t.x, t.y])({W}.things.find(t => t.id === 'book_15'))")
    at(bk[0], D7, True)
    wait(0.3)
    b.tap("e")
    wait_js(b, f"{MS}.save.books['15'] === 'held'", 4)
    ok &= check(b.eval(f"{MS}.holding") and b.eval(f"{MS}.save.books['15']") == "held", "with Bumbot in her arms, book 15 is hers with E",
                (b.eval(f"{MS}.holding"), b.eval(f"{MS}.save.books")))
    return ok


def scenario_mishaps__popcorn(b):
    """The theatre's popcorn (part 11's item 12, 2026-11-27): the man with the tub tips it (his clip, the tell), it lies
    on the aisle's floor ahead of him; standing on it or a running jump over it is nothing; running onto it, 1 (the built
    fall), none on her or two. (On the Stardust balcony's first seat since 2026-12-05, deck 7, 204.2 m.)"""
    ok = True
    PC = f"{MS}.world.movers.find(m => m.def?.id === 'haz_popcorn')"
    b.open("?play&reset&at=popcorn7")
    x, half = js(b, f"{PC}.def.x"), js(b, f"{PC}.def.half")
    y = b.state()["y"]
    spill = lambda: js(b, f"(m => {{ m.state = 'idle'; m.at = 0; }})({PC})")
    # (His first tip a second after she is near, `POPCORN.first`: the user, 2026-12-05.)
    told = wait_js(b, f"{PC}.state === 'tell'", 2.5)
    ok &= check(told and js(b, f"{MS}.world.people.byId.amb_audience_3.state") == "acting",
                "he tips his tub a second after she is near: the tell", js(b, f"{PC}.state"))
    ok &= check(wait_js(b, f"{PC}.state === 'spilled'", 3) and js(b, f"{PC}.lying.visible")
                and js(b, f"{MS}.world.people.byId.amb_audience_3.state") == "idle",
                "then the popcorn lies on the floor, he back in his seat")
    b.shot("mishaps-popcorn")
    b.teleport(x, y)
    wait(0.5)
    ok &= check(b.state()["mode"] == "play", "standing on it is nothing", b.state())
    spill()
    wait_js(b, f"{PC}.state === 'spilled'", 3)
    b.teleport(x - half - 60, y)
    wait(0.3)
    hold_until(b, "right", lambda s: s["x"] >= x - half - 14, 3)
    b.hold(["right", "space"], 0.85)
    ok &= check(b.state()["mode"] == "play" and b.state()["x"] > x + half, "nor is a running jump over it", b.state())

    def run_on():
        b.teleport(x - half - 60, y)
        js(b, f"(m => {{ m.state = 'spilled'; m.at = {MS}.time.now + 4000; m.lying.setVisible(true); }})({PC})")
        hold_until(b, "right", lambda s: s["mode"] != "play", 3)
        b.key("right", False)
    return ok & both(b, "the theatre's popcorn (1)", run_on, "1", None, within=4)


def scenario_mishaps__balcony(b):
    """At the sunbather's balcony (deck 8), seen from the rail: 24, her tiptoe, none on her or two."""
    b.open("?play&at=occupied8&cards=all")
    spot = b.state()

    def vault():
        b.teleport(spot["x"], spot["y"], "promenade")
        wait(0.4)
        b.key("left", True)
        hold_until(b, [], lambda s: js(b, "!!window.__ship.partitionAt()"), 3)
        b.tap("space")
        hold_until(b, [], lambda s: s["mode"] != "play", 3)
        b.key("left", False)
        # (She sees him from the rail and goes back; the gag is hers from her own balcony.)
        hold_until(b, [], lambda s: not js(b, "!!window.__ship.bal"), 4)

    return both(b, "the sunbather's balcony (24)", vault, "24", "^gags-dnd-tiptoe", within=4)


def scenario_mishaps__gulls(b):
    """The three gulls (20 to 22): with none on her, a gull on a balcony rail is her gag (20); with two,
    each takes one and she keeps her place: on the rail's balcony, on the funnel's stairway, in a glide."""
    ok = True
    b.open("?play&at=gull9")
    spot = b.state()
    def linger():
        b.teleport(spot["x"], spot["y"], "promenade")

    ok &= mishap_hit(b, "a gull on the rail (20)", 0, linger, "20", "^gags-gull", within=14)

    def took(label, want, act, within):
        b.eval(f"{MS}.save.tangerines = 2; {MS}.refreshHud(); {MS}.lastMishap = null; {MS}.safeUntil = 0")
        b.eval(WATCH)
        act()
        hit = wait_js(b, f"{MS}.lastMishap?.id === '{want}'", within)
        wait(0.3)
        s = b.state()
        return check(hit and s["tangerines"] == 1 and b.eval("window.__respawns") == 0 and b.eval(f"{MS}.loose.all.length") == 0
                     and not any(re.match(HER_GAG, c) for c in b.eval("window.__clips")),
                     f"{label}, two on her: it takes one, no gag, her place kept", (b.eval(f"{MS}.lastMishap?.id"), s, b.eval("window.__clips")))

    ok &= took("a gull on the rail (20)", "20", linger, 14)
    wait_js(b, f"!{MS}.isSafe()", 4)
    # The funnel's stairway: a few steps up in a lull (its own gulls held off), a gull dives at her.
    b.open("?play&at=stairway&cards=all")
    b.eval(f"{MS}.world.story.funnelWind.nextAt = 1e12")
    fn = b.eval(f"{MS}.world.data.funnel")
    b.teleport(fn["foot"][0], fn["foot"][1])
    wait(0.4)
    wait_js(b, f"{MS}.world.story.funnelGusts.phase({MS}.time.now) === 'calm'", 8)
    b.key("up", True)
    hold_until(b, [], lambda s: s["mode"] == "stairs", 3)
    wait(0.3)
    b.key("up", False)
    ok &= check(b.state()["mode"] == "stairs", "on the funnel's stairway", b.state())

    def dive():
        b.eval(f"window.__gull = {MS}.add.image({MS}.player.x + 30, {MS}.player.y - 60, 'tangerine');"
               f" {MS}.scareContact({MS}.player.x + 8, 'funnelgull', {{ snatch: window.__gull }})")

    ok &= took("a funnel gull on the stairway (21)", "21", dive, 2)
    ok &= check(b.state()["mode"] == "stairs", "and she is still on the stairway", b.state())
    # A glide off the balcony forward of the spa, and a crossing gull meets her (the game's own call for
    # it, `scareAir`: the gulls' flight is the finale's, checked there).
    b.open("?play&at=sunset&cards=all")

    def glide():
        b.key("left", True)
        open_parasol(b)
        wait_js(b, f"{MS}.gliding", 3)
        b.eval(f"window.__gull = {MS}.add.image({MS}.player.x - 20, {MS}.player.y - 40, 'tangerine');"
               f" {MS}.scareAir('crossgull', {{ snatch: window.__gull }})")

    ok &= took("a gull across her glide (22)", "22", glide, 6)
    b.key("left", False)
    b.key("space", False)
    return ok


# --- Part 11's third round, deck 5 (plan-the-rest §7f: the lamp, 26, 17, N1, 18, 19, 20, 27, 21) ------------------
def scenario_deck4__fill(b):
    """Deck 4's fill (part 11's third round, step 3b; plan-the-rest §7f "Deck 4 filled"), each thing met through its own
    code: the two lamps (L1, L2); the tourist's bumps (42: bounced, his map each time, then her checkpoint); the minibar stewardess and the towel steward at their doors, each a little open (49, 45);
    the racks of uniforms waded (43); the pillow fight's lob on her head (44, 26); the electrician's discharge (46, her
    shock, 29; nothing in the quiet); the housekeeper run into head on (9a), from behind (9e), into her back (9d), and a
    hop over her clear (47); the skateboard ridden off (48, 3)."""
    S, W = MS, f"{MS}.world"
    mv = lambda mid: f"{W}.movers.find(m => m.def && m.def.id === '{mid}')"
    b.open("?reset&play&at=deck4-aft")
    wait(0.5)
    # L2: the lamp over the theatre trunk's door lights as she passes (L1 moved to deck 5's pantry, 2026-11-30).
    for cp, m in (("cp_4_theatre", 240.2),):
        b.teleport(exact_x(m - 1.2), D4)
        b.hold("right", 0.8)
        ok = check(cp in b.state()["activated"], f"the lamp over the trunk's door at {m} m lights as she passes", b.state()["activated"])
    # 49, 45: at their doors, each a little open.
    for qid, label in (("haz_minibar_4", "the minibar stewardess"), ("haz_towelman_4", "the towel steward")):
        b.teleport(exact_x(160 if qid == "haz_towelman_4" else 70), D4)
        q = f"{mv(qid)}.people[0]"
        ajar = wait_js(b, f"!!{q}.ajarOn && {S}.cabinDoorsDrawn.some(c => c.img.frame.name.includes('ajar') && Math.abs(c.x - {q}.x) < 10)", 20)
        ok &= check(ajar and b.eval(f"{q}.blocking") is False, f"{label} at a door, her back to us, the door a little open", b.eval(f"[{q}.x, {q}.lookUntil, {q}.ajarOn]"))
    # 43: the rail waded at half her speed (the vacuum held at the far end of its round).
    b.eval(f"(v => {{ v.sprite.x = {exact_x(119)}; v.dir = -1; }})({S}.vacuums[0])")
    b.teleport(exact_x(136.3), D4)
    wait(0.3)
    s0 = hold_until(b, "right", lambda st: b.eval(f"{S}.wading") is True, 2)
    vx = b.eval(f"Math.abs({S}.player.body.velocity.x)")
    b.key("right", True); wait(0.2); vx = b.eval(f"Math.abs({S}.player.body.velocity.x)"); b.key("right", False)
    ok &= check(b.eval(f"{S}.wading") is True and 40 < vx < 100, "the racks of uniforms: she wades through at half her speed", (vx, s0))
    b.hold("right", 2.2)        # (two racks since 2026-11-30)
    ok &= check(b.eval(f"{S}.wading") is False, "and walks on as before past it", (b.eval(f"{S}.wading"), b.state()["x"]))

    # 42: the tourist, from his door toward her as she runs forward into him.
    lost = f"{mv('haz_lost_4')}.people[0]"

    def tourist():
        b.eval(f"(p => {{ p.x = {exact_x(25.4)}; p.k = 1; p.goal = p.plan[1].x; p.dir = 1; p.lookUntil = 0; p.waitUntil = 0; {S}.world.people.place(p); }})({lost})")
        b.teleport(exact_x(27.2), D4)
        b.eval(f"{S}.player.setFlipX(true)")
        hold_until(b, "left", lambda st: st["mode"] != "play", 4)

    # (Every bump: his map held out, then her checkpoint, the user, 2026-11-30.)
    b.open("?reset&play&at=deck4")
    wait(0.5)
    for k in (1, 2):
        ok &= mishap_hit(b, f"42: the tourist's bump {k}", 0, tourist, "10f", "^gag-cart-bounce")
        ok &= check(b.eval(f"{lost}.shown") == k, f"42: his map held out to her at bump {k}", b.eval(f"{lost}.shown"))

    # 44: the pillow fight's lob, standing under its way down toward the girl.
    sg = mv("haz_pillows_4")

    def pillow():
        b.eval(f"(m => {{ m.holder = 0; m.phase = 'wait'; m.k = 0; m.fly = null; m.lost = false; }})({sg})")
        x = b.eval(f"(m => m.kids[0].x + 17 + 0.82 * (m.kids[1].x - 13 - m.kids[0].x - 17))({sg})")
        b.teleport(x, D4)
        b.eval(f"{S}.player.setFlipX(true)")

    ok &= both(b, "44: the pillow fight's lob on her head", pillow, "26", "^gag-pillow-sit", within=6, fresh=lambda: (b.open("?reset&play&at=store4"), wait(0.4)))

    # 46: the discharge (stood in its reach as the tell begins); nothing in the quiet.
    bd = mv("haz_board_4")

    def discharge():
        wait_js(b, f"(m => m.phase({S}.time.now)[0] === 'tell')({bd})", 6)
        b.teleport(exact_x(189.9), D4)

    ok &= both(b, "46: the electrician's discharge", discharge, "29", "^gag-shock", within=4, fresh=lambda: (b.open("?reset&play&at=deck4-aft"), wait(0.4)))
    b.open("?reset&play&at=deck4-aft")
    wait(0.4)
    # (From the quiet's start: caught at its end, the next discharge came within the second.)
    wait_js(b, f"(m => {{ const [ph, c] = m.phase({S}.time.now); return ph === 'quiet' && c < 0.2; }})({bd})", 6)
    b.teleport(exact_x(189.9), D4)
    b.eval(f"{S}.lastMishap = null")
    wait(1.0)
    ok &= check(b.eval(f"{S}.lastMishap") is None and b.state()["mode"] == "play", "46: in the quiet she stands in front of him unharmed", b.eval(f"{S}.lastMishap"))

    # 47: the housekeeper on her run aft (east) from her forward door.
    hk = mv("haz_hurry_4")
    runs = f"(m => {{ const [l, t] = m.where({S}.time.now); return l.what === 'run' && l.to === m.def.b && t > 0.4 && t < 0.6; }})({hk})"

    def head_on():
        wait_js(b, runs, 12)
        b.teleport(b.eval(f"{hk}.p.x") + 70, D4)
        b.eval(f"{S}.player.setFlipX(true)")
        hold_until(b, "left", lambda st: st["mode"] != "play", 3)

    def from_behind():
        wait_js(b, runs, 12)
        b.teleport(b.eval(f"{hk}.p.x") + 40, D4)
        b.eval(f"{S}.player.setFlipX(false)")

    def into_her_back():
        wait_js(b, runs, 12)
        b.teleport(b.eval(f"{hk}.p.x") - 60, D4)
        b.eval(f"{S}.player.setFlipX(false)")
        hold_until(b, "right", lambda st: st["mode"] != "play", 3)

    fresh = lambda: (b.open("?reset&play&at=deck4-aft"), wait(0.4))
    ok &= both(b, "47: the housekeeper run into head on", head_on, "9a", "^gags-jog-spin", fresh=fresh)
    ok &= both(b, "47: the housekeeper into her back", from_behind, "9e", "^gags-jog-shoved", fresh=fresh)
    ok &= both(b, "47: she into the housekeeper's back", into_her_back, "9d", "^gag-cart-bounce", fresh=fresh)
    # A hop over her as they meet: clear.
    fresh()
    b.eval(f"{S}.lastMishap = null")
    wait_js(b, runs, 12)
    b.teleport(b.eval(f"{hk}.p.x") + 150, D4)
    b.eval(f"{S}.player.setFlipX(true)")
    b.key("left", True)
    wait_js(b, f"{S}.player.x - {hk}.p.x < 95", 3)
    b.hold("space", 0.4)
    wait(0.6)
    b.key("left", False)
    gone_past = b.eval(f"{S}.player.x < {hk}.p.x")
    ok &= check(b.eval(f"{S}.lastMishap") is None and gone_past, "47: a hop over her heap as they meet: clear", (b.eval(f"{S}.lastMishap"), gone_past))

    # 48: the skateboard, run onto going aft (the housekeeper in at her forward door).
    def board():
        wait_js(b, f"(m => {{ const [l, t] = m.where({S}.time.now); return l.what === 'in' && l.at === m.def.a && t < 0.3; }})({hk})", 12)
        b.teleport(exact_x(211.95), D4)
        b.eval(f"{S}.player.setFlipX(false)")
        hold_until(b, "right", lambda st: st["mode"] != "play", 3)

    ok &= both(b, "48: the skateboard ridden off", board, "3", "^gags-tray", within=4, fresh=fresh)
    return ok


def scenario_region1__photo(b):
    """Deck 5's photo session once the atrium's stairs are open (the user, 2026-12-12): nobody on the staircase; the
    photographer just forward of the screen and the old lady just aft of it, both in her way as they were; in front of
    the screen the flash of its two lamps poses her and shows her photo, and asks nothing of her with a load; at the
    catch the two and the screen are gone (they are on deck 8's stairs for the way home)."""
    S, W = MS, f"{MS}.world"
    P = f"{W}.people.byId"
    b.open("?reset&play&at=atrium-stairs")
    wait(0.5)
    q5, q6 = f"{W}.story.flashOf[1]", f"{W}.story.flashOf[2]"
    b.eval(f"{W}.story.flashOf?.forEach(q => {{ q.at = {S}.time.now + 600000; }})")
    ok = check(b.eval(f"!!{P}.amb_photo_5?.on && !!{P}.amb_posed_5?.on && !{P}.haz_photo_5_1?.sprite.visible && !{P}.haz_posed_5_1?.sprite.visible"),
               "the stairs shut: the two on the staircase, nobody by the screen",
               b.eval(f"[{P}.amb_photo_5?.on, {P}.amb_posed_5?.on, {P}.haz_photo_5_1?.sprite.visible, {P}.haz_posed_5_1?.sprite.visible]"))
    b.eval(f"{S}.progress.open('regions', 2); {S}.progress.open('regions', 3); {W}.refresh()")
    b.teleport(exact_x(85.4), D5)
    wait(0.6)
    there = b.eval(f"[!!{P}.amb_photo_5?.on, !!{P}.amb_posed_5?.on, {P}.haz_photo_5_1.sprite.visible, {P}.haz_posed_5_1.sprite.visible, "
                   f"{P}.haz_photo_5_1.sprite.x, {P}.haz_posed_5_1.sprite.x, {P}.haz_photo_5_1.sprite.flipX, {P}.haz_posed_5_1.sprite.flipX]")
    ok &= check(there == [False, False, True, True, exact_x(87.25), exact_x(89.4167), False, True],
                "the stairs open: nobody on the staircase; the photographer forward of the screen, the lady aft of it, facing each other", there)
    b.eval(f"{S}.lastMishap = null")
    why = walk_to(b, 5, 91.8, hops=[87.25 - 50 / 48, 89.4167 - 50 / 48], limit=12)
    ok &= check(why == "" and b.eval(f"!{S}.lastMishap"), "a hop over the photographer and a hop over the lady, one after the other: past both", (why, b.eval(f"{S}.lastMishap")))

    def into_photographer():
        b.teleport(exact_x(85.75), D5)
        wait(0.3)
        b.key("right", True)
        wait(1.2)
        b.key("right", False)
    ok &= both(b, "run into the photographer (10f)", into_photographer, "10f", "^gag-cart-bounce")
    b.teleport(exact_x(91.9), D5)
    wait(0.3)
    b.eval(f"{W}.carryBox.take('lunch'); {S}.lastMishap = null")
    wait(0.3)
    why = walk_to(b, 5, 85.6, limit=12)
    backs = b.eval(f"[{P}.haz_posed_5_1.aside, {P}.haz_photo_5_1.aside]")
    ok &= check(why == "" and carrying(b) == "lunch", "with the lunch: the lady and the photographer turn their backs and she is by", (why, carrying(b), backs))
    # In front of the screen with the lunch through a flash: nothing asked of her. Then without it: her pose, her photo.
    b.teleport(exact_x(88.375), D5)
    wait(0.3)
    b.eval(f"{q6}.at = {S}.time.now + 500; {q6}.burst = null")
    fired = wait_js(b, f"{q6}.burst != null", 3)
    posed, t0 = False, now()
    while now() - t0 < 1.5:
        wait(0.1)
        posed |= b.eval(f"{S}.mode !== 'play' || ({S}.player.anims.isPlaying && {S}.player.anims.currentAnim?.key === 'her-pose')")
    ok &= check(fired and carrying(b) == "lunch" and not posed, "with the lunch the screen's flash asks nothing of her", (fired, carrying(b), posed))
    b.eval(f"{W}.carryBox.drop()")
    wait(0.3)
    b.eval(f"{q6}.at = {S}.time.now + 500")
    ok &= check(wait_js(b, f"{S}.player.anims.currentAnim && {S}.player.anims.currentAnim.key === 'her-pose'", 3),
                "in front of the screen its flash poses her", b.eval(f"{S}.player.anims.currentAnim?.key"))
    lamps = b.eval(f"(f => f.lamps.map(L => [L.x, f.y - L.up]))({W}.data.flashes[2])")
    ok &= check(lamps == [[exact_x(88.375) - 19, D5 - 34.5], [exact_x(88.375) + 19, D5 - 34.5]] and b.eval(f"{q5}.burst == null"),
                "its light is the screen's two lamps'; the camera's flash up on the stairs is over", (lamps, b.eval(f"{q5}.burst")))
    wait_js(b, f"{S}.mode === 'play'", 6)
    # Its light goes out when she is far from it in one step (a hit's checkpoint): it stayed lit there.
    lit_now = f"(q => (q.fx ?? []).reduce((m, o) => Math.max(m, o.fill.visible ? o.fill.alpha : 0, o.glow.visible ? o.glow.alpha : 0, o.core.visible ? o.core.fillAlpha : 0), 0))({q6})"
    b.teleport(exact_x(86.0), D5)
    wait(0.3)
    b.eval(f"{q6}.at = {S}.time.now + 50; {q6}.burst = null")
    wait_js(b, f"{q6}.burst != null", 3)
    lit = b.eval(lit_now)
    b.teleport(exact_x(86.0), floor_y(7))
    b.advance(2 / 60)
    far = b.eval(lit_now)
    b.teleport(exact_x(86.0), D5)
    wait(0.3)
    ok &= check(lit > 0.5 and far == 0, "the flash's light is out the moment she is two decks away", (lit, far))
    # At the catch they pack up.
    b.eval(f"{S}.progress.setFlag('catch'); {W}.refresh()")
    wait(1.0)
    gone = b.eval(f"[{P}.haz_photo_5_1.sprite.visible, {P}.haz_posed_5_1.sprite.visible, {W}.things?.prop_backdrop?.items?.[0]?.visible ?? null, !!{P}.eve_photo?.on, !!{P}.eve_posed?.on]")
    ok &= check(gone[0] is False and gone[1] is False and gone[3] and gone[4], "at the catch the two are gone from the atrium and stand at deck 8's stairs", gone)
    return ok


def scenario_region1__fill(b):
    """Deck 5's nine new things, each met through its own code: the trunk's lamp; the bag and the wine (solids she
    stands on); the photographer's flash (her pose, nothing with a load, gone at region 3); the two strolling (a
    bounce run into, a turn when she stands in the way, gone after the lunch, the couple then at their rail on deck
    6); the wet floor (a slip run onto wet, nothing standing or dry, gone at region 3); the three at the desk (a
    bounce, her cry, a load let by); the boy's car (a trip, a hop, her cry stops it); La Cucina's flare (singed)."""
    S, W = MS, f"{MS}.world"
    mv = lambda mid: f"{W}.movers.find(m => m.def && m.def.id === '{mid}')"
    b.open("?reset&play&at=atrium-floor")
    wait(0.5)
    s = b.state()
    ok = check(s["y"] == D5 and abs(s["x"] - exact_x(82.9)) < 30 and b.eval(f"{S}.save.tangerines") == 0, "the start place stands clear of the bag and the cafe's tangerine", s)
    # 26, 27: the solids.
    # (The wine's two are crates she breaks since 2026-12-17: their tops over the floor.)
    sol = b.eval(f"[...{W}.solids, ...{W}.breakables].filter(t => /^haz_(bag|wine)_5/.test(t.id)).map(t => [t.id, Math.round(t.zone.x), t.zone.width, t.y - t.zone.body.top])")
    ok &= check(len(sol) == 3 and all(h <= 25 for _, _, _, h in sol), "the bag and the wine stand as things to hop, no taller than a cart", sol)
    # The lamp over the trunk's door: lit by walking past it.
    b.teleport(exact_x(124.2), D5)
    b.hold("right", 0.8)
    ok &= check("cp_5_trunk" in b.state()["activated"], "the lamp over the midships trunk's door lights as she passes", b.state()["activated"])
    # (The pantry's aft door at 191.5 m: its lamp, moved from deck 4's midships trunk, the user, 2026-11-30.)
    b.teleport(exact_x(190.3), D5)
    b.hold("right", 0.8)
    ok &= check(b.state()["activated"] == ["cp_5_pantry"], "the lamp over the pantry's aft door lights as she passes", b.state()["activated"])
    # (Back to the trunk's lamp for the cases below, met walking aft from it.)
    b.eval(f"{S}.reachCheckpoint('cp_5_trunk')")

    # 19: the four along Shore excursions' posters (the user, 2026-11-29: "I thought they were supposed to walk
    # around and admire the pictures"; the man who stood at the desk before among them).
    line = mv("haz_line_5")
    ok &= check(b.eval(f"{line}.people.map(p => p.who)") == ["agent", "line_a", "line_b", "line_c"] and b.eval(f"!{W}.people.byId.amb_agent"),
                "four at the posters, the man who stood at the desk among them", b.eval(f"{line}.people.map(p => p.who)"))
    walker = f"{line}.people[1]"
    still = f"{line}.people.forEach(p => {{ p.lookUntil = {S}.time.now + 600000; p.x = p.stop; }})"        # (everyone at their picture)

    def set_him(goal, dx):
        """The second of them walking to an end of his stretch, set `dx` px from it; the rest at their pictures."""
        b.eval(still)
        b.eval(f"(p => {{ p.lookUntil = 0; p.waitUntil = 0; p.goal = p.{goal}; p.end = p.{goal}; p.x = p.{goal} + ({dx}); }})({walker})")

    def head_on():
        b.teleport(b.eval(f"{walker}.lo") - 90, D5)
        wait(1.2)                                   # (her first second out of nowhere: no bump)
        set_him("lo", 46)
        b.key("right", True)
        wait(0.9)
        b.key("right", False)
    # (The spin is not for one who walks: the user, 2026-11-29.)
    ok &= both(b, "head-on into one walking at her: the bounce, no spin (10f)", head_on, "10f", "^gag-cart-bounce")

    def into_one_stopped():
        b.teleport(b.eval(f"{walker}.lo") - 80, D5)
        wait(1.2)
        set_him("lo", 0)
        b.eval(f"{walker}.waitUntil = {S}.time.now + 600000")       # (he stands at his stretch's end, facing along it)
        b.key("right", True)
        wait(0.9)
        b.key("right", False)
    ok &= both(b, "into one standing at his stretch's end (10f)", into_one_stopped, "10f", "^gag-cart-bounce")
    # At their pictures, their backs to us, they are out of her way: she runs the whole wall.
    b.eval(f"{S}.lastMishap = null")
    b.teleport(exact_x(110.8), D5)
    wait(1.2)
    b.eval(still)
    wait(0.2)
    ok &= check(b.eval(f"{line}.people.every(p => !p.blocking && p.sprite.frame.name == (p.meta.back ?? p.meta.stand))"),
                "at their pictures: their backs to us", b.eval(f"{line}.people.map(p => [p.blocking, p.sprite.frame.name, p.meta.back])"))
    s = hold_until(b, "right", lambda q: q["x"] >= exact_x(123.6), 6)
    ok &= check(s["x"] >= exact_x(123.6) and b.eval(f"!{S}.lastMishap"), "and she passes in front of all four", (s["x"], b.eval(f"{S}.lastMishap")))
    # Her cry: whoever walks turns their back for three seconds. (It costs a tangerine: two on her.)
    b.eval(f"if (!{S}.save.verbs.includes('dash')) {S}.save.verbs.push('dash'); {S}.save.tangerines = 2; {S}.lastMishap = null")
    b.teleport(b.eval(f"{walker}.lo") - 90, D5)
    wait(1.2)
    set_him("lo", 60)
    wait(0.2)
    b.tap("d")
    wait(0.3)
    ok &= check(b.eval(f"!!{walker}.aside && !{walker}.blocking"), "her cry: the one walking at her turns his back", b.eval(f"[{walker}.aside, {walker}.blocking]"))
    # A load: they let it by.
    wait(3.4)
    b.teleport(exact_x(123.6), D5)
    b.eval(f"{W}.carryBox.take('lunch'); {S}.lastMishap = null")
    set_him("hi", -40)
    s = hold_until(b, "left", lambda q: q["x"] <= exact_x(111.0), 7)
    ok &= check(s["x"] <= exact_x(111.0) and carrying(b) == "lunch" and b.eval(f"!{S}.lastMishap"), "with the lunch they turn their backs and let her by",
                (s["x"], carrying(b), b.eval(f"{S}.lastMishap")))
    b.eval(f"{W}.carryBox.drop()")

    # N1: the two strolling.
    st = mv("haz_stroll_5")
    ok &= check(b.eval(f"{st}.people.length") == 2, "two strolling on the atrium floor")
    b.eval(f"{S}.lastMishap = null")
    b.teleport(exact_x(93.6), D5)
    wait(1.5)
    # (Stood in her way a moment, he turns: no bump.)
    b.eval(f"(p => {{ p.dir = -1; p.waitUntil = 0; p.walkUntil = {S}.time.now + 9000; p.x = {S}.player.x + 34; }})({st}.people[0])")
    wait(1.5)
    ok &= check(b.eval(f"{st}.people[0].dir") == 1 and b.eval(f"!{S}.lastMishap"), "one who walks at her standing still stops and turns",
                (b.eval(f"{st}.people[0].dir"), b.eval(f"{S}.lastMishap")))

    def into_stroller():
        b.teleport(exact_x(92.9), D5)
        wait(1.2)
        b.eval(f"(p => {{ p.dir = -1; p.waitUntil = 0; p.walkUntil = {S}.time.now + 9000; p.x = {S}.player.x + 90; }})({st}.people[0])")
        b.key("right", True)
        wait(0.9)
        b.key("right", False)
    ok &= both(b, "head-on into one strolling at her: the bounce, no spin (10f)", into_stroller, "10f", "^gag-cart-bounce")

    # 18: the wet floor. Since 2026-12-18 (plan-the-rest §7l, 2) the puddle the cleaner's mop leaks onto the floor through the midship
    # stairs' open steps, wet for good, under her on their fourth step (the user: "The leak should be beneath her mop"); no rope at their
    # foot, its WET FLOOR at their top on deck 6 only; she does not bounce her.
    mop = mv("haz_mop_5")
    P = f"{W}.people.byId"
    (fx, fy5), _ = flight_feet("stairs-midship-5-6")
    b.teleport(exact_x(108.4), D5)
    wait(0.5)
    cl = b.eval(f"(p => [p.on, p.sprite.x, p.sprite.y, p.dir, p.sprite.anims.currentAnim.key, p.sprite.depth < {S}.DEPTH.player])({P}.amb_clean_5)")
    ropes = b.eval(f"{S}.progress.blockDrawings.filter(d => d.id === 'cleaner').map(d => d.items[0].y)")
    under = b.eval(f"[{mop}.def.x, {mop}.state, {mop}.def.x1 - {mop}.def.x0]")
    ok &= check(cl == [True, fx - 44, fy5 - 36, -1, "people-cleaner-mop-stairs", True] and ropes == [floor_y(6)]
                and abs(under[0] - (fx - 55)) <= 1 and under[1] == "wet" and round(under[2]) == 48 and not b.eval(f"!!{P}.haz_cleaner_5_1"),
                "the cleaner on the midship stairs' fourth step, mopping, behind her; the puddle 48 px under her mop, wet; the rope only at the top",
                (cl, ropes, under))
    b.teleport(fx, D5)
    wait(0.3)
    b.tap("up")
    wait(0.3)
    last, said = b.eval(f"{S}.lastBlocked"), b.eval(f"{S}.alert.visible && {S}.alert.text")
    ok &= check(bool(last) and last["shrug"] and not last["text"] and not said and b.state()["y"] == D5, "up at the cleaner's foot: a shrug, no words", (last, said))

    # Deck 5's aft stairs (§7l, 3, 2026-12-18): the dancers rehearsing on them, he on the second step facing up, she on the fifth facing
    # down, behind her; the rope only at the top; up at the foot, the shrug alone.
    (ax, ay), _ = flight_feet("stairs-aft-5-6")
    b.teleport(ax + 60, D5)
    wait(0.5)
    dn = b.eval(f"['amb_rehearse_him', 'amb_rehearse_her'].map(id => (p => [p.on, p.sprite.x, p.sprite.y, p.dir, p.sprite.anims.currentAnim.key, p.sprite.depth < {S}.DEPTH.player])({P}[id]))")
    ropes = b.eval(f"{S}.progress.blockDrawings.filter(d => d.id === 'rehearsal').map(d => d.items[0].y)")
    b.teleport(ax, D5)
    wait(2.6)       # (a shrug waits 2.5 s after the last, SHRUG.againMs: the cleaner's foot was just tried)
    b.tap("up")
    wait(0.3)
    last = b.eval(f"{S}.lastBlocked")
    said = b.eval(f"{S}.alert.visible && {S}.alert.text")
    ok &= check(dn == [[True, ax - 22, ay - 18, -1, "people-dancer_him-dance", True], [True, ax - 55, ay - 45, 1, "people-dancer_her-dance", True]]
                and ropes == [floor_y(6)] and bool(last) and last["shrug"] and not last["text"] and not said and b.state()["y"] == D5,
                "the dancers rehearse on the aft stairs, facing each other, behind her; the rope only at the top; up at the foot, a shrug, no words", (dn, ropes, last, said))

    def onto_wet():
        b.teleport(exact_x(107.2), D5)
        b.key("left", True)
        wait(0.8)
        b.key("left", False)
    ok &= both(b, "run onto the puddle (1)", onto_wet, "1", None)
    b.eval(f"{S}.lastMishap = null")
    b.teleport(exact_x(105.85), D5)
    wait(1.0)
    ok &= check(not b.eval(f"{S}.lastMishap") and b.state()["mode"] == "play", "standing in it: nothing")
    b.teleport(exact_x(107.6), D5)
    wait(0.3)
    hold_until(b, "left", lambda q: q["x"] <= exact_x(106.3542) + 20, 3)
    b.key("left", True)
    b.key("space", True)
    wait(0.3)
    b.key("space", False)
    s = hold_until(b, "left", lambda q: q["x"] <= exact_x(104.9), 3)
    b.key("left", False)
    ok &= check(not b.eval(f"{S}.lastMishap") and s["x"] <= exact_x(104.9), "a jump over it: nothing", b.eval(f"{S}.lastMishap"))

    # Those who stood there and did nothing stand in her way (the user, 2026-11-29): the Seven Seas' host (the cleaner too until 2026-12-18).
    # Over their heads she is clear; run into, 10f; a load near and they turn their backs.
    # (The photographer and the one he photographs are off the floor since 2026-12-12, the user: on the double
    # staircase's two arms, he on the forward one, the wedding's bride on the aft one, each on its sixth step, behind
    # the near balustrade; the floor under them is a free walk.)
    P = f"{W}.people.byId"
    ok &= check(b.eval(f"!{P}.amb_poser_him && !{P}.amb_poser_her && !{P}.haz_posed_5_1.sprite.visible && !{P}.haz_photo_5_1.sprite.visible"),
                "the photographer and the lady are off the floor, the gentleman is gone")
    on_arms = b.eval(f"""(() => {{ const sh = {S}.shoe, D = {S}.DEPTH; return [['amb_photo_5', -1, 'photographer'], ['amb_posed_5', 1, 'wed_bride']].map(([id, d, who]) => {{
        const p = {P}[id], q = sh.point({{ seg: 'arm', d, u: 6 }});
        return !!p?.on && p.who === who && Math.abs(p.sprite.x - q.x) <= 1 && p.sprite.y === q.y + 1 && p.sprite.depth === D.onFrontStairs && p.sprite.flipX === (d > 0); }}); }})()""")
    ok &= check(on_arms == [True, True], "the photographer on the forward arm's sixth step and the bride on the aft arm's, facing each other, behind the near balustrade", on_arms)
    b.eval(f"{W}.story.flashOf?.forEach(q => {{ q.at = {S}.time.now + 60000; }})")
    b.teleport(exact_x(85.9), D5)
    wait(0.4)
    b.eval(f"{S}.lastMishap = null")
    why = walk_to(b, 5, 91.8, limit=12)
    ok &= check(why == "" and b.eval(f"!{S}.lastMishap"), "past the screen to the staircase's foot: a free walk", (why, b.eval(f"{S}.lastMishap")))
    b.teleport(exact_x(102.9), D5)
    wait_js(b, f"{mop}.state === 'dry' && {mop}.phase({S}.time.now)[1] < 0.2", 9)
    b.eval(f"{S}.lastMishap = null")
    why = walk_to(b, 5, 107.6, hops=[106.1 - 50 / 48], limit=12)
    ok &= check(why == "" and b.eval(f"!{S}.lastMishap"), "her floor dry: over it and a hop over the cleaner", (why, b.eval(f"{S}.lastMishap")))
    b.teleport(exact_x(91.9), D5)
    wait(0.3)
    b.eval(f"{W}.carryBox.take('lunch'); {S}.lastMishap = null")
    wait(0.3)
    why = walk_to(b, 5, 86.6, limit=12)
    ok &= check(why == "" and carrying(b) == "lunch", "with the lunch: from the staircase's foot past the screen, nothing in her way", (why, carrying(b)))
    b.eval(f"{W}.carryBox.drop()")
    b.eval(f"{W}.story.flashOf?.forEach(q => {{ q.at = {S}.time.now + 1500; }})")
    # The Seven Seas' host, the same (the user: "Yes, the host is an obstacle too").
    b.teleport(exact_x(203.2), D5)
    wait(0.4)
    b.eval(f"{S}.lastMishap = null")
    why = walk_to(b, 5, 207.0, hops=[205.3 - 50 / 48], limit=10)
    ok &= check(why == "" and b.eval(f"!{S}.lastMishap") and b.eval(f"!{P}.amb_host && !!{P}.haz_host_5_1?.on"),
                "a hop over the Seven Seas' host", (why, b.eval(f"{S}.lastMishap")))

    def into_host():
        b.teleport(exact_x(203.8), D5)
        wait(0.3)
        b.key("right", True)
        wait(1.2)
        b.key("right", False)
    ok &= both(b, "run into the host (10f)", into_host, "10f", "^gag-cart-bounce")

    # Restaurant Reservations' two, talking forward of the desk (the user, 2026-11-29: "Make them obstacles, but place
    # them so that I can pass them"): one hop over the two; run into, 10f; a load and they turn their backs.
    # (Her husband held at his round's forward end: she starts inside his round, 134.4 to 137.2 m, and where he was by
    # then was by chance; two runs in three, six at a time, he bounced her on her way to the two. The pair's test was
    # written before he was placed.)
    b.eval(f"(q => {{ const p = q.people[0]; p.x = p.lo; p.dir = -1; p.walkUntil = 0; p.waitUntil = {S}.time.now + 600000; }})({mv('haz_pacer_5')})")
    b.teleport(exact_x(136.4), D5)
    wait(0.4)
    b.eval(f"{S}.lastMishap = null")
    why = walk_to(b, 5, 141.0, hops=[139.0 - 56 / 48], limit=10)
    two = b.eval(f"[{P}.haz_talk_5_1.x, {P}.haz_talk_5_2.x, {P}.haz_talk_5_1.dir, {P}.haz_talk_5_2.dir]")
    ok &= check(why == "" and b.eval(f"!{S}.lastMishap") and two[1] - two[0] == 24 and two[2] == 1 and two[3] == -1,
                "the wife and the clerk face each other 24 px apart: one hop over the two", (why, two, b.eval(f"{S}.lastMishap")))
    b.teleport(exact_x(141.6), D5)
    wait(0.3)
    b.eval(f"{W}.carryBox.take('lunch'); {S}.lastMishap = null")
    wait(0.3)
    why = walk_to(b, 5, 137.0, limit=10)
    ok &= check(why == "" and carrying(b) == "lunch", "with the lunch: they turn their backs and she is by", (why, carrying(b)))
    b.eval(f"{W}.carryBox.drop()")

    # 35, her husband pacing with his phone, forward of the two: walking he bounces her (head-on, 9a); over his head she
    # is clear; a load and he turns his back.
    pac = mv("haz_pacer_5")
    ok &= check(b.eval(f"(q => q.people.length === 1 && q.people[0].lo === q.def.x0 && Math.round(q.people[0].hi - q.people[0].lo) === 134)({pac})"),
                "he paces 134 px, from 134.4 m", b.eval(f"(p => [p.lo, p.hi])({pac}.people[0])"))

    def at(x, way, walking=True):
        b.eval(f"(q => {{ const p = q.people[0], t = {S}.time.now; p.x = {x}; p.dir = {way}; p.waitUntil = {'0' if walking else 't + 600000'};"
               f" p.walkUntil = {'t + 600000' if walking else '0'}; }})({pac})")

    def into_pacer():
        b.teleport(exact_x(133.2), D5)
        at(exact_x(136.6), -1)
        wait(0.2)
        at(exact_x(136.6), -1)
        b.key("right", True)
        wait(1.4)
        b.key("right", False)
    ok &= both(b, "head-on into the husband as he paces at her: the bounce, no spin (10f)", into_pacer, "10f", "^gag-cart-bounce")
    b.teleport(exact_x(133.2), D5)
    at(exact_x(135.8), 1, walking=False)
    wait(0.3)
    at(exact_x(135.8), 1, walking=False)
    b.eval(f"{S}.lastMishap = null")
    why = walk_to(b, 5, 137.6, hops=[135.8 - 54 / 48], limit=8)
    ok &= check(why == "" and b.eval(f"!{S}.lastMishap"), "a hop over him standing: past", (why, b.eval(f"{S}.lastMishap")))

    # 37: the ice swan's puddle (the wet floor's code, wet for good).
    pud = mv("haz_puddle_5")

    def onto_puddle():
        b.teleport(exact_x(175.6), D5)
        wait(0.3)
        b.key("right", True)
        wait(0.9)
        b.key("right", False)
    ok &= both(b, "run onto the swan's puddle (1)", onto_puddle, "1", None)
    b.teleport(exact_x(175.6), D5)
    wait(0.3)
    b.eval(f"{S}.lastMishap = null")
    why = walk_to(b, 5, 178.6, hops=[177.3 - 44 / 48], limit=10)
    ok &= check(why == "" and b.eval(f"!{S}.lastMishap") and b.eval(f"{pud}.state") == "wet", "hopped: nothing; it never dries", (why, b.eval(f"{pud}.state")))

    # 17: the flash. (Since 2026-12-12 only to be seen, on the photographer's camera up on the staircase, the user:
    # "This is for the scene to look more live, it doesn't do anything else". In front of the screen, through two of
    # its flashes: no pose, no photo.)
    b.teleport(exact_x(88.375), D5)
    q5 = f"{W}.story.flashOf[1]"
    b.eval(f"{q5}.at = {S}.time.now + 500; {q5}.burst = null")
    fired = wait_js(b, f"{q5}.burst != null", 3)
    posed, t0 = False, now()
    while now() - t0 < 7.5:
        wait(0.1)
        posed |= b.eval(f"{S}.mode !== 'play' || ({S}.player.anims.isPlaying && {S}.player.anims.currentAnim?.key === 'her-pose')")
    lamp = b.eval(f"(f => [f.show, f.lamps[0].x, f.y - f.lamps[0].up])({W}.data.flashes[1])")
    cam = b.eval(f"(p => [p.sprite.x + 14, p.sprite.y - 56])({P}.amb_photo_5)")
    ok &= check(fired and not posed and lamp == [True] + cam, "the photographer's flash goes off at his camera on the stairs and asks nothing of her in front of the screen", (fired, posed, lamp, cam))

    # 20: the boy's car.
    car = mv("haz_car_5")
    ok &= check(b.eval(f"!!{W}.people.byId.amb_rc_boy?.on"), "the boy with his remote stands by the map")

    def in_the_lane():
        b.teleport(exact_x(129.8), D5)
        # (Its run from its aft end at her, she facing it: whenever the page was loaded.)
        b.eval(f"(c => {{ c.x = c.def.x1; c.way = -1; c.haltUntil = 0; {S}.player.setFlipX(false); }})({car})")
    ok &= both(b, "the car drives into her front (25a)", in_the_lane, "25a", None, within=6)
    b.eval(f"{S}.lastMishap = null; {S}.save.tangerines = 2")
    b.teleport(exact_x(126.6), D5)
    wait(1.2)
    b.tap("d")
    wait(0.2)
    x0 = b.eval(f"{car}.x")
    wait(1.0)
    ok &= check(b.eval(f"{car}.x") == x0, "her cry: the car stands", (x0, b.eval(f"{car}.x")))

    # 36: La Cucina's wheel of parmesan, rolling with the ship (the balls' code, its own pictures and size).
    wheel = mv("haz_wheel_5")
    ok &= check(b.eval(f"(m => m.sprite.frame.name.startsWith('cheese-wheel-') && m.hop === 14 && m.sprite.width === 20)({wheel})"),
                "the wheel: its own sixteen pictures, 20 px across, 14 px high for her", b.eval(f"(m => [m.sprite.frame.name, m.hop, m.sprite.width])({wheel})"))
    names = set()
    b.teleport(exact_x(166.5), D5)
    for _ in range(24):
        wait(0.2)
        names.add(b.eval(f"{wheel}.sprite.frame.name"))
    ok &= check(len(names) >= 8, "it turns as it rolls: its pictures in turn", sorted(names))

    def wheel_at_her():
        b.teleport(exact_x(162.0), D5)
        # (Rolling aft at her front from the middle of its roll, she facing it.)
        b.eval(f"(m => {{ m.phase = Math.PI * 0.35; {S}.player.setFlipX(true); }})({wheel})")
    ok &= both(b, "the wheel rolls into her front (25a)", wheel_at_her, "25a", None, within=6)

    # 21: La Cucina's flare.
    fl = f"{W}.movers.find(m => m.def && m.def.id === 'haz_flare_5')"
    ok &= check(b.eval(f"!!{fl}") and b.eval(f"!!{W}.people.byId.amb_cucina_waiter?.on"), "La Cucina's waiter at his trolley, his pan a flare")

    def into_the_flame():
        b.teleport(exact_x(152.5), D5)
        # (Its own clock held off and its lull over: the flare that meets her is the one her coming starts.)
        b.eval(f"(f => {{ f.next = {S}.time.now + 600000; f.coolUntil = 0; f.hitAt = 0; }})({fl})")
        wait(0.4)
        b.key("right", True)
        wait_js(b, f"{S}.mode !== 'play' || {S}.player.x > {exact_x(161)}", 6)
        b.key("right", False)
    ok &= both(b, "run at the pan as it flares (19)", into_the_flame, "19", "^gags-flare", within=8)

    # After the lunch: the strollers gone from deck 5, the couple at their rail on deck 6. At region 3: the flash and
    # the wet floor gone with the photographer and the cleaner.
    b.eval(f"{S}.progress.setFlag('lunch')")
    b.teleport(exact_x(92.0), D5)
    wait(0.6)
    ok &= check(b.eval(f"{st}.people.every(p => !p.sprite.visible)") and b.eval(f"{W}.people.byId.haz_couple_6_1.on && {W}.people.byId.haz_couple_6_2.on"),
                "once the lunch is delivered the two are at their rail on deck 6", b.eval(f"[{W}.people.byId.haz_couple_6_1.on, {st}.people.map(p => p.sprite.visible)]"))
    b.eval(f"{S}.progress.open('regions', 2); {S}.progress.open('regions', 3); {W}.refresh()")
    b.teleport(exact_x(104.5), D5)
    wait(0.6)
    ok &= check(not b.eval(f"{mop}.g.visible"), "at region 3 the cleaner and her wet floor are gone")
    return ok


# --- Every room of the plan holds her from wall to wall ----------------------------------------------------------
def scenario_rooms(b):
    """In each of the plan's rooms she runs to its aft wall and to its forward one and is still on its floor (the user,
    2026-11-29: "there's a hole in the floor": the galley's last 0.7 m lies over the deck's end wall, whose floor tiles
    had no face to stand on, and she fell out of the room 0.8 m aft of its door; `roomFloor` in the ship scene). She is
    set in the room by hand at its door, nothing touching her; what stands in a room may stop her short of a wall, a
    fall may not."""
    S = MS
    b.open("?reset&play")
    b.eval(WATCH)
    b.eval(f"{S}.scareContact = () => null")
    rooms = b.eval(f"Object.values({S}.world.rooms).filter(r => r.def).map(r => ({{ id: r.def.id, x0: r.def.x0, w: r.def.width, floor: r.floor,"
                   f" door: r.def.doors[0].x, stop: r.def.mirror ?? 20 }}))")
    ok = check(len(rooms) >= 22, "the plan's rooms", len(rooms))
    for r in rooms:
        ends = {}
        for key, wall in (("right", r["x0"] + r["w"] - 20), ("left", r["x0"] + r["stop"])):
            b.teleport(r["door"], r["floor"], r["id"])
            b.eval("window.__respawns = 0")
            b.key(key, True)
            still, s = 0, her(b)
            for _ in range(160):                # (8 s: the longest room is 10 m)
                wait(0.05)
                q = her(b)
                still = still + 1 if abs(q["x"] - s["x"]) < 0.5 and q["mode"] == "play" else 0
                s = q
                if still >= 8 or q["route"] != r["id"] or b.eval("window.__respawns"):
                    break
            b.key(key, False)
            fell = b.eval("window.__respawns") > 0 or s["y"] > r["floor"] + 1
            ends[key] = (round(s["x"] - wall), s["route"], "FELL" if fell else "on its floor")
            # (A way out of the room she ran into is no fall: a balcony's door, a duct's mouth.)
            wait_js(b, f"{S}.mode === 'play'", 12)
        ok &= check(all(e[2] == "on its floor" for e in ends.values()), f"{r['id']}: to its aft wall and to its forward one, on its floor",
                    {k: v for k, v in ends.items()})
    return ok


# --- The loads' ways, walked as a player walks them (plan-the-rest §7f, the third round's test 2) -----------------
# The user's first condition (2026-11-28): "The current delivery paths are not broken by unpassable obstacles (she
# cannot jump high when loaded, for example)". From the moment the load is in her hands every step is a real key:
# `walk_to` runs, opens the doors across the deck with E, hops at the take-offs given (each found by
# `tools/walk.py sweep` with that load), waits where a player would wait and cries "Excuse me!!!" at whoever walks at
# her; it fails where she is hit, loses the load or is stopped. **A new thing on a load's way adds its line here.**
# (A take-off is seen up to a twentieth of a second late, 7 px at her run: each is set that much early in its window.)
HOP = 44 / 48       # a load's hop over a lot of plates: 28 to 52 px short of its middle clears it (swept, 2026-11-29)
ONTO = 34 / 48      # ... and onto a standing cart: 12 to 44 px short of its middle
PUDDLE = 35 / 48    # ... and over the cleaner's puddle (48 px) on deck 5: 26 to 44 px short of its middle (swept, 2026-12-18)
OVER = 36 / 48      # ... and over the stage's open hatch, 20 px wide: her hop with a load is 61 px long


def scenario_loads(b):
    """1, the lunch (region 1): from the Seven Seas' pass along deck 5 to the forward stairs, down them, to the gangway
    officer. On the way: three lots of plates (a hop each), the waiter ("Excuse me!!!"), seven doors, part 11's third
    round on deck 5 (below), the porter by the officer (a wait)."""
    S = MS
    b.open("?reset&play")
    go(b, 5, 244)
    b.hold("right", 1.6)
    ok = check(wait_flag(b, "bb1"), "near-catch 1 played: the lunch hers to take, the dash learned")
    why = walk_to(b, 5, 249.1)
    b.tap("e")
    wait(0.4)
    ok &= check(why == "" and carrying(b) == "lunch", "the lunch in her hands, taken by E", (why, carrying(b)))
    plates = sorted(b.eval(f"{S}.world.movers.filter(m => m.def && /^haz_trays_5/.test(m.def.id)).map(m => m.def.x)"), reverse=True)
    _, (hx, hy) = flight_feet("stairs-forward-4-5")
    # Part 11's third round, deck 5, in the order she meets them going forward: La Cucina's flare (she waits aft of it
    # for the lull after a flame, and is through before the next), the wine (onto it), the boy's car (she waits for it
    # to come at her and hops it), the three at the desk and the two strolling (they turn their backs), the wet floor
    # (since 2026-12-18 the puddle under the cleaner's mop, hopped: 26 to 44 px short of its middle clears it, swept), the flash (nothing with a load), the bag (onto it).
    mv = lambda mid: f"{S}.world.movers.find(m => m.def && m.def.id === '{mid}')"
    solid = lambda sid: (b.eval(f"[...{S}.world.solids, ...{S}.world.breakables].find(t => t.id === '{sid}').zone.x") - 480) / 48
    fl, car, mop, wheel = mv("haz_flare_5"), mv("haz_car_5"), mv("haz_mop_5"), mv("haz_wheel_5")
    lull = f"(f => f.phase({S}.time.now)[0] === 'calm' && {S}.time.now < f.coolUntil - 2000)({fl})"      # (within half a second of a flame's end: the next is 2.1 s after it)
    # (The wheel of parmesan: she waits aft of its roll for it to be coming at her, in the forward half, and hops it.)
    rolling = f"(m => Math.sin(m.phase) > 0.3 && m.x < m.mid)({wheel})"
    coming = f"(c => c.way > 0 && {S}.time.now >= c.haltUntil && c.x > {exact_x(128.6)} && c.x < {exact_x(130.6)})({car})"
    why = walk_to(b, 5, (hx + 4 - 480) / 48, limit=240, excuse=["haz_waiter"],
                  hops=[(x - 480) / 48 + HOP for x in plates] + [solid("haz_wine_5") + ONTO, solid("haz_bag_5") + ONTO, solid("haz_linen_5") + ONTO,
                        177.3 + HOP, 105.8542 + PUDDLE],
                  waits=[(164.6, rolling, 14), (160.9, lull, 20), (132.9, coming, 20)], live_hops=[(f"{car}.x", 44), (f"{wheel}.x", 40)])
    ok &= check(why == "" and carrying(b) == "lunch",
                "the lunch along deck 5 to the forward stairs' head: the plates hopped, the waiter asked aside, the flame waited out, onto the wine, "
                "the car hopped, the line and the strollers letting her by, the puddle hopped, onto the bag", why)
    ok &= check(stairs_to(b, 4, at=hx) and carrying(b) == "lunch", "down the forward stairs with it", her(b))
    # (The porter's round ends 1.6 m short of the officer: she waits by the door for him to be on his way forward.)
    porter = f"(p => p.dir < 0 && p.x < {exact_x(61)})({S}.world.people.byId.haz_porter)"
    why = walk_to(b, 4, 66.3, waits=[(72.5, porter, 40)], limit=60)
    ok &= check(why == "" and carrying(b) == "lunch", "along deck 4 to the officer, the porter waited out", why)
    b.tap("e")
    end = now() + 14
    while now() < end and "deck" not in save_list(b, "cards"):
        wait(0.2)
    ok &= check("deck" in save_list(b, "cards") and carrying(b) is None, "his lunch delivered: the Deck card", (save_list(b, "cards"), carrying(b), her(b)))
    return ok


def scenario_loads__midship(b):
    """1b, the lunch by its second way (the user, 2026-11-29: "at least two ways should still be manageable"): down the
    midship stairs and forward along deck 4 to the gangway's officer. On the way: the dog's lead (a hop where it sags),
    the cart at 90 m (onto it), the water crates (onto them), the bags by the lift (onto them), the porter (a wait).
    (The third way, down the aft stairs: `loads.aft`, open since 2026-11-29.)"""
    S = MS
    b.open("?reset&play&at=pass5&did=bb1", start=None)
    wait(1.0)
    why = walk_to(b, 5, 249.1)
    b.tap("e")
    wait(0.4)
    ok = check(why == "" and carrying(b) == "lunch", "the lunch in her hands", (why, carrying(b)))
    (fx, fy), (hx, hy) = flight_feet("stairs-midship-4-5")
    b.teleport(hx + 30, D5)
    wait(0.5)
    why = walk_to(b, 5, (hx + 4 - 480) / 48, limit=20)
    ok &= check(why == "" and stairs_to(b, 4, at=hx) and carrying(b) == "lunch", "down the midship stairs with it", (why, her(b)))
    dog = f"{S}.world.movers.find(m => m.def?.id === 'haz_dog_4')"
    solid = lambda sid: (b.eval(f"{S}.world.solids.find(t => t.id === '{sid}').zone.x") - 480) / 48
    porter = f"(p => p.dir < 0 && p.x < {exact_x(61)})({S}.world.people.byId.haz_porter)"
    why = walk_to(b, 4, 66.3, hops=[solid("haz_cart_4_90") + ONTO, solid("haz_water_4") + ONTO, solid("haz_bags_4") + ONTO],
                  waits=[(72.5, porter, 40)], live_hops=[(f"({dog}.sag()?.x ?? -9999)", 30)], limit=90)
    ok &= check(why == "" and carrying(b) == "lunch",
                "along deck 4 to the officer: the lead hopped, onto the cart, the water and the bags, the porter waited out", why)
    b.tap("e")
    end = now() + 14
    while now() < end and "deck" not in save_list(b, "cards"):
        wait(0.2)
    ok &= check("deck" in save_list(b, "cards") and carrying(b) is None, "his lunch delivered: the Deck card", (save_list(b, "cards"), carrying(b)))
    return ok


def scenario_loads__pillows(b):
    """Deck 4's two pillows under the feather's shelf, in the laundry cart's place (F8, the user's play, 2026-11-29:
    "Let's replace the cart with something low she can low-hop over"; "Make a low stack of two pillows instead"): with
    the lunch, going forward under the shelf, onto them once clear of it and off; going aft the same. (The cart, 44 px,
    stopped every take-off.) The whole way down the aft stairs: `loads.aft`."""
    S = MS
    b.open("?reset&play&at=deck4-aft&did=bb1", start=None)
    wait(1.0)
    # (The vacuum that crosses this stretch held forward of it: the pillows are what is measured.)
    b.eval(f"(v => {{ v.minX = {exact_x(119)}; v.maxX = {exact_x(124)}; v.sprite.x = {exact_x(120)}; }})({S}.vacuums[0])")
    at = (b.eval(f"{S}.world.solids.find(t => t.id === 'climb_0').zone.x") - 480) / 48
    frame = b.eval(f"{S}.world.solids.find(t => t.id === 'climb_0').items[0].frame.name")
    ok = check(frame == "pillow-pair" and abs(at - 145.0) < 0.05, "two pillows stand where the laundry cart stood", (frame, at))
    b.eval(f"{S}.world.carryBox.take('lunch')")
    b.teleport(exact_x(149.5), D4)
    wait(0.6)
    why = walk_to(b, 4, 142.6, hops=[at + ONTO], limit=12)
    ok &= check(why == "" and carrying(b) == "lunch", "the lunch going forward: under the shelf, onto the pillows and off", (why, carrying(b)))
    why = walk_to(b, 4, 149.5, hops=[at - ONTO], limit=12)
    ok &= check(why == "" and carrying(b) == "lunch", "and going aft", (why, carrying(b)))
    b.eval(f"{S}.world.carryBox.drop()")
    return ok


def scenario_loads__aft(b):
    """1c, the lunch by its third way, open since the user's play of 2026-11-29 (F8: two pillows in the laundry cart's
    place; the lady in her bathrobe turns her back to a load): down the aft stairs and forward along deck 4 to the
    gangway's officer. On the way: the towel trolley (onto it), the towel stack (a stop 1.6 m short: it falls in front
    of her), the two pillows under the feather's shelf (onto them once clear of the shelf), the robot vacuum (a wait by
    the pillows until it comes at her, then a hop), the lady in her bathrobe (her back turned), and from the midship
    stairs on as `loads.midship`: the dog's lead, the cart, the water, the bags, the porter."""
    S = MS
    b.open("?reset&play&at=pass5&did=bb1", start=None)
    wait(1.0)
    why = walk_to(b, 5, 249.1)
    b.tap("e")
    wait(0.4)
    ok = check(why == "" and carrying(b) == "lunch", "the lunch in her hands", (why, carrying(b)))
    (fx, fy), (hx, hy) = flight_feet("stairs-aft-4-5")
    b.teleport(hx + 30, D5)
    wait(0.5)
    why = walk_to(b, 5, (hx + 4 - 480) / 48, limit=20)
    ok &= check(why == "" and stairs_to(b, 4, at=hx) and carrying(b) == "lunch", "down the aft stairs with it", (why, her(b)))
    solid = lambda sid: (b.eval(f"{S}.world.solids.find(t => t.id === '{sid}').zone.x") - 480) / 48
    stack = f"{S}.world.movers.find(m => m.def && m.def.id === 'haz_towels_4')"
    vac, dog = f"{S}.vacuums[0]", f"{S}.world.movers.find(m => m.def?.id === 'haz_dog_4')"
    pillows = solid("climb_0")
    # (Deck 4's fill: the electrician's discharge waited out from aft of it, set off as it goes quiet, 46; the towel
    # steward turns his back to the lunch, 45; the pillow fight let land at a kid's toes, then past, 44; the rail of
    # uniforms waded, 43.)
    board = f"(m => {{ const [ph, c] = m.phase({S}.time.now); return ph === 'quiet' && c < 0.3; }})({S}.world.movers.find(m => m.def?.id === 'haz_board_4'))"
    siege = f"(m => m.phase === 'wait' && !m.fly && m.k < 0.2)({S}.world.movers.find(m => m.def?.id === 'haz_pillows_4'))"
    why = walk_to(b, 4, pillows - 0.75, hops=[solid("haz_cart_4_182") + ONTO, pillows + ONTO],
                  waits=[(191.4, board, 10), (171.2, f"{stack}.state === 'down'", 10), (156.6, siege, 12)], limit=80)
    ok &= check(why == "" and carrying(b) == "lunch", "to the pillows: the discharge waited out, onto the trolley, the towel stack let fall in front of her, the steward's back turned, the pillow fight let land, onto the pillows and off", why)
    # (The vacuum's round ends a metre forward of here: she waits for it to come at her, and hops it as it does.)
    coming = f"(v => v.dir > 0 && {S}.player.x - v.sprite.x > 70 && {S}.player.x - v.sprite.x < 260)({vac})"
    ok &= check(wait_js(b, coming, 40), "by the pillows she waits for the vacuum to come at her", b.eval(f"[{vac}.sprite.x, {vac}.dir, {S}.player.x]"))
    robe = f"{S}.world.people.byId.haz_robe_4_1"
    why = walk_to(b, 4, 130.8, live_hops=[(f"{vac}.sprite.x", 44)], limit=30)
    turned = b.eval(f"(p => [p.aside, p.blocking, String(p.sprite.frame.name) === String(p.meta.back)])({robe})")
    ok &= check(why == "" and carrying(b) == "lunch" and turned == [True, False, True],
                "the vacuum hopped as it comes; the lady in her bathrobe has turned her back to the lunch", (why, turned, b.eval(f"{S}.lastMishap")))
    why = walk_to(b, 4, 126.0, limit=20)
    ok &= check(why == "" and carrying(b) == "lunch", "and she is by her", (why, b.eval(f"{S}.lastMishap")))
    porter = f"(p => p.dir < 0 && p.x < {exact_x(61)})({S}.world.people.byId.haz_porter)"
    why = walk_to(b, 4, 66.3, hops=[solid("haz_cart_4_90") + ONTO, solid("haz_water_4") + ONTO, solid("haz_bags_4") + ONTO],
                  waits=[(72.5, porter, 40)], live_hops=[(f"({dog}.sag()?.x ?? -9999)", 30)], limit=120)
    ok &= check(why == "" and carrying(b) == "lunch", "on to the officer as by the midship stairs", why)
    b.tap("e")
    end = now() + 14
    while now() < end and "deck" not in save_list(b, "cards"):
        wait(0.2)
    ok &= check("deck" in save_list(b, "cards") and carrying(b) is None, "his lunch delivered: the Deck card", (save_list(b, "cards"), carrying(b)))
    return ok


def scenario_loads__pills(b):
    """2, the pills (region 3): out of the stage manager's cabin on deck 4, forward to the aft stairs, up two flights,
    aft through the foyer and down the theatre's aisle to him. On the way: deck 4's second vacuum (a wait in the
    cabin until it is aft of the door and going aft), a standing cart (onto it), the popcorn (a wait), and on the stage
    the lamp let down by near-catch 3 with the open hatch right under it (a wait for the lamp's swing, then a hop over
    the hatch: stood on, it drops her into the galley, pills and all, no scare)."""
    S = MS
    b.open("?reset&play")
    b.eval("(P => { ['bb1', 'lunch', 'bb_lift', 'bb2', 'riv_prom', 'glimpse1', 'bb3'].forEach(f => P.setFlag(f));"
           " P.open('cards', 'deck'); [2, 3].forEach(r => P.open('regions', r)); })(window.__ship.progress)")
    b.eval(f"{S}.cats.filter(c => ['bb1', 'bb2', 'bb3'].includes(c.flag)).forEach(c => {{ c.gone = true; c.away = true; c.sprite.setVisible(false); }})")
    b.eval(f"{S}.world.refresh()")
    wait(0.3)
    cabin = room(b, "smcabin")
    b.teleport(cabin["x0"] + 174, D4, "smcabin")
    b.tap("e")
    wait(0.4)
    ok = check(carrying(b) == "pills", "his pills in her hands", carrying(b))
    b.teleport(cabin["doors"][0]["x"], D4, "smcabin")
    out = cabin["doors"][0]["outX"]
    ok &= check(wait_js(b, f"(v => v.sprite.x > {out} + 48 && v.dir > 0)({S}.vacuums[1])", 40),
                "from the cabin she sees the vacuum go by aft of the door", b.eval(f"[{S}.vacuums[1].sprite.x, {S}.vacuums[1].dir]"))
    b.tap("e")
    wait(0.9)
    (fx, fy), _ = flight_feet("stairs-aft-4-5")
    cart = b.eval(f"{S}.world.solids.find(t => t.id === 'haz_cart_4_220').zone.x")
    # (Deck 4's fill: the housekeeper let in at her aft door, then past before she is out again, 47; the skateboard
    # hopped, its aft end 0.4 m behind her take-off, 48; the electrician's discharge waited out, 46.)
    hurry = f"(m => {{ const [l, t] = m.where({S}.time.now); return l.what === 'in' && l.at === m.def.b && t < 0.3; }})({S}.world.movers.find(m => m.def?.id === 'haz_hurry_4'))"
    board = f"(m => {{ const [ph, c] = m.phase({S}.time.now); return ph === 'quiet' && c < 0.3; }})({S}.world.movers.find(m => m.def?.id === 'haz_board_4'))"
    why = walk_to(b, 4, (fx + 4 - 480) / 48, hops=[(cart - 480) / 48 + ONTO, 213.62], waits=[(214.3, hurry, 20), (191.0, board, 10)], limit=80)
    ok &= check(why == "" and carrying(b) == "pills", "along deck 4 to the aft stairs: away from the vacuum, onto the cart and off it, the housekeeper let in, the skateboard hopped, the discharge waited out", why)
    ok &= check(stairs_to(b, 6, at=fx, limit=14) and carrying(b) == "pills", "up the aft stairs, two flights", her(b))
    lamp = f"{S}.world.movers.find(m => m.def && m.def.id === 'haz_light')"
    # (The lamp crossing its middle on its way forward: as she comes under its place it hangs high at its forward end,
    # behind her, and she is over the hatch and down before it is back.)
    swing = f"(l => {{ const ph = (({S}.time.now - l.t0 - 900) / (l.def.period * 1000)) % 1; return l.t0 !== null && ph > 0.22 && ph < 0.3; }})({lamp})"
    hatch = b.eval(f"{S}.world.data.trapdoor.x")
    # (Deck 6's fill, 2026-12-02: the cup rolling in the aisle hopped as it comes (the plan's "the pills hop it as it comes",
    # as the wheel's), the second popcorn guest's waited out as the first was (he is on the balcony since 2026-12-05);
    # the usher turns her back to the load.)
    pop2 = f"{S}.world.movers.find(m => m.def && m.def.id === 'haz_popcorn2')"
    cup = f"{S}.world.movers.find(m => m.def && m.def.id === 'haz_cup_6')"
    # (The cup is hopped as it comes at her: short of its lane she waits until it rolls toward her from its aft half, so
    # that it is still coming when they meet. Hopped whichever way it rolled, rolling away it met her as she landed, one
    # run in four: plan-the-rest §7f, M2, 2026-12-02; with the cup at each of 12 places of its round,
    # `docs/part-11-round-3/deck6/m2_pills_phases.py`.)
    coming = f"(c => Math.sin(c.phase) < 0 && Math.cos(c.phase) < 0)({cup})"
    # (A popcorn guest is passed once he is idle with his next tip 2 s off or more: idle alone was also true just before
    # his tip, which then poured on her past him, now and then (the first tip comes 1 s after she is near). Found
    # running M2's check with the cup at each place of its round.)
    clear = lambda m: f"(p => p.state === 'idle' && p.at - {S}.time.now > 2000)({m})"
    why = walk_to(b, 6, 248.0, hops=[(hatch - 480) / 48 - OVER], waits=[(219.8, coming, 12), (231.9, clear(pop2), 30),
                                                                         (243.6, swing, 12)], live_hops=[(f"{cup}.x", 56)], limit=90)
    ok &= check(why == "" and carrying(b) == "pills", "along deck 6 to the stage manager: the popcorn waited out, the cup hopped as it comes, the lamp's swing waited for, the open hatch hopped", why)
    b.tap("e")
    end = now() + 14
    while now() < end and "ent" not in save_list(b, "cards"):
        wait(0.2)
    ok &= check("ent" in save_list(b, "cards") and carrying(b) is None, "his pills delivered: the Entertainment card", (save_list(b, "cards"), carrying(b), her(b)))
    return ok


def scenario_loads__tea(b):
    """3, the tea (deck 10 midships, optional): from its table by the forward lobby door aft to cabin 10230, before it
    is cold. On the way: a towel trolley (onto it), the trays outside a "Do Not Disturb" door (a hop), a door that
    flies open (it opens toward aft: nothing going aft), a sprinkler (a wait)."""
    S = MS
    W = f"{S}.world"
    b.open("?reset&play&at=hall10")
    wait(0.4)
    x = b.eval(f"{W}.things.find(t => t.id === 'src_tea').x")
    b.teleport(x - 14, D10)
    wait(0.3)
    b.tap("e")
    wait(0.5)
    ok = check(carrying(b) == "tea", "the tea in her hands", carrying(b))
    cart = b.eval(f"{W}.solids.find(t => t.id === 'haz_cart_10_118').zone.x")
    trays = b.eval(f"{W}.movers.find(m => m.def && m.def.id === 'haz_trays_10m').def.x")
    sp = f"{W}.movers.find(m => m.def && m.def.id === 'haz_sprinkler_10m')"
    dry = f"(q => q.phase({S}.time.now) !== 'on' && q.phase({S}.time.now + 1300) !== 'on')({sp})"
    door = b.eval(f"{W}.things.find(t => t.id === 'dlv_tea').x")
    t0 = now()
    why = walk_to(b, 10, (door + 2 - 480) / 48, hops=[(cart - 480) / 48 - ONTO, (trays - 480) / 48 - HOP],
                  waits=[(153.4, dry, 12)], limit=60)
    ok &= check(why == "" and carrying(b) == "tea", f"the tea along deck 10 to 10230 in {now() - t0:.0f} s: onto the trolley, over the trays, the sprinkler waited out", why)
    b.tap("e")
    ok &= check(wait_js(b, f"{S}.save.flags.includes('dlv_tea')", 8) and carrying(b) is None, "the tea delivered, still hot", (carrying(b), her(b)))
    return ok


def scenario_region2__bliss(b):
    """Bliss redecorated (the user, 2026-12-15): its room one picture, the old furniture gone; the old couple at the twist: too
    tall to hop standing, hopped from 25 px of take-offs when low, both ways, thrown back off them in a jump; her dash and a load
    pass, they dancing on; a tangerine off them; the lamps, their beams and the disco ball's rays while she dances, still else;
    the lady on the sofa sipping now and then."""
    b.open("?play&at=bar&did=bb1&tangerines=infinite")
    ok, D6 = True, floor_y(6)
    W = f"{MS}.world"
    T = f"{W}.movers.find(m => m.def?.id === 'haz_twist_6')"
    L = f"{W}.bliss"
    mid, x0 = b.eval(f"{T}.state().x"), exact_x(110)
    frames = js(b, f"""(() => {{ const n = {MS}.worldLayer.list, k = n.find(o => o.texture?.key === 'bliss-room');
        return [k && [k.x, k.y, k.width, k.height], n.filter(o => o.texture?.key === 'shipart' && o.x > {x0} && o.x < {x0 + 672}
            && Math.abs(o.y - {D6}) < 120).map(o => o.frame.name.replace(/-(bg|lt|w\\d+)$/, '')).filter(f => /velvet|neon|cocktail|disco|bar-counter/.test(f))]; }})()""")
    ok &= check(frames[0] == [x0, D6 - 128, 672, 128] and not frames[1], "the room is one picture from glass door to glass door, the old furniture out of it", frames)
    ok &= check(not js(b, f"{W}.movers.some(m => m.def?.id === 'haz_fog')"), "no fog machine")
    # Each way, standing and low: which take-offs (px from their middle) carry her over.
    b.eval(f"""(S => {{ window.__met = []; window.__keep = S.scareContact; S.scareContact = (x, w) => {{ window.__met.push(w); return true; }}; }})({MS})""")

    def hops(way, k, offs):
        over = []
        for off in offs:
            b.teleport(mid - way * (off + 40), D6)
            b.eval(f"(m => {{ window.__met.length = 0; m.k = {k}; m.bouncedAt = 0; }})({T})")
            key = "right" if way > 0 else "left"
            b.key(key, True)
            wait_js(b, f"({MS}.player.x - {mid - way * off}) * {way} >= 0", 2)
            b.eval(f"{T}.graceUntil = 0")
            b.key("space", True)
            wait(0.85)
            b.key("space", False)
            b.key(key, False)
            wait(0.1)
            if not js(b, "window.__met.length") and (b.eval(f"{MS}.player.x") - mid) * way > 0:
                over.append(off)
        return over

    low = js(b, f"{T}.round.reduce((n, r) => n + (r[2] === 'up' || r[2] === 'down' ? r[1] : 0), 0)")
    for way, name in ((1, "aft"), (-1, "forward")):
        up, down = hops(way, 300, (40, 50, 54, 58, 62, 70)), hops(way, low - 100, range(40, 78, 4))
        ok &= check(up == [], f"going {name}, they standing: no jump clears them", up)
        ok &= check({52, 56, 60, 64} <= set(down) and not {40, 76} & set(down), f"going {name}, they low: cleared from some 25 px of take-offs, met nearer and farther", down)
    b.eval(f"{MS}.scareContact = window.__keep")
    # Jumped into, they standing: thrown back in the air.
    b.teleport(mid - 100, D6)
    wait(1.2)
    b.eval(f"(m => {{ m.k = 0; m.graceUntil = m.bouncedAt = 0; {MS}.safeUntil = 0; {MS}.lastMishap = null; }})({T})")
    b.key("right", True)
    wait_js(b, f"{MS}.player.x >= {mid - 62}", 2)
    b.eval(f"{T}.graceUntil = 0")
    b.key("space", True)
    thrown = wait_js(b, f"!!{MS}.endThrow", 1.5)
    b.key("space", False)
    b.key("right", False)
    ok &= check(thrown and js(b, f"{MS}.player.y") < D6 - 10 and js(b, f"{MS}.lastMishap?.id") == "10f", "jumped into standing, they throw her back there and then (10f)",
                js(b, f"[{MS}.player.y, {MS}.lastMishap?.id]"))
    wait_js(b, f"{MS}.mode !== 'play'", 3)           # (in the throw she is still in play)
    wait_js(b, f"{MS}.mode === 'play' && !{MS}.respawning", 12)
    # Her dash, their tangerine, a load.
    b.teleport(mid - 90, D6)
    wait(1.2)
    b.eval(f"{T}.k = 200; {T}.graceUntil = {T}.bouncedAt = 0; {MS}.lastMishap = null")
    b.key("right", True)
    wait(0.05)
    b.tap("d")
    phases = []
    for _ in range(12):
        wait(0.05)
        phases.append(js(b, f"{T}.state().phase"))
    b.key("right", False)
    ok &= check(js(b, f"{MS}.player.x") > mid + 40 and js(b, f"{MS}.mode") == "play" and js(b, f"{MS}.lastMishap") is None and set(phases) == {"up"},
                "her dash goes through them, they dance on", (js(b, f"{MS}.player.x - {mid}"), phases))
    wait(1.0)                       # (her dash over)
    b.teleport(mid - 70, D6)
    wait(1.2)
    b.eval(f"{MS}.player.setFlipX(false); {T}.k = 0; window.__off = null; window.__tw = {T}.offered; {T}.offered = function (t) {{ const a = t.img.body?.velocity.x, r = window.__tw.call(this, t); "
           f"if (t.offTwist && !window.__off) window.__off = [a, t.img.body.velocity.x, r]; return r; }}")
    b.tap("f")
    off = wait_js(b, "!!window.__off", 2) and js(b, "window.__off")
    ok &= check(off and off[0] > 0 and off[1] < 0 and off[2] is False, "a tangerine thrown at them bounces off, theirs no more than before", off)
    b.eval(f"{W}.carryBox.start('pills')")
    b.teleport(mid - 90, D6)
    wait(1.2)
    b.eval(f"{T}.graceUntil = {T}.bouncedAt = 0; {MS}.lastMishap = null")
    b.hold("right", 1.6)
    ok &= check(js(b, f"!!{W}.carry") and js(b, f"{MS}.player.x") > mid + 40 and js(b, f"{MS}.lastMishap") is None, "with a load in her hands she walks by them",
                js(b, f"[{MS}.player.x - {mid}, !!{W}.carry]"))
    b.open("?play&reset&at=bar")
    # The lady: seen to sip within her longest round, her foot going; the lights still.
    seen = set()
    end = now() + 40
    meta = js(b, f"{W}.people.byId.amb_bliss_lady.meta")
    while now() < end and not (set(meta["anims"]["sip"]) & seen and set(meta["anims"]["nod"]) & seen):
        wait(0.05)
        seen.add(js(b, f"{L}.state().lady"))
    ok &= check(bool(set(meta["anims"]["sip"]) & seen and set(meta["anims"]["nod"]) & seen), "the lady on the sofa: her foot to the music, a sip", sorted(seen))
    rest = js(b, f"{L}.state()")
    ok &= check(not rest["lit"] and rest["stars"] > 100, "the lamps still, the curtain's lights", rest)
    b.teleport(exact_x(117.2 + 113 / 48), D6)
    wait(3.0)
    a = js(b, f"{L}.state()")
    wait(1.0)
    c = js(b, f"{L}.state()")
    ok &= check(js(b, f"{MS}.mode") == "scripted" and a["lit"] and a["level"] == 1 and a["tints"] != c["tints"], "she dances: the lamps change with the beat, the rays on", (a, c))
    b.shot("region2-bliss")
    wait(9.0)
    end_ = js(b, f"{L}.state()")
    ok &= check(js(b, f"{MS}.mode") == "play" and not end_["lit"] and end_["tints"] == rest["tints"], "the music over, the light as it was", end_)
    return ok


def scenario_region2__letter(b):
    """Guest Services' letter (deck 5; the user, 2026-12-14): an envelope in the receptionist's cloud until she has handed
    it over once; E, the letter full screen; a key, it is handed back and she is free; every E after the same, no cloud;
    no pulse, no chime; nothing with a load; the Ukrainian page in Ukrainian."""
    S = MS
    thing = f"{S}.world.things.find(t => t.id === 'gs_letter')"
    desk = f"{S}.world.people.byId.npc_reception"
    page = lambda: b.eval(f"({S}.uiLayer.list.find(o => String(o.texture?.key).startsWith('guest-letter'))?.texture.key) ?? ''")
    cloud = lambda: bool(b.eval(f"{desk}.bubbleItems[0].visible"))
    ok = True
    for q, want in (("", "guest-letter-en"), ("&lang=ua", "guest-letter-ua")):
        b.open(f"?reset&play&at=guest5{q}", start=None)
        wait(0.8)
        x = b.eval(f"({thing}).x")
        ok &= check(cloud() and b.eval(f"{desk}.bubble.icon") == "envelope", "an envelope in the receptionist's cloud")
        hold_until(b, "right", lambda s: s["x"] >= x - 20, 5)
        wait(0.4)
        ok &= check(b.eval(f"({S}.highlight.state().flatMap(q => q.parts)).length") == 0, "nothing at the counter pulses")
        chimes = b.eval("window.__sfx.counts.secret || 0")
        for turn in ("the first E", "E again"):
            b.tap("e")
            ok &= check(wait_js(b, f"{desk}.sprite.alpha === 0 && {S}.mode === 'scripted'", 1), f"{turn}: the receptionist's clip in her place")
            wait_js(b, f"({S}.world.library.panels || 0) > 0", 6)
            wait(0.6)
            ok &= check(page() == want, f"{turn}: the letter open, {want}", page())
            b.tap("e")
            ok &= check(wait_js(b, f"{S}.mode === 'play'", 3) and page() == "", "a key: closed, handed back, she is free")
            ok &= check(wait_js(b, f"{desk}.sprite.alpha === 1 && !({thing}).used", 3), "the envelope put away, the receptionist at her desk")
            wait(0.3)
            ok &= check(not cloud() and "letter" in save_list(b, "flags"), "no cloud once she has had it", save_list(b, "flags"))
        ok &= check(b.eval("window.__sfx.counts.secret || 0") == chimes, "no chime: not a secret")
    b.open("?reset&play&at=guest5&did=bb1&carry=lunch", start=None)
    wait(0.8)
    hold_until(b, "right", lambda s: s["x"] >= x - 20, 5)
    wait(0.3)
    b.tap("e")
    wait(0.5)
    ok &= check(b.state()["mode"] == "play" and b.eval(f"{desk}.sprite.alpha") == 1, "with the lunch in her hands: nothing")
    return ok


def scenario_region2__mic(b):
    """Guest Services' microphone (deck 5; the user, 2026-12-14): E, she taps it, it squeals, the view out to the atrium's
    whole floor, hands over ears (the six who can be there, in both states of the photo session; not the cleaner past the
    glass door), then all look at her, the camera home, her shrug and the chime, once; again at E; nothing with a load."""
    S = MS
    people = lambda: {i: f for i, f in b.eval(f"{S}.world.people.list.filter(p => p.on && p.meta.anims.wince).map(p => [p.id, p.meta.anims.wince.indexOf(+p.sprite.frame.name)])")}
    cam = lambda: b.eval(f"(c => [c.zoom, Math.round(c.worldView.x), Math.round(c.worldView.right)])({S}.cameras.main)")
    count = lambda name: b.eval(f"window.__sfx.counts.{name} || 0")
    ok = True
    for flags, want in (("", {"npc_reception", "haz_stroll_5_1", "haz_stroll_5_2", "amb_photo_5", "amb_posed_5"}),
                        ("&did=bb1&cards=all", {"npc_reception", "haz_photo_5_1", "haz_posed_5_1"})):
        b.open(f"?reset&play&at=guest5{flags}", start=None)
        wait(0.8)
        hold_until(b, "right", lambda s: s["x"] >= 5310, 5)
        wait(1.0)
        ok &= check(b.eval(f"{S}.highlight.state().some(q => q.key === 'thing:sec_mic' && q.parts.length)"), "the microphone pulses")
        home, c0 = cam(), count("secret")
        b.tap("e")
        ok &= check(wait_js(b, "(window.__sfx.counts.micTok || 0) === 2", 3) and cam()[0] == 2, "two taps on it, seen close", count("micTok"))
        ok &= check(wait_js(b, f"{S}.cameras.main.zoom === 1", 3) and count("micSqueal") == 1, "the squeal, and the view out", cam())
        wait(0.3)
        up, view = people(), cam()
        ok &= check(view[1] == 4416 and view[2] == 5376, "the atrium's floor, glass door to glass door", view)
        ok &= check(want <= {i for i, f in up.items() if f >= 3}, "everyone on it with their hands over their ears", up)
        ok &= check(b.eval(f"{S}.player.frame.name") in b.eval(f"{S}.cache.json.get('her-meta').anims.ears"), "she too")
        ok &= check(not b.eval(f"{S}.world.people.list.some(p => p.sprite.visible && p.sprite.alpha > 0 && p.route === 'inside' && p.y === {D5} - 144 && p.sprite.x > 4416 && p.sprite.x < 5376)"),
                    "nobody of deck 6 on its closed side")
        ok &= check(wait_js(b, f"{S}.mode === 'play'", 5) and b.eval(f"{S}.player.anims.currentAnim?.key") == "her-shrug", "they look at her; home again: free as she shrugs")
        wait(1.0)
        ok &= check(cam()[0] == 2 and abs(cam()[1] - home[1]) < 60 and not b.eval(f"{S}.world.people.list.some(p => p.held)"), "the camera hers again, everyone back to their own", (home, cam()))
        ok &= check(count("secret") == c0 + 1 and "sec_mic" in save_list(b, "seen"), "a secret: the chime, recorded")
        b.tap("e")
        ok &= check(wait_js(b, "(window.__sfx.counts.micSqueal || 0) === 2", 4) and wait_js(b, f"{S}.mode === 'play'", 6) and count("secret") == c0 + 1,
                    "E again: all of it again, no second chime")
    b.open("?reset&play&at=guest5&did=bb1&carry=lunch", start=None)
    wait(0.8)
    hold_until(b, "right", lambda s: s["x"] >= 5310, 5)
    wait(0.4)
    ok &= check(not b.eval(f"{S}.highlight.state().length"), "with the lunch in her hands: no pulse")
    b.tap("e")
    wait(0.5)
    ok &= check(b.state()["mode"] == "play" and count("micTok") == 0, "and nothing at E")
    return ok


def scenario_region3__lampbar(b):
    """The lighting booth's bar of lamps (deck 7; the user, 2026-12-14): it stops her on the catwalk however she comes at it
    (walked, dashed, in a jump, on hands and knees, also going down on them right against it) and rattles; E at the console, with
    empty hands, raises it for good, its lamps on one after the other; then the words on the handrail."""
    S, B = MS, f"{MS}.world.lampBar"
    x = lambda: b.eval(f"{S}.player.x - {B}.x0")
    count = lambda name: b.eval(f"window.__sfx.counts.{name} || 0")
    pulse = lambda: b.eval(f"{S}.highlight.state().some(q => q.key === 'thing:booth_console' && q.parts.length && !q.leaving)")
    at = lambda px: (b.teleport(b.eval(f"{B}.x0") + px, D7, "lighting"), wait(0.5), b.hold("right", 0.05))
    edge, ok = 245, True
    b.open("?reset&play&at=catwalk&cards=all&tangerines=infinite", start=None)
    wait(0.8)
    b.hold("right", 1.8)
    ok &= check(abs(x() - 244) < 2 and count("rattle") == 1, "walked into: it stops her, and rattles", (x(), count("rattle")))
    far = 0
    for px in (170, 215, 243):
        at(px)
        b.tap("d")
        for _ in range(12):
            wait(0.05)
            far = max(far, x())
        wait(0.6)
    ok &= check(far < edge, "not dashed through", far)
    for px in (180, 215, 244):
        for dash in (False, True):
            at(px)
            b.key("right", True)
            b.key("space", True)
            for i in range(16):
                wait(0.05)
                if dash and i in (3, 5):
                    b.key("d", i == 3)
                far = max(far, x())
            b.key("space", False)
            b.key("right", False)
            wait(0.5)
    ok &= check(far < edge, "nor jumped over", far)
    for px in (200, 244):
        at(px)
        b.hold("right", 0.1)
        b.key("down", True)
        wait(0.1)
        b.key("right", True)
        for _ in range(24):
            wait(0.05)
            far = max(far, x())
        crawled = b.eval(f"{S}.crawling")
        b.key("down", False)
        b.key("right", False)
        wait(0.3)
        ok &= check(crawled and far < edge, f"nor crawled under, from {px}", far)
    at(150)
    wait(0.6)
    ok &= check(pulse(), "the console pulses")
    b.tap("e")
    ok &= check(wait_js(b, f"{S}.progress.has('lampbar')", 2) and wait_js(b, f"{S}.mode === 'play' && {S}.player.visible", 1) and b.eval(f"{B}.up") < 3,
                "E: the key pressed, and she is free as it starts")
    b.key("right", True)
    ok &= check(wait_js(b, f"{B}.up > 25", 4) and x() < edge and b.eval(f"{B}.zone.body.enable"), "half way up it still stops her", x())
    ok &= check(wait_js(b, f"{B}.up === 45", 3), "up")
    wait(0.2)
    ok &= check(wait_js(b, "(window.__sfx.counts.lampOn || 0) === 3", 3) and b.eval(f"{B}.lit.every(l => l)"), "its three lamps on, one after the other", count("lampOn"))
    b.key("right", False)
    hold_until(b, "right", lambda s: s["x"] >= b.eval(f"{B}.x0") + 455, 4)
    b.tap("e")
    ok &= check(wait_js(b, f"{S}.save.seen.includes('sec_engraving')", 2), "under it to the words on the handrail")
    wait(0.5)
    b.tap("escape")
    wait(0.5)
    at(150)
    wait(0.6)
    ok &= check(not pulse(), "the console's work is done: no pulse")
    b.tap("e")
    wait(0.5)
    ok &= check(b.state()["mode"] == "play" and count("breaker") == 1, "and nothing at E")
    b.open("?reset&play&at=catwalk&did=lampbar", start=None)
    wait(0.8)
    ok &= check(b.eval(f"[{B}.up, {B}.zone.body.enable, {B}.lit.every(l => l)]") == [45, False, True] and count("lampOn") == 0, "a game where it was raised: up and lit from the start")
    b.open("?reset&play&at=catwalk&carry=lunch", start=None)
    wait(0.8)
    at(150)
    wait(0.6)
    ok &= check(not pulse(), "with the lunch in her hands: no pulse")
    b.tap("e")
    wait(0.5)
    ok &= check(not b.eval(f"{S}.progress.has('lampbar')"), "and nothing at E")
    return ok


def scenario_region1__gone(b):
    """Whoever leaves for good stays gone (the user, 2026-12-14: "Fix all of them"): they came back, standing still, at the
    next look over who is where (`world.refresh`, after every scene). Deck 5's couple after the lunch, the cleaner once region
    3 is open, the photographer and the lady after the catch, deck 10's guest with his tea. And the couple at deck 6's rail,
    turned out to us, in front of her on their deck and never over its closed side from deck 5."""
    S, W = MS, f"{MS}.world"
    there = lambda ids: b.eval("[" + ",".join(f"(p => p.on && p.sprite.visible && p.sprite.alpha > 0)({W}.people.byId['{i}'])" for i in ids) + "]")
    ok = True
    for who, ids, x, end, flags in (
            ("the couple on deck 5, after the lunch", ["haz_stroll_5_1", "haz_stroll_5_2"], 95.0, "progress.setFlag('lunch')", ""),
            ("the cleaner on the midship stairs, region 3 open", ["amb_clean_5"], 106.5, "progress.open('regions', 3)", ""),
            ("the photographer and the lady, after the catch", ["haz_photo_5_1", "haz_posed_5_1"], 88.0, "progress.setFlag('catch')", "&cards=all"),
            ("deck 10's guest, with his tea", ["haz_guest_10_1"], 177.0, "progress.setFlag('dlv_tea')", "")):
        b.open(f"?reset&play&at=atrium-floor{flags}", start=None)
        wait(0.6)
        b.teleport(exact_x(x), D5 if "10" not in ids[0] else D10)
        b.eval(f"{S}.scareContact = () => null")
        wait(0.6)
        ok &= check(all(there(ids)), f"{who}: there before", there(ids))
        b.eval(f"{S}.{end}")
        wait(0.6)
        for _ in range(2):
            b.eval(f"{W}.refresh()")
            wait(0.5)
        ok &= check(not any(there(ids)) and not any(b.eval("[" + ",".join(f"!!{W}.people.byId['{i}'].blocking" for i in ids) + "]")), f"{who}: gone, and still gone after two refreshes", there(ids))
    b.open("?reset&play&at=atrium-floor&did=lunch", start=None)
    wait(0.6)
    pair = f"{W}.people.byId.haz_couple_6_1"
    for deck, y, over in (("deck 5, under them", D5, False), ("their own deck", D5 - 144, True)):
        b.teleport(exact_x(84.0), y)
        out = wait_js(b, f"{W}.movers.find(m => m.def && m.def.id === 'haz_couple_6').out === true", 30)
        wait(0.2)
        ok &= check(out and b.eval(f"({pair}.sprite.depth > {S}.player.depth)") == over, f"turned out to us, from {deck}: {'in front of her' if over else 'behind the closed side'}", b.eval(f"{pair}.sprite.depth"))
    return ok


def scenario_highlight__people(b):
    """Whoever is not in her way is washed as the props where they stand are (step 2b of part 11's third round; the
    user, 2026-11-29: "they have to get the same wash as the props in that same location as they are. Because it
    varies."): a browser at their poster and one walking, the boy with the remote, the porter, the officer, deck 8's
    35%, La Cucina's none."""
    S = MS
    H = f"{S}.highlight"
    b.open("?reset&play&at=atrium-floor", start=None)
    wait(0.8)
    b.eval(f"{S}.scareContact = () => null")
    b.teleport(exact_x(119.6), D5)
    wait(0.6)
    line = f"{S}.world.movers.find(m => m.def && m.def.id === 'haz_line_5')"
    hold = (f"(() => {{ const q = {line}, t = {S}.time.now; q.people.forEach((p, i) => {{ p.lookUntil = i % 2 ? 0 : t + 600000;"
            f" p.waitUntil = i % 2 ? t + 600000 : 0; p.x = i % 2 ? p.stop + 30 : p.stop; p.dir = -1; }}); }})()")
    for _ in range(4):
        b.eval(hold)
        wait(0.2)
    of = lambda pid: b.eval(f"(p => p ? [{H}.inHerWay(p), {H}.figureLevel(p).k, Math.round(({H}.rest.get(p.sprite)?.over.alpha ?? 0) * 100) / 100,"
                            f" {H}.rest.get(p.sprite)?.over.visible ?? false] : null)({S}.world.people.byId['{pid}'])")
    at, walking = of("haz_line_5_1"), of("haz_line_5_2")
    ok = check(at == [False, 0.2, 0.2, True], "at their poster, their back to us: out of her way, washed 20% as the posters' wall's props", at)
    ok &= check(walking[0] is True and walking[2] == 0, "walking, in her way: in full colour", walking)
    # (Back in her way: the wash eases off, it is not switched.)
    b.eval(f"(q => {{ q.people[0].lookUntil = 0; q.people[0].waitUntil = {S}.time.now + 600000; }})({line})")
    wait(0.1)
    mid = of("haz_line_5_1")
    wait(0.5)
    ok &= check(0 < mid[2] < 0.2 and of("haz_line_5_1")[2] == 0, "turned to walk on: the wash eases off within a quarter of a second", (mid, of("haz_line_5_1")))
    boy, porter, officer = of("amb_rc_boy"), of("haz_porter"), of("npc_officer")
    ok &= check(boy[0] is False and boy[2] == boy[1] > 0, "the boy with the remote: not in her way, washed as his place", boy)
    ok &= check(porter[0] is True and porter[2] == 0 and officer[0] is True and officer[2] == 0,
                "the porter (her body meets him) and the officer (she has business with him): in full colour", (porter, officer))
    lady, flame = of("haz_bagslady_8_1"), of("amb_cucina_waiter")
    # (Deck 8's lady with the bags walks in her lane since 2026-12-09: in full colour; out of her way her own 20%.)
    ok &= check(lady[0] is True and lady[1] == 0.2 and lady[2] == 0, "deck 8's lady with the bags: in her way, in full colour", lady)
    ok &= check(flame[0] is False and flame[1] == 0 and flame[2] == 0, "La Cucina keeps its props' own colours: nobody washed there", flame)
    return ok


# A scenario's cases (docs/plan-fast-tests.md §3.5): `scenario_region4__towels` is `region4.towels`, a
# function that starts from a prepared state (`enter_regionN`, `?at=`) and checks one thing. A new
# check goes in as a case of its own; `region4` runs the old scenario and every case of it.
def scenario_highlight(b):
    """What she can use pulses where E would act on it (src/highlight.js; the user, 2026-11-23): a thing in full colour
    down toward the wall's colour and back, a muted map piece up to its full twin and back, settling back when she
    leaves; people never; the casino's slot machines at 12%. **The pulse's depth is the thing's own** (the user,
    2026-12-09: "evened-out pulse"): a white crew door deeper than a cabin door, a steel door toward a shade; **what
    she picks up does not pulse**: full colour, then a glint; the pickups' spark gone."""
    S = "window.__ship"
    b.open("?reset&play", start=None)
    wait(0.5)
    b.eval(f"(s => {{ s.scareContact = () => null; s.mishap = () => {{}}; }})({S})")      # (no hits on the way)
    H = f"{S}.highlight"
    thing = lambda i: b.eval(f"(t => [t.x, t.y])({S}.world.things.find(t => t.id === '{i}'))")
    def at(x, y, route="inside", settle=0.9):
        b.teleport(x, y - 2, route)
        wait(settle)
        return b.eval(f"{H}.state()")
    ok = True
    # Doors are secrets too: at rest washed like the background doors beside them; at the laundry's (between guest
    # cabin doors, 35%) its wash comes off as she arrives, and it pulses between its full colours and its own depth (a
    # white door's, about 32%: `rest` is the wash it rests at, `k` the pulse's depth).
    ok &= check(b.eval(f"{H}.rest.size") >= 60 and b.eval(f"{H}.restBox.size") >= 15 and b.eval(f"{H}.skipped.length") == 0,
                "every door she can use is washed at rest, none without a tone", (b.eval(f"{H}.rest.size"), b.eval(f"{H}.restBox.size"), b.eval(f"{H}.skipped")))
    door = b.eval(f"{S}.rooms.find(r => r.route === 'laundry').door")
    st = at(door + 4, D4)
    ok &= check(len(st) == 1 and st[0]["key"].startswith("door:") and st[0]["parts"][0]["mode"] == "rest"
                and abs(st[0]["parts"][0]["rest"] - 0.35) < 1e-6 and st[0]["parts"][0]["frame"] == "door-crew"
                and 0.28 < st[0]["parts"][0]["k"] < 0.36 and not st[0]["parts"][0]["shade"],
                "at the laundry's door: washed 35% at rest like the cabin doors beside it, its pulse of its own depth", st)
    crew_k = st[0]["parts"][0]["k"]
    seen = set()
    for _ in range(20):
        wait(0.08)
        seen.add(round(b.eval(f"{H}.state()[0].parts[0].alpha"), 2))
    ok &= check(max(seen) > crew_k - 0.04 and min(seen) < 0.03, "between its full colours and that depth, again and again while she stands there", sorted(seen))
    at(door + 200, D4, settle=0.8)
    ok &= check(abs(b.eval(f"(o => {H}.rest.get(o).over.alpha)({H}.find(o => o.frame.name === 'door-crew' && Math.abs(o.x - {door}) < 20 && Math.abs(o.y - {D4}) < 4)[0])") - 0.35) < 1e-6,
                "away from it: washed again")
    # Her crew cabin's door: washed like the props round it (20%; 35%, like the Medical Center's, until that was one she
    # can use, 2026-12-07).
    st = at(SPAWN_X - 6, D3)
    ok &= check(bool(st) and st[0]["key"].startswith("door:") and st[0]["parts"][0]["mode"] == "rest" and abs(st[0]["parts"][0]["rest"] - 0.2) < 1e-6
                and abs(st[0]["parts"][0]["k"] - crew_k) < 1e-6,
                "her crew cabin's door: washed 20% at rest, its pulse as deep as the laundry's (the same door, whatever its place)", st)
    # Her mirror, drawn into the room's picture: only its own pixels pulse (the wall round it taken out).
    mirror = b.eval(f"{S}.world.rooms.crewcabin.mirror")
    st = at(mirror + 2, D3, route="crewcabin")
    ok &= check(bool(st) and st[0]["key"] == "mirror" and 0.2 < st[0]["parts"][0]["k"] < 0.4 and st[0]["parts"][0]["rest"] == 0
                and b.eval(f"(c => c.width < 30)({H}.on.get('mirror').parts[0].over)"),
                "her mirror pulses on its own, to its own depth (about 30%)", st)
    # Things drawn into a room's picture are cut by their true shapes (assets/ship/rooms/use-shapes.json, 2026-12-09): her
    # mirror without the wallpaper round it (1,291 px pulsed with the wall's slab; the mirror and its stand are 1,059).
    drawn = lambda expr: b.eval(f"(c => {{ const im = c.texture.getSourceImage(), k = document.createElement('canvas'); k.width = im.width; k.height = im.height;"
                                f" const x = k.getContext('2d'); x.drawImage(im, 0, 0); const d = x.getImageData(0, 0, im.width, im.height).data; let n = 0;"
                                f" for (let i = 3; i < d.length; i += 4) if (d[i]) n++; return n; }})({expr})")
    # (25 rooms with shapes since deck 10's cabin being made up went, 2026-12-12: 10F.)
    ok &= check(b.eval(f"Object.keys({S}.cache.json.get('use-shapes') ?? {{}}).length") >= 25 and 950 < drawn(f"{H}.on.get('mirror').parts[0].over") < 1150,
                "by its true shape: the mirror and its stand, none of the wall", drawn(f"{H}.on.get('mirror').parts[0].over"))
    # From inside, the way out is the door drawn in the room's picture: it pulses there (the user: "the doors are not
    # pulsing" inside her crew cabin and cabin 8206).
    st = at(SPAWN_X + 6, D3, route="crewcabin")
    ok &= check(bool(st) and st[0]["key"].startswith("door:") and b.eval(f"{H}.on.get('{st[0]['key']}').parts[0].o.texture.key") == "room-crewcabin"
                and st[0]["parts"][0]["mode"] == "rest" and abs(st[0]["parts"][0]["rest"] - 0.3) < 1e-6,
                "inside her crew cabin: its door, in the room's picture, washed 30% like the room, pulses up", st)
    # The picture over her bed (`pic_crewcabin`, 2026-12-09): drawn into the room's picture, it pulses there on its own.
    px = b.eval(f"{S}.world.things.find(t => t.id === 'pic_crewcabin').x")
    st = at(px, D3, route="crewcabin")
    ok &= check(bool(st) and st[0]["key"] == "thing:pic_crewcabin",
                "the picture over her bed in her crew cabin pulses", st)
    ok &= check(b.eval(f"(c => c.width < 60)({H}.on.get('thing:pic_crewcabin').parts[0].over)"), "on its own: the frame, not the room")
    b.tap("e"); wait(0.9)
    ok &= check(b.eval(f"{S}.uiLayer.list.some(o => o.texture && o.texture.key.includes('pic_crewcabin'))"), "E: its photo in its gold frame over the screen")
    b.tap("e"); wait(0.6)
    ok &= check(b.state()["mode"] == "play" and "pic_crewcabin" in save_list(b, "seen"), "and closes on a key, recorded", b.state())
    # A muted piece (the Spinnaker's grand piano): its full twin while she is there, its muted one again once she has gone.
    x, y = thing("sec_piano")
    st = at(x - 10, y)
    ok &= check(bool(st) and st[0]["key"] == "thing:sec_piano" and st[0]["parts"][0]["mode"] == "muted" and st[0]["parts"][0]["frame"] == "grand-piano",
                "at the grand piano: shown by its full twin, the wash pulsing off it", st)
    at(x - 160, y, settle=0.8)
    ok &= check(b.eval(f"{H}.state()") == [] and b.eval(f"{H}.find(o => o.frame.name === 'grand-piano-lt').length") == 1,
                "away from it: muted again, nothing left over", b.eval(f"{H}.state()"))
    # The Four Seasons' ice swan is a background piece only (the user, 2026-12-05): nothing pulses at it.
    st = at(exact_x(177.6) - 10, D5)
    ok &= check(st == [], "at the ice swan: nothing to do, nothing pulses", st)
    # Only where E would act: the pool bar's mojito is region 8's, so before it nothing pulses there.
    x, y = thing("src_cocktail")
    at(x - 10, y)
    ok &= check(b.eval(f"{H}.state()") == [], "at the pool bar before region 8 (E does nothing there yet): nothing", b.eval(f"{H}.state()"))
    # The casino's slot machines are washed 12%, and the jackpot pair pulses up from that.
    x, y = thing("sec_jackpot")
    ok &= check(b.eval(f"{H}.find(o => o.frame.name === 'slot-pair-w20').length") == 0 and b.eval(f"{H}.find(o => o.frame.name === 'slot-pair-lt').length") >= 6,
                "the casino's slot machines at 12%")
    st = at(x - 8, y)
    ok &= check(bool(st) and st[0]["key"] == "thing:sec_jackpot" and len(st[0]["parts"]) == 1 and abs(st[0]["parts"][0]["rest"] - 0.12) < 1e-6,
                "the jackpot pair pulses, its sign does not", st)
    # A trunk's door: the door only, never the arrows over it.
    tx, ty = b.eval(f"(t => [t.x, t.doors[0].y])({S}.trunks.find(t => t.doors.length === 2))")
    st = at(tx - 4, ty)
    ok &= check(bool(st) and st[0]["key"].startswith("trunk:") and [q["frame"] for q in st[0]["parts"]] == ["door-crew"],
                "a trunk's door pulses, its arrows do not", st)
    # The depth is the thing's own (2026-12-09): a cabin door, dark wood, takes about half a white crew door's; a steel
    # door, too pale for a wash toward the wall to show, pulses toward a shade of it.
    door = b.eval(f"{S}.rooms.find(r => r.route === 'smcabin').door")
    st = at(door + 4, D4)
    ok &= check(bool(st) and st[0]["parts"][0]["frame"] == "door-cabin" and abs(st[0]["parts"][0]["rest"] - 0.35) < 1e-6
                and 0.1 < st[0]["parts"][0]["k"] < 0.22 and st[0]["parts"][0]["k"] < crew_k - 0.08,
                "a cabin door: washed 35% at rest, its pulse shallower than a white door's", st)
    sx, sy = b.eval(f"(k => [k.x, k.floor])({S}.bulkheads.find(k => k.id === 'spa-door'))")
    st = at(sx - 14, sy)
    ok &= check(bool(st) and st[0]["key"] == "bulkhead:spa-door" and st[0]["parts"][0]["shade"] and 0.15 < st[0]["parts"][0]["k"] <= 0.6,
                "the spa's steel door: toward a shade of the wall", st)
    # A balcony's glass door from inside pulses as a door, its see-through panes filled (it pulsed as a few stray lines);
    # a door between the promenade and a deck is two pictures at one spot, and both pulse (out there nothing showed).
    bx, by = b.eval(f"(r => [r.doors[1].x, r.floor])({S}.rooms.find(r => r.route === 'guest10'))")
    st = at(bx, by, route="guest10")
    key = st[0]["key"] if st else ""
    ok &= check(bool(st) and st[0]["parts"][0]["mode"] == "full" and 0.15 < st[0]["parts"][0]["k"] < 0.35 and drawn(f"{H}.on.get('{key}').parts[0].over") > 3000,
                "a balcony door from inside: the whole door, glass and all", (st, key and drawn(f"{H}.on.get('{key}').parts[0].over")))
    px, py = b.eval(f"[{S}.promenade.doors[1], {S}.promenade.floor]")
    st = at(px - 6, py, route="promenade")
    ok &= check(bool(st) and [q["mode"] for q in st[0]["parts"]] == ["rest", "rest"] and len({q["k"] for q in st[0]["parts"]}) == 1,
                "a promenade door from outside: both its pictures pulse, the one on the ship's side too", st)
    # People never change: by the sushi chef, nothing.
    cx, cy = b.eval(f"(p => [p.sprite.x, {D12}])({S}.world.people.byId.amb_sushi_chef)")
    at(cx - 30, cy, settle=0.8)
    ok &= check(b.eval(f"{H}.state()") == [], "by the sushi chef: nothing changes", b.eval(f"{H}.state()"))
    # What she picks up does not pulse: it comes into its full colours and stays, and a band of light crosses it every two
    # seconds. A book rests a little washed (the user, 2026-11-28): that wash eases off while she is there.
    # (Book 6 in the shore excursions' brochure stand since 2026-11-23: book 1 comes from her husband's hand.)
    def band(limit=2.6):
        end = now() + limit
        while now() < end:
            if b.eval(f"{H}.state().some(e => e.band)"):
                return True
            wait(0.05)
        return False
    x, y = thing("book_6")
    st = at(x - 12, y)
    ok &= check(bool(st) and st[0]["key"] == "thing:book_6" and st[0]["glint"] and st[0]["parts"][0]["mode"] == "rest" and st[0]["parts"][0]["rest"] == 0.15
                and st[0]["parts"][0]["k"] == 0 and st[0]["parts"][0]["alpha"] < 0.01,
                "by book 6: no pulse; its wash at rest eased off, in its full colours", st)
    ok &= check(band(), "and a band of light crosses it")
    at(x - 160, y, settle=0.8)
    ok &= check(abs(b.eval(f"(t => {H}.rest.get(t.pick).over.alpha)({S}.world.things.find(t => t.id === 'book_6'))") - 0.15) < 1e-6 and b.eval(f"{H}.state()") == [],
                "away from it: washed 15% again, nothing left over", b.eval(f"{H}.state()"))
    x, y = thing("item_socks")
    st = at(x - 12, y)
    ok &= check(bool(st) and st[0]["key"] == "thing:item_socks" and st[0]["glint"] and st[0]["parts"][0]["mode"] == "still" and band(),
                "by the grip socks (in full colour at rest): no pulse, the band of light", st)
    ok &= check(b.eval(f"!{S}.textures.exists('spark') && {S}.world.glint === undefined"), "the pickups' spark is gone")
    ok &= check(b.errors == [], "no errors", b.errors)
    return ok


def scenario_keeps(b):
    """The things to find, kept (plan-the-rest §4 2.5): nothing counted at the start; each kind's count comes with its
    first find, once its close-up is closed (and the second goes up); a book's cover the same; her husband's four places
    empty before his table scene and holding their things after; each of her things and his on cabin 8206's desk once
    found, and Bumbot's on his bed. (The other scenarios skip the close-ups; this one shows them.)"""
    S = "window.__ship"
    W = f"{S}.world"
    def thing(tid):
        # (Whether it lies there by the story, wherever she is: a balcony's things are drawn only while she is out there.)
        return b.eval(f"(w => (t => t && [t.x, !t.done && w.met(t.needs) && (!t.after || w.cond(t.after)) && !(t.until && w.cond(t.until)),"
                      f" t.pick ? Math.round(t.pick.y) : null])(w.things.find(t => t.id === '{tid}')))({W})")
    def hud():
        h = b.eval(f"{S}.hud.state()")
        return {k: h[k] for k in ("cat", "her", "him", "book")} | {"order": h["order"]}
    shown = (f"(() => {{ const p = {S}.uiLayer.list.find(o => o.active && o.texture && (o.texture.key === 'closeups' || o.texture.key.startsWith('cover-')));"
             " return p ? (p.texture.key === 'closeups' ? p.frame.name : p.texture.key) : null; })()")

    b.open("?reset&play&at=atrium")
    b.eval("window.__skipCloseups = false")
    wait(0.4)
    ok = check(hud() == {"cat": "", "her": "", "him": "", "book": "", "order": []}, "at the start nothing is counted", hud())

    # The first of each kind (and a second): its close-up, the count not yet on; a key closes it, the count comes on.
    first = (("keep_wool", D5, "wool", "cat", "1/8"), ("keep_flag", D5, "flag", "her", "1/4"), ("book_6", D5, "cover-6", "book", "1/15"))
    order = []
    for tid, y, pic, kind, count in first:
        x, vis, _ = thing(tid)
        b.teleport(x, y)
        b.tap("e")
        ok &= check(wait_js(b, f"{S}.viewing", 2) and b.eval(shown) == pic, f"{tid}: E shows it close", b.eval(shown))
        wait(0.3)
        ok &= check(hud()[kind] == "", f"  its count not on while it shows", hud())
        b.shot(f"keeps-{pic}")
        wait(0.4)
        b.tap("e")
        ok &= check(wait_js(b, f"!{S}.viewing", 2), "  a key closes it")
        wait(0.4)
        order.append(kind)
        got = hud()
        ok &= check(got[kind] == count and got["order"] == order, f"  and its count comes on: {count}", got)
    x, _, _ = thing("keep_feather")
    b.teleport(x, D7)
    b.eval(f"{W}.take({W}.things.find(t => t.id === 'keep_feather'))")      # (from the air hockey table: taken as E would)
    wait_js(b, f"{S}.viewing", 2)
    ok &= check(hud()["cat"] == "1/8", "a second find: the count as it was while it shows", hud())
    wait(0.5)
    b.tap("e")
    wait_js(b, f"!{S}.viewing", 2)
    wait(0.4)
    ok &= check(hud()["cat"] == "2/8", "  and up by one once it is closed", hud())
    b.eval(f"{W}.giveBook(9)")                # (a book handed to her: the engineer's, as from his hand)
    ok &= check(wait_js(b, f"{S}.viewing", 2) and b.eval(shown) == "cover-9", "a book given: its cover shows", b.eval(shown))
    wait(0.5)
    ok &= check(hud()["book"] == "1/15", "  the books' count as it was while it shows", hud())
    b.tap("e")
    wait_js(b, f"!{S}.viewing", 2)
    wait(0.4)
    ok &= check(hud()["book"] == "2/15", "  and up by one once it is closed", hud())

    # His four (§4 2.1): nowhere before his table scene; each in its place after it.
    his = ("keep_tshirt", "keep_sleepmask", "keep_handheld", "keep_pick")
    before = {t: thing(t)[1] for t in his}
    ok &= check(not any(before.values()), "his four places empty before the table scene", before)
    b.eval(f"{S}.progress.setFlag('table')")
    wait(0.3)
    after = {t: thing(t)[1] for t in his}
    ok &= check(all(after.values()), "and each holding its thing after it", after)
    x, _, _ = thing("keep_tshirt")
    b.teleport(x, D12)
    b.tap("e")
    ok &= check(wait_js(b, f"{S}.viewing", 2) and b.eval(shown) == "tshirt", "his t-shirt: E shows it close", b.eval(shown))
    wait(0.7)
    ok &= check(hud()["him"] == "", "  his count not on while it shows", hud())
    b.tap("e")
    wait_js(b, f"!{S}.viewing", 2)
    wait(0.4)
    got = hud()
    ok &= check(got["him"] == "1/4" and got["order"] == ["cat", "her", "book", "him"], "  and his count comes on, last in the row", got)
    b.shot("keeps-hud")

    # The desk and the bed seen close (drawn from the user's arrangement, tools/arrange.html, 2026-12-02): a thing is
    # there when some px that are its alone (it drawn alone as the game draws it, and no other thing's there) differ from
    # the bare picture; a thing not found has all of those bare.
    compare = ("((scene, list) => { const s = window.__ship, w = s.world, A = s.cache.json.get(scene + '-arrangement');"
               " const px = img => { const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;"
               " const x = c.getContext('2d'); x.drawImage(img, 0, 0); return x.getImageData(0, 0, img.width, img.height).data; };"
               " const seenImg = s.textures.get(scene + '-seen').getSourceImage(), W = seenImg.width, H = seenImg.height;"
               " const seen = px(seenImg), bare = px(s.textures.get(scene + '-bare').getSourceImage());"
               " const own = {}; for (const t of A.things) { const c = document.createElement('canvas'); c.width = W; c.height = H;"
               " const x = c.getContext('2d'); w.drawArranged(x, t, A.smooth !== false); own[t.key] = x.getImageData(0, 0, W, H).data; }"
               " const differs = i => seen[i] !== bare[i] || seen[i + 1] !== bare[i + 1] || seen[i + 2] !== bare[i + 2];"
               " const keys = A.things.map(t => t.key), out = {};"
               " for (const k of list) { let d = false; for (let i = 3; i < seen.length; i += 4)"
               " if (own[k][i] > 0 && !keys.some(j => j !== k && own[j][i] > 0) && differs(i - 3)) { d = true; break; } out[k] = d; }"
               " return out; })")
    desk = ["flag", "plant", "bookmark", "pad", "tshirt", "sleepmask", "handheld", "pick"]
    bed = ["massage", "car", "owl", "feather", "snack", "ball", "wool", "sardines"]
    own = b.eval(f"(r => [r.door, r.floor])({S}.rooms.find(r => r.route === 'cabin'))")
    def seen(scene, things, found):
        if scene == "desk":
            b.teleport(own[0] + 51, own[1], route="cabin")
        else:
            b.teleport(b.eval(f"{W}.data.finale.home.catX") - 6, own[1], route="cabin")
        b.tap("e")
        wait_js(b, f"{S}.viewing", 2)
        got = b.eval(f"{compare}('{scene}', {json.dumps(things)})")
        res = check(got == {k: k in found for k in things}, f"the {scene} seen close: {len(found)} found, each there, the rest bare", got)
        b.shot(f"keeps-{scene}-{len(found)}")
        wait(0.5)
        b.tap("e")
        wait_js(b, f"!{S}.viewing", 2)
        wait(0.3)
        return res
    ok &= seen("desk", desk, ["flag", "tshirt"])                       # (what she found above)
    b.eval(f"(s => {{ for (const k of {json.dumps(desk)}) {{ const w = 'keep:' + (['tshirt', 'sleepmask', 'handheld', 'pick'].includes(k) ? 'him' : 'her') + ':' + k;"
           " if (!s.save.keeps.includes(w)) s.save.keeps.push(w); } })(window.__ship)")
    ok &= seen("desk", desk, desk)
    ok &= check(b.errors == [], "no errors", b.errors)
    # Bumbot's bed, on the day after (book 5, on the bed, taken first).
    for q, found in (("ball,car", ["ball", "car"]), ("bed", bed)):
        b.open(f"?reset&play&at=cabin&did=catch,home&books=5&keeps={q}")
        b.eval("window.__skipCloseups = false")
        ok &= seen("bed", bed, found)
    ok &= check(b.errors == [], "no errors", b.errors)
    return ok


def scenario_region3__lookout(b):
    """Look-out 1 (plan-the-rest §5 3.1; the user, 2026-11-23): at the Stardust balcony's rail, half a second standing
    still eases the camera aft and down to the stage, deck 6 opened under deck 7 (both cut open); a step and it comes
    back to her, deck 6 closed again. Hopping the rail, both decks stay open as she falls, nothing after she lands."""
    S = "window.__ship"
    L = f"{S}.world.movers.find(m => m.def?.id === 'look_stardust')"
    b.open("?reset&play&at=balcony7")
    wait(0.4)
    x = b.eval(f"{L}.def.x")
    b.teleport(x - 2, D7)
    ok = check(b.eval(f"{L}.k") == 0, "on the spot, at first: her own view")
    wait(2.6)
    v = b.eval(f"[{L}.k, {S}.shellAlpha[6], {S}.shellAlpha[7], {S}.cameras.main.midPoint.x - {S}.player.x, !!{S}.cameras.main._follow]")
    ok &= check(v[0] == 1 and v[1] == 0 and v[2] == 0 and v[3] > 150 and not v[4],
                "standing still: the camera out over the stage, decks 6 and 7 both open", v)
    b.key("left", True); wait(0.3); b.key("left", False)
    wait(1.2)
    v = b.eval(f"[{L}.k, {S}.shellAlpha[6], JSON.stringify({S}.world.lookOpen), !!{S}.cameras.main._follow]")
    ok &= check(v[0] == 0 and v[1] == 1 and v[2] == "{}" and v[3], "a step: back to her, deck 6 closed, the follow hers", v)
    # Over the rail: both open all the way down.
    b.teleport(x - 2, D7)
    wait(0.2)
    b.key("right", True); b.key("space", True)
    seen = []
    for _ in range(20):
        wait(0.05)
        seen.append(b.eval(f"[{S}.player.x > {L}.def.drop.x0 && {S}.player.y > {D7} + 20 && {S}.player.y < {D6} - 20, {S}.shellAlpha[6], {S}.shellAlpha[7]]"))
        if len(seen) == 6:
            b.key("space", False)
    b.key("right", False); b.key("space", False)
    falling = [q for q in seen if q[0]]
    ok &= check(falling and all(q[1] == 0 and q[2] == 0 for q in falling), "falling to the stage: both decks open the whole way", falling)
    wait(1.5)
    v = b.eval(f"[{S}.player.y, JSON.stringify({S}.world.lookOpen), {S}.shellAlpha[6], {S}.shellAlpha[7]]")
    ok &= check(v[0] == D6 and v[1] == "{}" and v[2] == 0 and v[3] == 1, "landed: the stage hers, deck 7 closed again", v)
    return ok


def scenario_region6__towelwar(b):
    """Deck 11's two ladies and their towel (VS, the user, 2026-12-13; src/world/towelwar.js): the tug, always tight; either of
    them bounces her, from both sides; over the near one onto the towel, up off it and on clear of the far one, both ways, her
    head under deck 12; her dash through, the towel flown up and tight again; a tangerine off the towel, into the pool, where it
    floats in the water; a load walked past them; out of the pool, only stopped."""
    S, W = "window.__ship", "window.__ship.world"
    T = f"{W}.towelWar"
    st = lambda: js(b, f"{T}.state()")
    put = lambda x: (wait(1.3), b.eval(f"{S}.lastMishap = null"), b.teleport(x, D11), wait(1.2))
    hit = f"{S}.lastMishap?.id ?? null"

    def over(key, way, short):
        """Run at them, jump `short` px before the near one: (dented, sprung, the least y, where she came down, hit)."""
        near = st()["ladies"][0 if way > 0 else 1]
        b.key(key, True)
        dent, sprung, top, jumped, down, end = False, 0, 9999, False, None, now() + 4
        while now() < end:
            s, q = b.state(), st()
            if not jumped and (near - s["x"]) * way <= short:
                b.key("space", True)
                jumped = True
            dent |= q["dented"]
            sprung = q["sprung"] or sprung
            top = min(top, s["y"])
            if js(b, hit) or (sprung and not q["sprung"] and not q["dented"]):
                down = s["x"]
                break
            wait(1 / 60)
        b.key("space", False)
        b.key(key, False)
        return dent, sprung, top, down, js(b, hit)

    b.open("?reset&play&at=towelwar11&cards=all&tangerines=infinite")
    wait(0.5)
    q = st()
    seen, tops = set(), set()
    for _ in range(20):
        seen.add(st()["frame"])
        tops.add(round(st()["z"] - st()["a"]))
        wait(0.1)
    ok = check(len(seen) >= 12 and max(tops) - min(tops) <= 2, "the tug goes on, the towel as long in every frame", (sorted(seen), sorted(tops)))
    for key, x, what in (("right", q["ladies"][0] - 130, "the coral one"), ("left", q["ladies"][1] + 58, "the purple one")):
        put(x)
        b.hold(key, 1.4)
        ok &= check(js(b, hit) == "46", f"run into {what}: she bounces off", js(b, hit))
        ok &= check(wait_js(b, f"{S}.mode === 'play'", 8), "then her checkpoint", b.state())
    b.shot("region6-towelwar")
    for key, way, x, shorts in (("right", 1, q["ladies"][0] - 190, (42, 66)), ("left", -1, q["ladies"][1] + 70, (40, 62))):
        for short in shorts:
            put(x)
            dent, sprung, top, down, h = over(key, way, short)
            far = q["ladies"][1 if way > 0 else 0]
            ok &= check(dent and sprung * way >= 139 and h is None and down is not None and (down - far) * way > 25 and D11 - top <= 69,
                        f"jumped {short} px short, going {key}: the dent, up and on, down past the far one", (dent, sprung, top, down, h))
    put(q["ladies"][0] - 130)
    b.key("right", True)
    hold_until(b, [], lambda s: s["x"] > q["ladies"][0] - 75, 3)
    b.tap("d")
    flew = wait_js(b, f"{T}.state().flying !== null && {T}.state().pic >= 16", 1.5)
    past = wait_js(b, f"{S}.player.x > {q['ladies'][1] + 10}", 2)
    b.key("right", False)
    ok &= check(flew and past and js(b, hit) is None, "dashed through, the towel up over her, nobody bounces her", (flew, past, js(b, hit)))
    ok &= check(wait_js(b, f"{T}.state().flying === null && {T}.state().pic < 16", 3), "and it is tight between them again")
    wait(1.5)
    put(js(b, f"{W}.data.lido.pools[0].x0") - 340)
    b.hold("right", 0.03)
    b.key("up", True)
    b.tap("f")
    b.key("up", False)
    up = wait_js(b, f"{S}.loose.all.some(t => t.towelWay)", 3)
    float_ = wait_js(b, f"{S}.loose.all.some(t => t.floating)", 4)
    wait(2.0)
    f = js(b, f"(t => t && [t.img.y, t.pool.y, t.img.depth < {S}.DEPTH.poolWater && t.img.depth > {S}.DEPTH.poolTank])({S}.loose.all.find(t => t.floating))")
    ok &= check(up and float_ and f and 0 <= f[0] - f[1] <= 4 and f[2], "a lobbed tangerine springs off the towel and floats in the pool's water", (up, float_, f))
    # Out of the pool with the way held: only stopped at her side.
    pool = js(b, f"{W}.data.lido")["pools"][0]
    put(pool["x0"] + 110)
    b.key("left", True)
    wait(1.6)
    b.key("space", True)
    wait(0.4)
    b.key("space", False)
    wait(1.5)
    s = b.state()
    b.key("left", False)
    ok &= check(js(b, hit) is None and s["mode"] == "play" and s["x"] >= q["ladies"][1] + 25, "out of the pool, the way held: only stopped", (js(b, hit), s))
    # With a load she walks past in front of them.
    b.open("?reset&play&at=towelwar11&cards=all&carry=lunch")
    wait(0.5)
    b.hold("right", 2.2)
    s = b.state()
    ok &= check(js(b, hit) is None and js(b, f"!!{W}.carry") and s["x"] > q["ladies"][1], "with a load in her hands she walks past them", s)
    return ok


def scenario_region6__cold(b):
    """The pools without the Gdańsk winter swimmers' badge (the user, 2026-12-03: "Without it, she probes the water with
    her leg and goes: Brrrr"): walked up to a rim she stops short of the water, her toe to it, her shiver and "Brrrr!";
    pushing on, no second probe until she has stepped back; jumped in, a splash and a jump straight back out onto the rim
    she came from, never swimming, then turned to the water at once, a probe; with the badge she walks straight in and
    swims."""
    S, W = "window.__ship", "window.__ship.world"
    b.open("?reset&play&at=pool")
    wait(0.4)
    pool = js(b, f"{W}.data.lido")["pools"][0]
    rim = pool["x0"] - 8
    anim = f"({S}.player.anims.currentAnim && {S}.player.anims.currentAnim.key)"
    ok = check(not js(b, f"{S}.maySwim()"), "a new game: no badge, no swimming")
    b.teleport(pool["x0"] - 38, D11)
    wait(0.5)
    b.key("right", True)
    probe = wait_js(b, f"{anim} === 'her-probe'", 3)
    s = b.state()
    ok &= check(probe and s["x"] == rim and s["mode"] == "scripted", "at the rim she stops short of the water and probes it", s)
    brrr = wait_js(b, f"{anim} === 'her-shiver' && {S}.alert.visible && {S}.alert.text === 'Brrrr!'", 3)
    ok &= check(brrr, "then her shiver, and \"Brrrr!\" over her", js(b, f"[{anim}, {S}.alert.text]"))
    s = hold_until(b, [], lambda s: s["mode"] == "play", 4)
    wait(1.0)
    s = b.state()
    ok &= check(s["mode"] == "play" and s["x"] == rim and s["y"] == D11 and js(b, f"{anim}") != "her-probe",
                "hers again on the rim, pushing on: held there, no second probe", (s, js(b, f"{anim}")))
    b.key("right", False)
    b.hold("left", 0.2)            # (the two ladies at their towel stand 46 px from the rim)
    b.key("right", True)
    ok &= check(wait_js(b, f"{anim} === 'her-probe'", 3), "stepped back and come again: she probes again")
    b.key("right", False)
    hold_until(b, [], lambda s: s["mode"] == "play", 6)
    # Jumped in: a splash, "Brrrr!", back out onto the rim she came from.
    b.teleport(pool["x0"] - 40, D11)
    wait(0.4)
    b.key("right", True)
    hold_until(b, [], lambda s: s["x"] > pool["x0"] - 30, 2)
    b.tap("space")
    went = wait_js(b, f"{S}.mode === 'scripted' && {S}.player.y > {D11 + 14}", 3)
    b.key("right", False)
    modes, early, landed = set(), False, False
    end = now() + 6
    while now() < end:
        s = b.state()
        modes.add(s["mode"])
        said = js(b, f"{S}.alert.visible && {S}.alert.text === 'Brrrr!'")
        on_rim = s["y"] in (D11, D11 + 1) and abs(s["x"] - rim) <= 1      # (her shiver 1 px low, trembling a px)
        early |= bool(said and not on_rim)
        landed |= bool(said and on_rim)
        if s["mode"] == "play" and s["y"] == D11:
            break
        wait(0.05)
    s = b.state()
    ok &= check(went and "swim" not in modes and s["x"] == rim and s["y"] == D11 and s["mode"] == "play",
                "jumped in: a splash, a jump straight back out onto the rim she came from, never swimming", (went, modes, s))
    ok &= check(landed and not early, "\"Brrrr!\" once she has landed back on the rim, not in the water or the flight",
                (landed, early))
    # (Out of the water her back is to it: turned to it again, she probes; she stood frozen there, the user: "she glitches".)
    b.key("right", True)
    turned = wait_js(b, f"{anim} === 'her-probe' && !{S}.player.flipX", 2)
    b.key("right", False)
    ok &= check(turned and b.state()["x"] == rim, "and turned to the water at once from there: she faces it and probes", b.state())
    # With the badge: straight in.
    b.open("?reset&play&at=pool&did=morsow")
    wait(0.4)
    b.teleport(pool["x0"] - 38, D11)
    wait(0.4)
    s = hold_until(b, "right", lambda s: s["mode"] == "swim", 3)
    ok &= check(s["mode"] == "swim", "with the badge she walks straight in and swims", s)
    return ok


def scenario_region6__swim(b):
    """Her swimming, enriched (the user, 2026-11-25): a full stroke while she moves; at rest the stroke runs out to its
    glide and she comes upright, kneeling on the pool's floor with her head out, bobbing; a way pressed, she is back in
    her stroke; out of the water by a jump from upright too."""
    S, W = "window.__ship", "window.__ship.world"
    b.open("?reset&play&at=pool&cards=all")
    wait(0.4)
    L = js(b, f"{W}.data.lido")
    pool = L["pools"][0]
    anim = f"({S}.player.anims.currentAnim && {S}.player.anims.currentAnim.key)"
    b.teleport(pool["x0"] + 120, D11)
    ok = check(wait_js(b, f"{S}.mode === 'swim'", 2), "in the first pool: she swims", b.state())
    surface, bottom = js(b, f"{S}.pool.y"), js(b, f"{S}.pool.bottom")
    x0 = b.state()["x"]
    b.key("right", True)
    seen = set()
    end = now() + 1.4
    while now() < end:
        wait(1 / 30)
        seen.add(js(b, f"{S}.player.anims.currentFrame.index"))
    st = b.state()
    ok &= check(js(b, f"{anim}") == "her-swim" and len(seen) == 16 and st["y"] == surface + 21 and 80 < st["x"] - x0 < 110,
                "her stroke: all sixteen frames of it, the waterline at her shoulders, 70 px a second", (len(seen), st, x0))
    ok &= check(js(b, f"{S}.swimG.visible && {S}.swimG.depth > {S}.DEPTH.poolWater"), "rings in the surface where she breaks it")
    b.key("right", False)
    x1 = b.state()["x"]
    ok &= check(wait_js(b, f"{S}.swimUp >= 1 && {anim} === 'her-swim-tread'", 3), "at rest she comes upright and bobs there", js(b, f"[{S}.swimUp, {anim}]"))
    st = b.state()
    ok &= check(st["y"] == bottom and st["x"] == x1, "kneeling on the pool's floor, where she stopped", (st, bottom, x1))
    b.shot("region6-swim-up")
    wait(3)
    ok &= check(js(b, f"{anim}") == "her-swim-tread" and b.state()["y"] == bottom, "and stays so for as long as she rests")
    b.key("left", True)
    ok &= check(wait_js(b, f"{S}.swimUp === 0 && {anim} === 'her-swim'", 1), "a way pressed: back down into her stroke", js(b, f"[{S}.swimUp, {anim}]"))
    wait(0.5)
    st = b.state()
    ok &= check(st["x"] < x1 - 20 and st["y"] == surface + 21 and js(b, f"{S}.player.flipX"), "and she swims the other way", st)
    b.key("left", False)
    ok &= check(wait_js(b, f"{S}.swimUp >= 1", 3), "at rest again: upright")
    b.tap("space")
    ok &= check(wait_js(b, f"{S}.mode === 'play'", 1) and js(b, f"{S}.swimUp") == 0, "a jump takes her out of the water from upright too", b.state())
    ok &= check(wait_js(b, f"{S}.mode === 'swim'", 2) and js(b, f"{anim}") == "her-swim" and js(b, f"{S}.swimUp") == 0,
                "and back in it she is in her stroke", (b.state(), js(b, f"{anim}")))
    return ok


def scenario_region6__tub(b):
    """The hot tub after near-catch 5 (the secrets' refinement 15, the user, 2026-12-05): its water bubbles all the while;
    E, she goes to the foot of its steps, her own clip in (her own picture hidden), her soak with the steam, out on a
    key after a moment, down the steps to where she began, and the chime."""
    S, W = "window.__ship", "window.__ship.world"
    b.open("?reset&play&at=pool&did=bb5")
    wait(0.4)
    L = js(b, f"{W}.data.lido")
    st = f"{W}.story"
    f0 = js(b, f"{st}.tubWater.frame.name")
    wait(0.5)
    ok = check(js(b, f"{st}.tubWater.visible") and js(b, f"{st}.tubWater.frame.name") != f0, "the tub's water bubbles", f0)
    b.teleport(L["tubX"] - 20, D11)
    wait(0.3)
    # (It pulses where E would act, by its water's own frames: the user, "Why the bath isn't pulsing?")
    hl = js(b, f"JSON.stringify({S}.highlight.state())")
    ok &= check("thing:sec_hottub" in hl and not js(b, f"{st}.tubWater.frame.name").endswith("-w20"), "at the tub it pulses, its bubbling water too", hl)
    b.tap("e")
    ok &= check(wait_js(b, f"{st}.tubClip.visible && !{S}.player.visible", 3), "E: she goes to its steps, her own clip in, her picture hidden")
    ok &= check(wait_js(b, f"{st}.soaking && {st}.steamFrom != null", 4), "in, she soaks; the steam rises")
    b.shot("region6-tub")
    wait(2.0)
    ok &= check("sec_hottub" not in save_list(b, "seen"), "no chime while she soaks")
    b.tap("right")
    ok &= check(wait_js(b, f"{S}.mode === 'play' && {S}.player.visible && !{st}.tubClip.visible", 4) and "sec_hottub" in save_list(b, "seen"),
                "a key: out and down the steps, where she began; the chime")
    ok &= check(abs(b.state()["x"] - (L["tubX"] + js(b, f"{st}.tubMeta.stand"))) < 1 and b.state()["y"] == D11 and js(b, f"{S}.player.flipX"),
                "she stands at the steps' foot, facing forward as she walked down them", b.state())
    b.teleport(L["tubX"] - 80, D11)
    ok &= check(wait_js(b, f"{st}.tubWater.frame.name.endsWith('-w20') && !{S}.highlight.state().length", 3),
                "away from it, its water washed again as the tub, bubbling on", js(b, f"{st}.tubWater.frame.name"))
    return ok


def scenario_region6__deck(b):
    """Near-catch 5 from the deck between the pools (docs/pool-remake-log.md): she dives at him, he hops over her dive,
    and she is in the pool under him; the scene goes on from there as from the water."""
    S, W = "window.__ship", "window.__ship.world"
    b.open("?reset&play&at=pool&cards=all")
    wait(0.4)
    L = js(b, f"{W}.data.lido")
    rim = L["pools"][0]["x1"]
    b.eval(f"{W}.story.poolCat.gone = true")
    b.teleport(L["leverX"] + 40, D11)
    b.eval(f"{W}.story.poolCat.gone = false")
    ok = check(wait_js(b, f"{S}.mode === 'scripted'", 2), "on the deck beside him: the scene starts")
    ok &= check(wait_js(b, f"{S}.player.depth === {S}.DEPTH.swimmer && {S}.player.x < {rim}", 5), "her dive at him ends in the pool", b.state())
    ok &= check(wait_js(b, f"{W}.story.poolCat.sprite.y === {D11} && Math.abs({S}.player.x - {rim - 23}) < 2", 4),
                "he is back at the rim where he sat, she in the water under him", b.state())
    ok &= check(wait_js(b, f"{S}.save.flags.includes('bb5')", 14) and b.state()["mode"] == "swim", "and the rest as from the water: she is swimming as the pool drains", b.state())
    ok &= check(wait_js(b, f"{S}.mode === 'play' && {S}.player.y === {D11 + 32}", 8), "the water gone, she stands in the empty tank", b.state())
    return ok


def scenario_region6__lookout(b):
    """Look-out 5 (the user, 2026-11-23): at the Great Outdoors' stern rail, half a second standing still zooms the camera
    out aft to the stern's half of the ship and the sea past it, every deck closed as from outside; a step and it is back
    with her, at play's zoom, its bounds as they were."""
    S = "window.__ship"
    L = f"{S}.world.movers.find(m => m.def?.id === 'look_outdoors')"
    b.open("?reset&play&at=diner")
    wait(0.4)
    x = b.eval(f"{L}.def.x")
    b.teleport(x, D11)
    ok = check(b.eval(f"{S}.cameras.main.zoom") == 2, "on the spot, at first: play's zoom")
    wait(2.8)
    v = b.eval(f"[{L}.k, {S}.cameras.main.zoom, {S}.cameras.main.worldView.x, {S}.cameras.main.worldView.right, {S}.viewDeck, {S}.cameras.main.useBounds]")
    x0, x1 = b.eval(f"{L}.def.frame")
    ok &= check(v[0] == 1 and v[1] < 0.2 and abs(v[2] - x0) < 2 and abs(v[3] - x1) < 2 and v[4] is None and not v[5],
                "standing still: zoomed out to its frame, every deck closed", v)
    b.key("left", True); wait(0.3); b.key("left", False)
    wait(1.2)
    v = b.eval(f"[{L}.k, {S}.cameras.main.zoom, !!{S}.cameras.main._follow, {S}.cameras.main.useBounds, {S}.world.lookFar]")
    ok &= check(v == [0, 2, True, True, 0], "a step: back with her, play's zoom and bounds", v)
    return ok


def scenario_region9__lookout(b):
    """Look-out 4 (the user, 2026-11-23): at the Spinnaker's balcony's forward end (from the windscreen to the first
    palm), half a second standing still zooms the camera out forward over the bow (look-out 5's mirror), every deck
    closed; walking off the spot and it is back with her."""
    S = "window.__ship"
    L = f"{S}.world.movers.find(m => m.def?.id === 'look_spinnaker')"
    b.open("?reset&play&cards=all&at=spinnaker")
    wait(0.4)
    x, reach = b.eval(f"[{L}.def.x, {L}.def.reach]")
    b.teleport(x + reach + 40, D12)
    wait(0.3)
    ok = check(b.eval(f"{S}.cameras.main.zoom") == 2, "on the balcony, at first: play's zoom")
    # (Walked into the windscreen, as the user stood: the spot reaches it.)
    hold_until(b, "left", lambda s: False, timeout=2.5)
    wait(2.8)
    v = b.eval(f"[{L}.k, {S}.cameras.main.zoom, {S}.cameras.main.worldView.x, {S}.cameras.main.worldView.right, {S}.viewDeck, {S}.cameras.main.useBounds]")
    x0, x1 = b.eval(f"{L}.def.frame")
    ok &= check(v[0] == 1 and v[1] < 0.2 and abs(v[2] - x0) < 2 and abs(v[3] - x1) < 2 and v[4] is None and not v[5],
                "against the windscreen, still: zoomed out forward over the bow, every deck closed", v)
    hold_until(b, "right", lambda s: s["x"] > x + reach + 8)
    wait(1.2)
    v = b.eval(f"[{L}.k, {S}.cameras.main.zoom, !!{S}.cameras.main._follow, {S}.cameras.main.useBounds, {S}.world.lookFar]")
    ok &= check(v == [0, 2, True, True, 0], "off the spot: back with her, play's zoom and bounds", v)
    return ok


def scenario_deck4__porthole(b):
    """Look-out 2 (the user, 2026-11-23): deck 4's aft porthole by E: she turns her back to us at it, and the outside
    view (O) shows; a movement key brings the camera back to her."""
    S = "window.__ship"
    b.open("?reset&play&at=wake4")
    wait(0.4)
    x = b.eval(f"{S}.world.things.find(t => t.id === 'look_wake').x")
    b.teleport(x - 10, D4)
    wait(0.3)
    b.tap("e")
    wait(0.2)
    v = b.eval(f"[{S}.player.frame.name, {S}.herFrames.back, {S}.player.x]")
    ok = check(v[0] == v[1] and v[2] == x, "E: she steps to the porthole and turns her back to us", v)
    wait(0.6)
    ok &= check(b.eval(f"!!{S}.overview?.porthole"), "the outside view shows")
    b.key("right", True); wait(0.2); b.key("right", False)
    wait(0.3)
    v = b.eval(f"[!!{S}.overview, {S}.mode, !!{S}.cameras.main._follow]")
    ok &= check(not v[0] and v[1] == "play" and v[2], "a movement key: back with her", v)
    return ok


SCENARIOS = {name[len("scenario_"):].replace("__", "."): fn for name, fn in globals().items() if name.startswith("scenario_")}


def expand(names):
    """Each name as asked, or a scenario's name standing for itself and all its cases."""
    out = []
    for n in names:
        group = [k for k in SCENARIOS if k == n or k.startswith(n + ".")] or [n]
        out += [k for k in group if k not in out]
    return out


# Run in real time whatever the flag (docs/plan-fast-tests.md §3.3): the sound keeps the audio
# context's own clock, and `boot` is the proof that the game's own loop still runs.
REAL_TIME = {"sound", "sound.walls", "boot"}
LAST = OUT / "last.json"       # the last run: what failed, and every scenario's time


def load_last():
    try:
        return json.loads(LAST.read_text(encoding="utf-8"))
    except Exception:
        return {"failed": [], "times": {}}


def save_last(results, real):
    last = load_last()
    last["failed"] = [n for n, (ok, _) in results.items() if not ok]
    for n, (_, secs) in results.items():
        last["times"][n + (" (real)" if real or n in REAL_TIME else "")] = round(secs, 1)
    OUT.mkdir(exist_ok=True)
    LAST.write_text(json.dumps(last, indent=1), encoding="utf-8")


def clean_leftovers():
    """Closes every test browser whose starting process is gone, and removes the profile folder of
    every test browser that is not running (docs/plan-fast-tests.md §3.4)."""
    import psutil
    norm = lambda d: os.path.normcase(os.path.abspath(d))
    used, closed = set(), 0
    for proc in psutil.process_iter(["name", "cmdline", "ppid"]):
        try:
            if not (proc.info["name"] or "").lower().startswith("chrome"):
                continue
            cmd = proc.info["cmdline"] or []
            prof = next((a.split("=", 1)[1] for a in cmd if a.startswith("--user-data-dir=") and "bumbusik-chrome-" in a), None)
            if not prof:
                continue
            if any(a.startswith("--type=") for a in cmd) or psutil.pid_exists(proc.info["ppid"]):
                used.add(norm(prof))     # (a browser's helper, or a browser whose test still runs)
                continue
            for c in proc.children(recursive=True):
                c.kill()
            proc.kill()
            closed += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    gone = 0
    for d in Path(tempfile.gettempdir()).glob("bumbusik-chrome-*"):
        if d.is_dir() and norm(d) not in used:
            shutil.rmtree(d, ignore_errors=True)
            gone += 1
    if closed or gone:
        print(f"(leftover test browsers closed: {closed}; profile folders removed: {gone})")


def run_here(names, real):
    """The scenarios one after another, in this process, one browser."""
    b = Browser()
    results = {}
    try:
        for name in names:
            b.stepped = not real and name not in REAL_TIME
            t0, errors = time.time(), len(b.errors)
            print(name + ("" if b.stepped else "  (real time)"), flush=True)
            try:
                ok = SCENARIOS[name](b)
            except Exception as e:
                ok = False
                print(f"  FAIL  {type(e).__name__}: {e}")
            if len(b.errors) > errors:
                ok = False
                print("  console errors:")
                for e in dict.fromkeys(b.errors[errors:]):
                    print("    ", e)
            results[name] = (bool(ok), time.time() - t0)
            print(f"  ({results[name][1]:.1f} s)", flush=True)
    finally:
        b.close()
    return results


def run_parallel(names, jobs, real):
    """A process and a browser for each scenario, `jobs` at a time; the output of each printed
    whole, in the order asked."""
    def one(name):
        t0 = time.time()
        r = subprocess.run([sys.executable, __file__, "--child", "--seed", str(SEED[0])] + (["--real"] if real else []) + [name],
                           capture_output=True, text=True, errors="replace", cwd=str(ROOT))
        lines = [l for l in (r.stdout + r.stderr).splitlines() if not l.startswith(("screenshots:", "PASS", "FAILED"))]
        return name, "\n".join(lines), r.returncode == 0, time.time() - t0

    results, done, shown = {}, {}, 0
    with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
        # (The longest first, by their last times, so that none is left running alone at the end.)
        times = load_last()["times"]
        for fut in concurrent.futures.as_completed([pool.submit(one, n) for n in sorted(names, key=lambda n: -times.get(n, 10))]):
            name, text, ok, secs = fut.result()
            done[name] = (text, ok, secs)
            while shown < len(names) and names[shown] in done:
                text, ok, secs = done[names[shown]]
                print(text, flush=True)
                results[names[shown]] = (ok, secs)
                shown += 1
    return results


def main():
    sys.stdout.reconfigure(errors="replace")  # the Windows console can't print every emoji
    args = sys.argv[1:]
    real, child = "--real" in args, "--child" in args
    if "--seed" in args:
        SEED[0] = int(args[args.index("--seed") + 1])
    jobs = int(args[args.index("-j") + 1]) if "-j" in args else 1
    names = [a for i, a in enumerate(args) if not a.startswith("-") and not (i and args[i - 1] in ("-j", "--seed"))]
    if "--times" in args:
        times = load_last()["times"]
        for n, secs in sorted(times.items(), key=lambda kv: -kv[1]):
            print(f"{secs:8.1f} s  {n}")
        print(f"{sum(times.values()):8.1f} s  in all, one after another")
        return
    if "--failed" in args:
        names = load_last()["failed"]
        if not names:
            print("nothing failed in the last run")
            return
    # (A child runs the one scenario it was given: expanded again there, every case ran twice, once in its group's process and once in its own; 2026-12-17.)
    names = names if child else expand(names) if names else list(SCENARIOS)
    unknown = [n for n in names if n not in SCENARIOS]
    if unknown:
        print("no such scenario:", ", ".join(unknown))
        sys.exit(2)
    if not child:
        clean_leftovers()
    t0 = time.time()
    results = run_parallel(names, jobs, real) if jobs > 1 and len(names) > 1 else run_here(names, real)
    all_ok = all(ok for ok, _ in results.values())
    if not child:
        save_last(results, real)
        failed = [n for n, (ok, _) in results.items() if not ok]
        if len(names) > 1:
            print(f"{len(names)} scenarios in {time.time() - t0:.1f} s" + (f"; failed: {', '.join(failed)}" if failed else ""))
    print("screenshots:", OUT)
    print("PASS" if all_ok else "FAILED")
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
