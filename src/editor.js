// The placement editor (the user, 2026-12-01: "build me a tool where you are giving me the scene, the props, the NPC's,
// and I move and place them myself precisely as I see them"; "And were I would be able to draw a cable, how I see it";
// "let's not break the game with this approach"; "already placed things, layering and stuff, don't change at all").
//
// Loaded only with `?edit` in the link (the ship scene's last line of `create`); without it nothing of this file runs.
// It never changes the game's data: it moves pictures on the screen while the game stands still, and Save sends what was
// moved to the local server (tools/serve.py, POST /editor/save), which writes docs/editor/<stamp>.json and the drawings'
// PNGs beside it. The building session applies that file to the data and checks that nothing else moved.
//
// Tab: edit on/off (the game is paused while on, the camera free). In edit:
//   click a picture to select it (the topmost drawn pixel under the mouse), drag to move it (whole game px);
//   arrows: 1 px (Shift: 8 px); [ and ]: one step behind / in front of the next picture it overlaps (the panel lists
//   the layers there, front to back, her figure among them); F: mirror the selected piece;
//   Esc: deselect;
//   Delete or Backspace (or the panel's Remove): take the selected item out of the scene (saved as removed; Ctrl+Z
//   brings it back); Ctrl+Z also takes back the pen's last stroke;
//   right-drag or WASD: pan; mouse wheel: zoom;
//   the panel: the step's new pictures to add (docs/editor/palette.json), the pen, Save.
// The pen: "New drawing" opens a transparent sheet at the camera's middle; left button paints 1 game px in the chosen
// colour, right button erases; the sheet is a thing like any other (drag it with the pen off).

const S = { on: false };

export function attach(scene) {
    S.scene = scene;
    S.items = [];          // every picture moved or added: { obj, kind, id, label, x0, y0, flip0, added, drawing }
    S.sel = null;
    S.pen = null;          // the drawing being painted
    S.colour = '#18161c';
    S.zoom = 1;
    fetch('maps/ship.json').then(r => r.json()).then(m => {
        S.mapProps = [];
        for (const L of m.layers) {
            if (L.type !== 'objectgroup') continue;
            for (const o of L.objects) {
                if (o.type !== 'prop') continue;
                const p = Object.fromEntries((o.properties || []).map(q => [q.name, q.value]));
                S.mapProps.push({ name: o.name, x: o.x, y: o.y - (p.dy || 0), frame: p.frame || '', dy: p.dy || 0 });
            }
        }
    });
    fetch('docs/editor/palette.json').then(r => (r.ok ? r.json() : [])).then(p => { S.palette = p; panel(); }).catch(() => { S.palette = []; panel(); });
    window.addEventListener('keydown', onKey, true);
    const c = scene.game.canvas;
    c.addEventListener('mousedown', onDown);
    window.addEventListener('mousemove', onMove);
    window.addEventListener('mouseup', onUp);
    c.addEventListener('wheel', onWheel, { passive: false });
    c.addEventListener('contextmenu', e => { if (S.on) e.preventDefault(); });
    S.gfx = scene.add.graphics().setDepth(1e9);
    S.gfx.setVisible(false);
}

// --- On and off ------------------------------------------------------------------------------------------------
function toggle() {
    const s = S.scene, cam = s.cameras.main;
    S.on = !S.on;
    if (S.on) {
        if (!S.opened) { S.opened = true; openTake(); }
        S.follow = { x: cam.followOffset.x, y: cam.followOffset.y };
        cam.stopFollow();
        S.zoom = cam.zoom;
        s.scene.pause();
        S.gfx.setVisible(true);
    } else {
        select(null);
        stopPen();
        S.gfx.clear().setVisible(false);
        cam.setZoom(S.zoom);
        cam.startFollow(s.player, true);
        cam.setFollowOffset(S.follow.x, S.follow.y);
        s.scene.resume();
    }
    panel();
}

// A taken scene (`?edit=<folder>`): its items laid in where they were saved, its covers drawn.
function openTake() {
    const name = new URLSearchParams(location.search).get('edit');
    if (!name) return;
    const s = S.scene;
    fetch(`docs/editor/${name}/placements.json`).then(r => (r.ok ? r.json() : null)).then(t => {
        if (!t) return;
        // (The camera to the scene at once, wherever she is: the user could not find it from the link's start.)
        const xs = (t.items || []).map(q => q.x), ys = (t.items || []).map(q => q.y);
        if (xs.length) s.cameras.main.centerOn(Math.round((Math.min(...xs) + Math.max(...xs)) / 2), Math.round(Math.max(...ys) - 60));
        // (`view`: where the scene opens and how far out, { x, y, zoom } (the game's own zoom is 2): Bliss whole, the user, 2026-12-02, "I need to
        // see also the area on the right".)
        if (t.view) { s.cameras.main.setZoom(t.view.zoom ?? 1).centerOn(t.view.x, t.view.y); }
        for (const c of t.covers || []) {
            const o = s.worldLayer.list.find(q => q.texture && q.texture.key === 'shipart' && q.frame.name === c.frame && Math.abs(q.x - c.x) < 1);
            if (o) s.worldLayer.add(s.add.image(o.x, o.y, 'shipart', o.frame.name).setOrigin(0.5, 1).setFlipX(o.flipX).setDepth(c.depth));
        }
        for (const it of t.items || []) {
            if (it.removed) continue;
            const key = 'editor:' + it.id;
            const place = () => {
                const img = s.add.image(it.x, it.y, key).setOrigin(0.5, 1).setDepth(it.depth).setFlipX(!!it.flip);
                s.worldLayer.add(img);
                S.items.push({ obj: img, kind: 'new', id: it.id, label: `new ${it.id}`, src: it.src, x0: img.x, y0: img.y,
                               flip0: !!it.flip, depth0: it.depth, added: true, front: !!it.front });
                draw();
                panel();
            };
            if (s.textures.exists(key)) { place(); continue; }
            const im = new Image();
            im.onload = () => { s.textures.addImage(key, im); place(); };
            im.src = it.src;
        }
    });
}

// --- Screen to world -------------------------------------------------------------------------------------------
function world(e) {
    const s = S.scene, r = s.game.canvas.getBoundingClientRect(), cam = s.cameras.main;
    const gx = (e.clientX - r.left) * (s.game.config.width / r.width);
    const gy = (e.clientY - r.top) * (s.game.config.height / r.height);
    return cam.getWorldPoint(gx, gy);
}

// --- What is under the mouse -----------------------------------------------------------------------------------
function pickables() {
    const s = S.scene, out = [];
    const walk = list => {
        for (const o of list) {
            if (!o || !o.visible || o.alpha === 0 || o === S.gfx) continue;
            if (o.list && !o.texture) { walk(o.list); continue; }
            if (!o.texture || !o.frame || o.texture.key === '__DEFAULT' || o.texture.key === '__MISSING') continue;
            if (o.frame.width > 400 || o.frame.height > 300) continue;      // (tiles' sheets, skies, rooms' whole pictures)
            if (o === s.player) continue;
            out.push(o);
        }
    };
    walk(s.worldLayer.list);
    walk(s.children.list.filter(o => o !== s.worldLayer));
    return out.sort((a, b) => b.depth - a.depth);
}

function pixelAt(o, wx, wy) {
    const b = o.getBounds();
    if (wx < b.left || wx >= b.right || wy < b.top || wy >= b.bottom) return false;
    let lx = Math.floor((wx - b.left) / Math.abs(o.scaleX || 1)), ly = Math.floor((wy - b.top) / Math.abs(o.scaleY || 1));
    if (o.flipX) lx = o.frame.width - 1 - lx;
    const a = S.scene.textures.getPixelAlpha(lx, ly, o.texture.key, o.frame.name);
    return a === null || a === undefined ? true : a > 40;
}

function identify(o) {
    const s = S.scene, w = s.world;
    const p = w && w.people && w.people.list.find(q => q.sprite === o);
    if (p) return { kind: 'person', id: p.id, label: `person ${p.id}` };
    if (o.texture.key === 'shipart' && S.mapProps) {
        const m = S.mapProps.find(q => q.frame === o.frame.name && Math.abs(q.x - o.x) < 1 && Math.abs(q.y - o.y) < 2);
        if (m) return { kind: 'prop', id: m.name, label: `map piece ${m.frame} (${m.name})` };
    }
    const t = w && w.things && w.things.find(q => (q.items || []).includes(o) || q.img === o);
    if (t) return { kind: 'thing', id: t.id, label: `thing ${t.id}` };
    const mv = w && w.movers && w.movers.find(q => Object.values(q).some(v => v === o || (Array.isArray(v) && v.includes(o))));
    if (mv && mv.def) return { kind: 'mover', id: mv.def.id, label: `mover ${mv.def.id} (${o.texture.key}:${o.frame.name})` };
    return { kind: 'other', id: `${o.texture.key}:${o.frame.name}`, label: `${o.texture.key}:${o.frame.name}` };
}

function entry(o) {
    let it = S.items.find(q => q.obj === o);
    if (!it) {
        it = { obj: o, ...identify(o), x0: o.x, y0: o.y, flip0: !!o.flipX, depth0: o.depth };
        S.items.push(it);
    }
    return it;
}

// --- Selection and its frame -----------------------------------------------------------------------------------
function select(o) {
    S.sel = o ? entry(o) : null;
    draw();
    panel();
}

function draw() {
    const g = S.gfx.clear();
    for (const it of S.items) {
        if (!it.obj.visible || it === S.sel) continue;
        if (it.obj.x !== it.x0 || it.obj.y !== it.y0 || it.obj.depth !== it.depth0 || it.added) {
            const b = it.obj.getBounds();
            g.lineStyle(1, 0x60d0ff, 0.7).strokeRect(b.left - 0.5, b.top - 0.5, b.width + 1, b.height + 1);
        }
    }
    if (S.sel) {
        const b = S.sel.obj.getBounds();
        g.lineStyle(1, 0xffe14d, 1).strokeRect(b.left - 0.5, b.top - 0.5, b.width + 1, b.height + 1);
    }
}

// --- Mouse -----------------------------------------------------------------------------------------------------
function onDown(e) {
    if (!S.on) return;
    e.preventDefault();
    const p = world(e);
    if (e.button === 2 || e.button === 1) {
        if (S.pen && e.button === 2) { stroke(); S.painting = 'erase'; paint(p); return; }
        S.pan = { x: e.clientX, y: e.clientY, sx: S.scene.cameras.main.scrollX, sy: S.scene.cameras.main.scrollY };
        return;
    }
    if (S.pen) { stroke(); S.painting = 'paint'; paint(p); return; }
    const hit = pickables().find(o => pixelAt(o, p.x, p.y));
    select(hit || null);
    if (hit) { snap(hit); S.drag = { dx: p.x - hit.x, dy: p.y - hit.y }; }
}

function onMove(e) {
    if (!S.on) return;
    const s = S.scene, cam = s.cameras.main;
    if (S.pan) {
        const r = s.game.canvas.getBoundingClientRect(), k = s.game.config.width / r.width / cam.zoom;
        cam.setScroll(Math.round(S.pan.sx - (e.clientX - S.pan.x) * k), Math.round(S.pan.sy - (e.clientY - S.pan.y) * k));
        return;
    }
    if (S.painting) { paint(world(e)); return; }
    if (S.drag && S.sel) {
        const p = world(e);
        S.sel.obj.setPosition(Math.round(p.x - S.drag.dx), Math.round(p.y - S.drag.dy));
        draw();
        panel();
    }
}

function onUp() {
    S.drag = null;
    S.pan = null;
    S.painting = null;
}

function onWheel(e) {
    if (!S.on) return;
    e.preventDefault();
    const cam = S.scene.cameras.main, steps = [0.5, 1, 2, 3, 4, 6];
    const i = steps.indexOf(steps.reduce((a, b) => (Math.abs(b - cam.zoom) < Math.abs(a - cam.zoom) ? b : a)));
    cam.setZoom(steps[Math.max(0, Math.min(steps.length - 1, i + (e.deltaY < 0 ? 1 : -1)))]);
}

// --- Keys ------------------------------------------------------------------------------------------------------
function onKey(e) {
    if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA')) return;
    if (e.key === 'Tab') { e.preventDefault(); e.stopPropagation(); toggle(); return; }
    if (!S.on) return;
    e.stopPropagation();
    const cam = S.scene.cameras.main, step = e.shiftKey ? 8 : 1, o = S.sel && S.sel.obj;
    const pan = { a: [-48, 0], d: [48, 0], w: [0, -48], s: [0, 48] }[e.key.toLowerCase()];
    if (pan) { cam.setScroll(cam.scrollX + pan[0], cam.scrollY + pan[1]); return; }
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z') { e.preventDefault(); undo(); return; }
    if (!o) return;
    const mv = { ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, -step], ArrowDown: [0, step] }[e.key];
    if (mv) { e.preventDefault(); snap(o); o.setPosition(o.x + mv[0], o.y + mv[1]); }
    else if (e.key === ']' || e.key === '[') { snap(o); restack(o, e.key === ']' ? 1 : -1); }
    else if (e.key === 'f' || e.key === 'F') { snap(o); o.setFlipX(!o.flipX); }       // (any piece: the user asked to mirror props)
    else if (e.key === 'Escape') select(null);
    else if (e.key === 'Delete' || e.key === 'Backspace') { e.preventDefault(); remove(S.sel); }
    draw();
    panel();
}

// --- Undo (the user: "I accidentally moved a bar, how do I reset my last action?") -------------------------
function snap(o) {
    S.undo = S.undo || [];
    S.undo.push({ obj: o, x: o.x, y: o.y, flip: !!o.flipX, depth: o.depth, visible: o.visible });
    if (S.undo.length > 500) S.undo.shift();
}

function restore(o, st) {
    o.setPosition(st.x, st.y).setFlipX(st.flip).setVisible(st.visible);
    if (o.depth !== st.depth) {
        o.setDepth(st.depth);
        const parent = o.displayList || S.scene.worldLayer;
        if (parent && parent.queueDepthSort) parent.queueDepthSort();
        if (parent) parent.sortChildrenFlag = true;
    }
    const it = S.items.find(q => q.obj === o);
    if (it && st.visible) it.removed = false;
}

function undo() {
    const st = (S.undo || []).pop();
    if (st && st.stroke) {                  // a pen stroke: the sheet as it was before it
        st.stroke.drawing.context.putImageData(st.pixels, 0, 0);
        st.stroke.drawing.refresh();
        return;
    }
    if (!st) return;
    restore(st.obj, st);
    select(st.obj);
}

// The selected piece back where it was when the page was opened (a new thing: where it was added).
function putBack(it) {
    if (!it) return;
    snap(it.obj);
    restore(it.obj, { x: it.x0, y: it.y0, flip: it.flip0, depth: it.depth0 ?? it.obj.depth, visible: true });
}

// A pen stroke is one action: the sheet's pixels kept before it, for Ctrl+Z.
function stroke() {
    const it = S.pen, c = it.drawing.context;
    S.undo = S.undo || [];
    S.undo.push({ stroke: it, pixels: c.getImageData(0, 0, it.obj.frame.width, it.obj.frame.height) });
}

// Out of the scene: hidden and saved as removed; Ctrl+Z (or Put back) brings it back.
function remove(it) {
    if (!it) return;
    snap(it.obj);
    it.obj.setVisible(false);
    it.removed = true;
    if (S.pen === it) S.pen = null;
    select(null);
}

// --- Layering (the user: "I also need some way to manage the layering there (the depth)") -----------------------
// What overlaps the selected picture, front to back, her figure among them for reference (she is not moved).
function overlapping(o) {
    const s = S.scene, b = o.getBounds();
    const meet = q => { const c = q.getBounds(); return c.right > b.left && c.left < b.right && c.bottom > b.top && c.top < b.bottom; };
    const list = pickables().filter(q => q !== o && meet(q));
    if (s.player && s.player.visible && meet(s.player)) list.push(s.player);
    return list.sort((a, c) => c.depth - a.depth);
}

// One step in front of (dir 1) or behind (dir -1) the next picture it overlaps.
function restack(o, dir) {
    const others = overlapping(o).filter(q => q !== S.scene.player);
    const next = dir > 0
        ? others.filter(q => q.depth >= o.depth).sort((a, c) => a.depth - c.depth)[0]
        : others.filter(q => q.depth <= o.depth).sort((a, c) => c.depth - a.depth)[0];
    if (!next) return;
    o.setDepth(next.depth + dir * 0.0005);
    const parent = o.displayList || S.scene.worldLayer;
    if (parent && parent.queueDepthSort) parent.queueDepthSort();
    if (parent) parent.sortChildrenFlag = true;
}

function stackText(o) {
    const s = S.scene;
    const rows = [o, ...overlapping(o)].sort((a, c) => c.depth - a.depth);
    return rows.map(q => {
        const name = q === s.player ? 'HER' : (S.items.find(i => i.obj === q) || identify(q)).label;
        return `<div style="${q === o ? 'color:#ffe14d' : ''}">${q.depth.toFixed(4)} &nbsp;${name}</div>`;
    }).join('');
}

// --- New pictures from the palette -----------------------------------------------------------------------------
function add(entryDef) {
    const s = S.scene, key = 'editor:' + entryDef.name;
    const place = () => {
        const cam = s.cameras.main, v = cam.worldView;
        const img = s.add.image(Math.round(v.centerX), Math.round(s.player.y), key).setOrigin(0.5, 1)
            .setDepth(entryDef.front ? s.DEPTH.player + 0.04 : s.DEPTH.decor + 0.1);
        s.worldLayer.add(img);
        const it = { obj: img, kind: 'new', id: entryDef.name, label: `new ${entryDef.name}`, src: entryDef.src,
                     x0: img.x, y0: img.y, flip0: false, added: true, front: !!entryDef.front };
        S.items.push(it);
        select(img);
    };
    if (s.textures.exists(key)) return place();
    const im = new Image();
    im.onload = () => { s.textures.addImage(key, im); place(); };
    im.src = entryDef.src;
}

// --- The pen ---------------------------------------------------------------------------------------------------
function newDrawing() {
    const s = S.scene, v = s.cameras.main.worldView, n = S.items.filter(q => q.drawing).length + 1;
    const W = 160, H = 96, key = `editor:drawing-${Date.now()}`;
    const tex = s.textures.createCanvas(key, W, H);
    // (In front of the floor, so a stroke on the floor's edge is seen; in front of whoever stands there too. [ and ] restack it.)
    const img = s.add.image(Math.round(v.centerX), Math.round(s.player.y + 8), key).setOrigin(0.5, 1).setDepth(s.DEPTH.props + 0.01);
    s.worldLayer.add(img);
    const it = { obj: img, kind: 'drawing', id: `drawing-${n}`, label: `drawing ${n} (pen)`, x0: img.x, y0: img.y,
                 flip0: false, added: true, drawing: tex };
    S.items.push(it);
    S.pen = it;
    select(img);
}

function stopPen() { S.pen = null; panel(); }

function paint(p) {
    const it = S.pen, o = it.obj, b = o.getBounds();
    const lx = Math.floor(p.x - b.left), ly = Math.floor(p.y - b.top);
    if (lx < 0 || ly < 0 || lx >= o.frame.width || ly >= o.frame.height) return;
    const ctx = it.drawing.context;
    if (S.painting === 'erase') ctx.clearRect(lx, ly, 1, 1);
    else { ctx.fillStyle = S.colour; ctx.fillRect(lx, ly, 1, 1); }
    it.drawing.refresh();
}

// --- Save ------------------------------------------------------------------------------------------------------
function save() {
    const s = S.scene;
    const out = {
        at: new Date().toISOString(), link: location.search,
        note: 'Only these were moved or added. Existing pieces: position (and nothing else) changed by dx, dy px.',
        items: [],
    };
    const pngs = {};
    for (const it of S.items) {
        const o = it.obj, restacked = o.depth !== it.depth0;
        const moved = o.x !== it.x0 || o.y !== it.y0 || !!o.flipX !== it.flip0 || restacked || !!it.removed;
        if (!it.added && !moved) continue;
        const rec = { kind: it.kind, id: it.id, label: it.label, x: o.x, y: o.y, dx: o.x - it.x0, dy: o.y - it.y0,
                      m: Math.round(((o.x - 480) / 48) * 100) / 100 };
        if (restacked || it.added) {
            // (Its layer as the user left it: its depth, and what it is now in front of and behind, by name.)
            const others = overlapping(o);
            rec.depth = o.depth;
            rec.depth0 = it.depth0;
            rec.inFrontOf = others.filter(q => q.depth < o.depth).map(q => (q === s.player ? 'HER' : identify(q).label));
            rec.behind = others.filter(q => q.depth > o.depth).map(q => (q === s.player ? 'HER' : identify(q).label));
        }
        if (it.added || !!o.flipX !== it.flip0) rec.flip = !!o.flipX;
        if (it.removed) rec.removed = true;
        if (it.added) Object.assign(rec, { src: it.src, front: !!it.front });
        if (it.drawing) {
            rec.png = `${it.id}.png`;
            rec.w = o.frame.width;
            rec.h = o.frame.height;
            pngs[rec.png] = it.drawing.canvas.toDataURL('image/png');
        }
        out.items.push(rec);
    }
    fetch('/editor/save', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ placements: out, pngs }) })
        .then(r => r.text()).then(t => { S.saved = t; panel(); })
        .catch(err => { S.saved = 'not saved: ' + err; panel(); });
}

// --- The panel -------------------------------------------------------------------------------------------------
function panel() {
    let d = document.getElementById('editor-panel');
    if (!d) {
        d = document.createElement('div');
        d.id = 'editor-panel';
        Object.assign(d.style, { position: 'fixed', right: '8px', top: '8px', width: '250px', maxHeight: '92vh', overflow: 'auto',
            background: 'rgba(20,20,28,0.92)', color: '#eee', font: '12px sans-serif', padding: '8px', borderRadius: '6px', zIndex: 10 });
        document.body.appendChild(d);
    }
    const sel = S.sel, o = sel && sel.obj;
    const pos = o ? `x ${o.x} (${((o.x - 480) / 48).toFixed(2)} m), y ${o.y}${sel.added ? '' : `; moved ${o.x - sel.x0}, ${o.y - sel.y0} px`}` : '';
    const moved = S.items.filter(q => q.added || q.obj.x !== q.x0 || q.obj.y !== q.y0 || q.obj.depth !== q.depth0).length;
    d.innerHTML = `
      <b>Placement editor</b> ${S.on ? '<span style="color:#ffe14d">EDITING (game paused)</span>' : '(Tab to edit)'}<br>
      <small>click: select &middot; drag/arrows: move (Shift 8 px) &middot; [ ]: behind / in front &middot; Ctrl+Z: undo &middot; F: mirror &middot; Del: remove
      &middot; right-drag or WASD: pan &middot; wheel: zoom &middot; Tab: back to play</small>
      <hr>${sel ? `<b>${sel.label}</b><br>${pos}<br><b>Layers here</b>, front to back
        <button id="ed-reset">Put back where it was</button> <button id="ed-remove">Remove</button><br>
        <button id="ed-fwd" title="]">in front of the next</button> <button id="ed-back" title="[">behind the next</button>
        <div style="font:11px monospace">${stackText(o)}</div>` : '<i>nothing selected</i>'}
      <hr><b>Pen</b> ${S.pen ? `<span style="color:#ffe14d">painting ${S.pen.id}</span> <button id="ed-penoff">done</button>` : '<button id="ed-pen">New drawing</button>'}<br>
      colour <input id="ed-col" type="color" value="${S.colour}">
      ${['#18161c', '#3e3546', '#5c5a68', '#9a98a6', '#ffffff', '#c0c4cc'].map(c => `<span data-c="${c}" style="display:inline-block;width:14px;height:14px;background:${c};border:1px solid #888;cursor:pointer"></span>`).join(' ')}
      <small><br>left: paint 1 px &middot; right: erase</small>
      <hr><b>New pictures</b><br>${(S.palette || []).map((p, i) => `<button data-add="${i}" style="margin:2px">${p.name}</button>`).join('') || '<i>none for this step</i>'}
      <hr>${moved} moved or added &middot; <button id="ed-undo" title="Ctrl+Z">Undo</button> <button id="ed-save">Save</button><br><small>${S.saved || ''}</small>`;
    d.querySelector('#ed-save').onclick = save;
    const fwd = d.querySelector('#ed-fwd'), back = d.querySelector('#ed-back');
    if (fwd) fwd.onclick = () => { snap(o); restack(o, 1); draw(); panel(); };
    if (back) back.onclick = () => { snap(o); restack(o, -1); draw(); panel(); };
    const reset = d.querySelector('#ed-reset');
    if (reset) reset.onclick = () => { putBack(S.sel); draw(); panel(); };
    const rem = d.querySelector('#ed-remove');
    if (rem) rem.onclick = () => remove(S.sel);
    const und = d.querySelector('#ed-undo');
    if (und) und.onclick = () => undo();
    const pen = d.querySelector('#ed-pen');
    if (pen) pen.onclick = () => { if (!S.on) toggle(); newDrawing(); };
    const off = d.querySelector('#ed-penoff');
    if (off) off.onclick = stopPen;
    d.querySelector('#ed-col').oninput = e => { S.colour = e.target.value; };
    d.querySelectorAll('[data-c]').forEach(el => { el.onclick = () => { S.colour = el.dataset.c; panel(); }; });
    d.querySelectorAll('[data-add]').forEach(el => { el.onclick = () => { if (!S.on) toggle(); add(S.palette[+el.dataset.add]); }; });
}
