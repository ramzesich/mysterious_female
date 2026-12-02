"""Every piece the map and the world hold on a deck between two metres: the map's props, decor and signs, the world's
things, people, pickups and rooms, the doors, stairs, lifts and trunks (the Design session, 2026-12-02; reads only).
Run from the repo:  python docs/part-11-round-3/deck6-forward/pieces.py <deck> <m0> <m1> [route]"""
import json
import sys
import pathlib

ROOT = pathlib.Path.cwd()
deck, m0, m1 = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
route = sys.argv[4] if len(sys.argv) > 4 else "inside"
w = json.loads((ROOT / "maps" / "world.json").read_text(encoding="utf-8"))
m = json.loads((ROOT / "maps" / "ship.json").read_text(encoding="utf-8"))
M = lambda x: round((x - 480) / 48, 2)
FLOOR = 1568 - (deck - 4) * 144


def on_deck(y):
    return FLOOR - 143 <= y <= FLOOR + 8


rows = []
for layer in m["layers"]:
    if layer["type"] != "objectgroup":
        continue
    for o in layer["objects"]:
        t = o.get("type") or o.get("class")
        p = {q["name"]: q["value"] for q in o.get("properties", [])}
        if t in ("prop", "decor", "sign", "place"):
            if route != "inside" or not on_deck(o["y"]):
                continue
            x = M(o["x"])
            if m0 <= x <= m1:
                name = p.get("frame") or p.get("text") or o.get("name") or ""
                up = FLOOR - o["y"]
                extra = {k: v for k, v in p.items() if k in ("depth", "after", "until", "flip", "look", "text", "id") and v not in ("", None)}
                rows.append((x, t, f"{name}", f"{'up ' + str(round(up)) if abs(up) > 1 else ''} {json.dumps(extra, ensure_ascii=False) if extra else ''}"))
        elif t == "stairs":
            pts = [(o["x"] + q["x"], o["y"] + q["y"]) for q in o["polyline"]]
            for (px, py), end in zip(pts, ("foot", "head")):
                if abs(py - FLOOR) < 8 and m0 <= M(px) <= m1 and route == "inside":
                    rows.append((M(px), "STAIRS", o["name"] + ":" + end, p.get("lock", "")))
        elif t == "lift":
            if str(deck) in str(p.get("decks", "")).split(",") and m0 <= M(o["x"]) <= m1 and route == "inside":
                rows.append((M(o["x"]), "LIFT", o["name"], ""))
        elif t == "trunk":
            fl = [int(f) for f in str(p.get("floors", "")).split(",") if f]
            if FLOOR in fl and m0 <= M(o["x"]) <= m1 and route == "inside":
                rows.append((M(o["x"]), "TRUNK", o["name"], json.dumps({k: p[k] for k in ("card", "one_way") if k in p})))
        elif t == "bulkhead" and on_deck(o["y"]) and m0 <= M(o["x"]) <= m1 and route == "inside":
            rows.append((M(o["x"]), "DOOR ACROSS", o.get("name", ""), p.get("lock", "")))
for e in w["ents"]:
    if "x" not in e:
        continue
    y = e.get("floor", e.get("y"))
    if y is None or e.get("route", "inside") != route or not (FLOOR - 143 <= y <= FLOOR + 8):
        continue
    x = M(e["x"])
    lo, hi = (M(e["x0"]), M(e["x1"])) if isinstance(e.get("x0"), (int, float)) and isinstance(e.get("x1"), (int, float)) else (x, x)
    if hi < m0 or lo > m1:
        continue
    keep = {k: v for k, v in e.items() if k in ("who", "touch", "bubble", "walk", "after", "until", "frame", "thing", "what", "pose", "idle",
                                              "bounce", "roam", "stand", "browse", "flag", "face", "cover", "under", "layer") and v not in ("", None)}
    lane = f" lane {lo}-{hi}" if lo != hi else ""
    up = FLOOR - e.get("y", FLOOR)
    rows.append((x, "* " + e["kind"], e["id"] + lane, (f"up {round(up)} " if abs(up) > 1 else "") + (json.dumps(keep, ensure_ascii=False) if keep else "")))
for r in w["rooms"]:
    for door in r["doors"]:
        if door.get("outRoute", "inside") == route and abs(door["outY"] - FLOOR) < 8 and m0 <= M(door["outX"]) <= m1:
            rows.append((M(door["outX"]), "ROOM DOOR", r["id"], json.dumps({k: r.get(k) for k in ("checkpoint", "lock", "after") if r.get(k)})))
for x, kind, name, extra in sorted(rows, key=lambda r: r[0]):
    print(f"{x:7.2f}  {kind:12} {name:34} {extra}")
