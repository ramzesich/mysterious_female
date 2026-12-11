// The sea round the ship (§5.2, the user, 2026-11-07): white foam along the waterline, a bow wave at the stem, the wake
// streaming from the stern, drawn in code. Its surface (the user, 2026-12-10, the sea lab's 6d and W1, tools/sea_lab.html)
// is drawn by rule each frame onto the screen at the game's own px size, from the waterline to the screen's foot
// (`Surface`): the water's blue by depth (`assets/ship/sea/sea.json`, from the approved picture `near.png`,
// tools/build_sea.py) laid in short streaks of the next blue, and small crests over it, each growing from its middle,
// lifting a px at its fullest, shrinking away and drifting aft, smaller and slower toward the horizon. Close up (play's
// zoom) one of its px is a world px; zoomed out (the intro's wide shots, the outside view, a look-out's frame) it is the
// same sea seen from afar, a third of the size, the horizon 6 blues darker (the user: "too bright there"); between the
// two its size and its horizon follow the zoom smoothly ("the zoom-in motion looks clunky": two pictures faded one into
// the other, the close-up as speckle). The far sea's band between the horizon and the waterline is streaked the same way
// while the waterline is on the screen close up (overboard). (A generated still moved as a whole, by any rule, "looks
// awful".) Under a sun (the intro's, `seaView.sun`) its path of light is the sea's own (the sea lab's S2): the crests in
// it lit pale and white, the more the nearer the sun's line, and small glints coming and going along it.

import { dusk } from './background.js';
import { VIEW } from './config.js';

const DEEP = ['#1b4178', '#1b4178'];       // under the picture: its own last row's blue
// The close-up drawn by rule (the sea lab's 6 and 6b, numbers as there): the crests, over the first `rows` rows; the
// streaks' three waves along a row (whole periods over the tile), each row's phases its own; the band over the waterline
// from `band.from` of the blues at the horizon to the water's top, `band.below` px under the horizon's line, at most `max` rows.
const LIVE = { rows: 150, crests: 320, seed: 19, streakSeed: 23, streaks: [[7, 0.3], [19, 0.2], [37, 0.12]],
               band: { from: 2.4, below: 3, max: 40, rowShift: 97 } };
// The sea from afar: the zoom it is seen at in the intro's wide shots, where a third of the close-up's px (its 192 rows
// in `rows`) is one of the game's; its horizon's blues darker and over how many of those rows they fade out; and the
// share of play's zoom at and under which it is seen from afar, and at and over which close up (`Surface.near`).
const WIDE = { zoom: 0.0765, rows: 65, darker: 6, fadeRows: 32, near: [0.085, 1] };
// At sunset (§6.1.9; background.js has the sky's side of it): each of the picture's colours (the old rows' own blues,
// listed dark to light) to its evening twin, written as it should look and drawn divided by the evening light
// (`dusk()`): the blues to the old rows' sunset waters, the pale tops toward the far sea's evening haze, the crests'
// light colours to the old crests' warm ones.
const DUSK_OF = {
    '#1b4178': '#322853', '#1f4a87': '#3a2f60', '#265597': '#45376d', '#2c61a6': '#4e3f76', '#2c63a8': '#50407a',
    '#336db4': '#57467e', '#336fb8': '#594882', '#3a79c2': '#5f4d84', '#3a7cc8': '#62508a', '#428bd4': '#67558a',
    '#4489d6': '#6b5890', '#4d93d6': '#6e5c90', '#4d9be6': '#735f95', '#5aa8e6': '#7a6699', '#6fb6e6': '#8a7099',
    '#7cc3ee': '#9a789c', '#8fd3ff': '#ad809e', '#a9dcf7': '#fca790', '#c7f0ff': '#fdcbb0', '#ffffff': '#fff6cf',
};
const DUSK_DEEP = ['#322853', '#322853'];
// The blues from light to dark: every colour of the pictures is one of them (tools/build_sea.py's RAMP).
const RAMP_HEX = ['ffffff', 'c7f0ff', 'a9dcf7', '8fd3ff', '7cc3ee', '6fb6e6', '5aa8e6', '4d9be6', '4d93d6', '4489d6', '428bd4',
    '3a7cc8', '3a79c2', '336fb8', '336db4', '2c63a8', '2c61a6', '265597', '1f4a87', '1b4178'];
const DUSK_FOAM = [0xff, 0xd9, 0xc8];
// The sun's path on the water (the sea lab's S2, numbers in the px of the sea from afar): half its width `hw[0]` at the
// horizon and `hw[1]` more a row down; its glints (`glints` of them, from `seed`; the ones in `out` taken out, the user:
// "remove the far right glint", at the bottom).
const SUN = { hw: [10, 0.9], seed: 43, glints: 150, out: [66] };

// A small fixed random sequence, so the sea looks the same every time.
function rng(seed) {
    let s = seed >>> 0;
    return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
}

// The foam along the waterline: white blobs and a broken white line, tiling across.
function foamTexture(scene) {
    const w = 192, h = 10;
    const tex = scene.textures.createCanvas('sea-foam', w, h);
    const ctx = tex.getContext();
    const rand = rng(7);
    ctx.fillStyle = 'rgba(255,255,255,0.85)';
    ctx.fillRect(0, 0, w, 2);
    for (let i = 0; i < 46; i++) {
        const x = Math.floor(rand() * w), bw = 2 + Math.floor(rand() * 7), bh = 1 + Math.floor(rand() * 4);
        ctx.fillStyle = rand() < 0.6 ? '#ffffff' : '#e3f4fb';
        for (let dx = 0; dx < bw; dx++) ctx.fillRect((x + dx) % w, 1, 1, bh - (dx === 0 || dx === bw - 1 ? 1 : 0));
    }
    for (let i = 0; i < 24; i++) {
        ctx.fillStyle = 'rgba(255,255,255,0.7)';
        ctx.fillRect(Math.floor(rand() * w), 4 + Math.floor(rand() * 5), 1 + Math.floor(rand() * 3), 1);
    }
    tex.refresh();
}

// The bow wave: white water heaped against the stem, highest there and sloping forward down to
// the sea, spilling a little under the waterline, spray over it; a few frames. `BOW_UNDER` px of it
// lie under the waterline. Aft of the stem it falls away along the ship's side and breaks up into
// the foam there (the user, 2026-11-14: it stopped at its highest, a straight edge, "cut off"):
// `BOW_FORE` px of the frame lie forward of its peak, `BOW_TAIL` aft.
const BOW_UNDER = 9, BOW_FORE = 96, BOW_TAIL = 80;
function bowWaveTextures(scene) {
    const w = BOW_FORE + BOW_TAIL, h = 44, frames = 4, peak = 30;
    const tex = scene.textures.createCanvas('sea-bow', w * frames, h);
    const ctx = tex.getContext();
    const water = h - BOW_UNDER;                         // the waterline's row in the frame
    for (let f = 0; f < frames; f++) {
        const rand = rng(31 + f);
        const ox = f * w;
        for (let x = 0; x < w; x++) {
            const aft = x >= BOW_FORE;
            const s = aft ? (x - BOW_FORE) / (BOW_TAIL - 1) : 0;     // aft of the stem: 0 at it, 1 where it has run out
            const t = aft ? (1 - s) ** 1.7 : x / (BOW_FORE - 1);     // its height: 0 ahead, 1 at the stem, 0 again aft
            const top = Math.round(water - 2 - peak * (aft ? t : t ** 2.2) - Math.sin((x + f * 6) / 4) * (0.5 + t));
            const bottom = Math.round(water + 1 + (BOW_UNDER - 2) * (aft ? (1 - s) ** 1.2 : t ** 1.5) + rand() * 2);
            for (let y = top; y < Math.min(h, bottom); y++) {
                const under = y >= water;                // churned water under the line
                if (!aft && t < 0.25 && rand() < 0.5 - t) continue;       // the leading edge breaking up
                if (aft && s > 0.55 && rand() < (s - 0.55) * 1.6) continue;   // and the tail, into the foam along the side
                if (under && rand() < 0.3) continue;
                const u = rand();
                ctx.fillStyle = under ? (u < 0.5 ? '#c7f0ff' : '#8fd3ff') : (u < 0.82 ? '#ffffff' : '#c7f0ff');
                ctx.fillRect(ox + x, y, 1, 1);
            }
            for (let k = 0; k < 3; k++) {                // spray thrown up and forward
                if (rand() < 0.4 * t) {
                    ctx.fillStyle = rand() < 0.6 ? '#ffffff' : 'rgba(255,255,255,0.6)';
                    ctx.fillRect(ox + x - Math.floor(rand() * 4), top - 1 - Math.floor(rand() * 7 * t), 1, 1);
                }
            }
        }
        tex.add(f, 0, ox, 0, w, h);
    }
    tex.refresh();
}

// The wake: streaks of foam streaming aft from the stern on the top rows of waves (on the surface
// at the ship's distance), white near the stern, paler and fewer aft as the trail widens. Drawn
// anew as they move, into a canvas `WAKE_W` x `WAKE_H`; `WAKE_ABOVE` px of it lie over the waterline.
const WAKE_W = 1000, WAKE_H = 40, WAKE_ABOVE = 4;
const WAKE_COLOURS = ['#ffffff', '#ffffff', '#e3f4fb', '#c7f0ff', '#8fd3ff'];

class Wake {
    constructor(scene, x, y, depth) {
        const key = 'sea-wake';
        if (scene.textures.exists(key)) scene.textures.remove(key);
        this.tex = scene.textures.createCanvas(key, WAKE_W, WAKE_H);
        this.ctx = this.tex.getContext();
        this.img = scene.add.image(x, y - WAKE_ABOVE, key).setOrigin(0).setDepth(depth);
        this.rand = rng(53);
        this.streaks = Array.from({ length: 420 }, () => this.spawn(WAKE_W * this.rand() ** 1.5));
        this.wait = 0;
    }

    // A streak at `x` aft of the stern: how far out from the trail's middle it lies (most near
    // it), its length, how fast it drifts, how far it lasts before it melts.
    spawn(x = this.rand() * 12) {
        const r = this.rand;
        return { x, side: r() ** 1.6, len: 3 + r() * 14, speed: 50 + r() * 30, life: r() };
    }

    update(dt) {
        for (let i = 0; i < this.streaks.length; i++) {
            const k = this.streaks[i];
            k.x += k.speed * dt;
            if (k.x / WAKE_W > k.life ** 0.6 || k.x > WAKE_W) this.streaks[i] = this.spawn();
        }
        this.wait -= dt;
        if (this.wait > 0) return;
        this.wait = 1 / 15;
        const ctx = this.ctx;
        ctx.clearRect(0, 0, WAKE_W, WAKE_H);
        for (const k of this.streaks) {
            const t = k.x / WAKE_W;                     // 0 at the stern, 1 at the trail's end
            const spread = 3 + 30 * t ** 0.8;           // the trail widening aft
            const y = WAKE_ABOVE + 1 + Math.round(k.side * spread);
            const len = Math.max(1, Math.round(k.len * (1 - 0.6 * t)));
            const c = Math.min(WAKE_COLOURS.length - 1, Math.floor((t * 0.8 + k.side * 0.5) * WAKE_COLOURS.length));
            ctx.fillStyle = WAKE_COLOURS[c];
            ctx.fillRect(Math.round(k.x), y, len, 1);
            if (t < 0.06 && k.side < 0.3) {             // the boil just behind the stern
                ctx.fillStyle = '#ffffff';
                ctx.fillRect(Math.round(k.x), y - 1 - Math.floor(k.life * WAKE_ABOVE * (1 - t / 0.06)), Math.max(1, len >> 1), 1);
            }
        }
        this.tex.refresh();
    }
}

// The foam along the waterline carried on aft of the stern for `TAIL_W` px, the same pattern moving
// with it, fewer of its pixels kept the further aft, so it melts into the wake. Each pixel's fate
// is fixed by its place in the pattern, so the foam breaks up without flickering as it moves.
const TAIL_W = 112;

class FoamTail {
    constructor(scene, foam, x, y, depth) {
        const key = 'sea-foam-tail';
        if (scene.textures.exists(key)) scene.textures.remove(key);
        const src = scene.textures.get('sea-foam').getSourceImage();
        this.srcW = src.width;
        this.srcH = src.height;
        this.pixels = src.getContext('2d').getImageData(0, 0, src.width, src.height).data;
        this.tex = scene.textures.createCanvas(key, TAIL_W, this.srcH);
        this.ctx = this.tex.getContext();
        this.img = scene.add.image(x, y, key).setOrigin(0).setDepth(depth);
        this.foam = foam;
        this.offset = x - foam.x;              // the tail's first column along the foam's pattern
        this.last = null;
    }

    update() {
        const shift = Math.round(this.offset + this.foam.tilePositionX);
        if (shift === this.last) return;
        this.last = shift;
        const { ctx, pixels, srcW, srcH } = this;
        ctx.clearRect(0, 0, TAIL_W, srcH);
        for (let x = 0; x < TAIL_W; x++) {
            const sx = ((shift + x) % srcW + srcW) % srcW;
            const keep = (1 - x / TAIL_W) ** 1.4;
            for (let y = 0; y < srcH; y++) {
                const i = (y * srcW + sx) * 4;
                if (!pixels[i + 3]) continue;
                // A fixed random number per pixel of the pattern, and a little more loss low down.
                const h = (Math.imul(sx * 73 + y * 151, 2654435761) >>> 0) / 4294967296;
                if (h > keep * (1 - y / (srcH * 2))) continue;
                ctx.fillStyle = `rgba(${pixels[i]},${pixels[i + 1]},${pixels[i + 2]},${pixels[i + 3] / 255})`;
                ctx.fillRect(x, y, 1, 1);
            }
        }
        this.tex.refresh();
    }
}

export function makeSeaTextures(scene) {
    if (scene.textures.exists('sea-deep')) return;
    for (const [key, colours] of [['sea-deep', DEEP], ['sea-deep-dusk', DUSK_DEEP.map(dusk)]]) {
        const deep = scene.textures.createCanvas(key, 4, 256);
        const ctx = deep.getContext();
        const grad = ctx.createLinearGradient(0, 0, 0, 256);
        colours.forEach((c, i) => grad.addColorStop(i / (colours.length - 1), c));
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, 4, 256);
        deep.refresh();
    }
    foamTexture(scene);
    bowWaveTextures(scene);
}

// The sea's surface (see the top of this file), drawn each frame for the camera as it stands onto a canvas texture by
// day and one at sunset, `MAX` px at the most each way, laid in the world from the waterline down where it was drawn
// for, `MARGIN` px wider than the screen each way and lower (the camera follows her after the game's update, so it
// moves on a little before the frame is drawn; fixed to the screen instead, the surface stood a frame behind the
// world: a strip of the deep's flat blue along the waterline as she fell overboard, the user, 2026-12-11). Its own px
// ("sea px") are the close-up's: `depth` a row's blue (a float along RAMP_HEX), `W` the tile across, `crests` in them;
// `farPx` world px to one of them seen from afar.
class Surface {
    static MAX = [1100, 640];
    static MARGIN = 16;

    constructor(scene, W, depth, farPx) {
        Object.assign(this, { W, depth, farPx });
        const pal = RAMP_HEX.map(h => [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)));
        const eve = RAMP_HEX.map(h => dusk(DUSK_OF['#' + h]).match(/\d+/g).map(Number));
        const word = ([r, g, b]) => ((255 << 24) | (b << 16) | (g << 8) | r) >>> 0;
        this.day = pal.map(word);
        this.eve = eve.map(word);
        const r = rng(LIVE.streakSeed);
        this.rowPh = Array.from({ length: LIVE.rows }, () => [r(), r(), r()]);
        const c = rng(LIVE.seed);
        this.crests = Array.from({ length: LIVE.crests }, () => {
            const y = Math.round(3 + Math.pow(c(), 0.8) * (LIVE.rows - 6)), d = y / LIVE.rows;
            return { x: c() * W, y, L: Math.max(2, Math.round((2 + 12 * d) * (0.6 + 0.8 * c()))), P: 2 + 2.5 * c(), ph: c(),
                     v: 2 + 10 * d, lift: 2 + Math.round(6 * d), shadow: y > 40 };
        });
        const s = rng(SUN.seed);
        this.glints = Array.from({ length: SUN.glints }, (_, i) => {
            const y = Math.max(1, Math.round(Math.pow(s(), 1.3) * (WIDE.rows - 2))), hw = SUN.hw[0] + SUN.hw[1] * y;
            const g = (s() + s() + s() - 1.5) * 1.4;
            return { dx: g * hw, y, L: 1 + Math.round(2 * s() * (0.4 + y / WIDE.rows)), P: 0.8 + 0.9 * s(), ph: s(), out: SUN.out.includes(i) };
        }).filter(g => !g.out);
        this.tex = ['sea-surface', 'sea-surface-dusk'].map(k => scene.textures.createCanvas(k, ...Surface.MAX));
        this.img = this.tex.map(tx => tx.getContext().createImageData(...Surface.MAX));
        this.buf = this.img.map(im => new Uint32Array(im.data.buffer));
        this.idx = new Uint8Array(Surface.MAX[0] * Surface.MAX[1]);
        this.size = [0, 0];
        this.drift = 0;          // sea px a crest of speed 1 has gone, at the sizes it has had
        this.scale = null;       // world px to a sea px, last frame
    }

    // How far from afar the camera is: 0 at `WIDE.near[0]` of play's zoom and under, 1 at `WIDE.near[1]` and over,
    // smooth between (on its log).
    static near(zoom, viewZoom) {
        const [a, b] = WIDE.near, u = Math.min(1, Math.max(0, Math.log(zoom / viewZoom / a) / Math.log(b / a)));
        return u * u * (3 - 2 * u);
    }

    // A blue between two of the ramp's, by a row's streaks (6b): `f` the blue, `x` along the tile, `row` its phases' row.
    streak(f, x, row) {
        const lo = Math.floor(f), fr = f - lo, ph = this.rowPh[((row % LIVE.rows) + LIVE.rows) % LIVE.rows];
        let n = 0.5;
        LIVE.streaks.forEach(([k, a], i) => { n += a * Math.sin(2 * Math.PI * (k * x / this.W + ph[i])); });
        return lo + (fr > Math.min(1, Math.max(0, n)) ? 1 : 0);
    }

    // For the camera as it stands (`cam`; play's zoom `viewZoom`) at the sea's time `t`, `dt` since the last: the px from
    // the world x `this.x` (a margin left of the screen's edge, on a whole world px: close up its px are the world's own)
    // and from the waterline `waterY` to a margin under the screen's foot. False when the waterline is further under the
    // screen than that. The sea's size is set by the zoom; while the zoom changes it grows or shrinks about the screen's
    // middle, and at a still zoom it keeps to the world.
    draw(t, dt, cam, viewZoom, waterY, evening, sun = null) {
        const z = cam.zoom, g = z / viewZoom, cx = cam.width / 2, cy = cam.height / 2, M = Surface.MARGIN;
        const near = Surface.near(z, viewZoom), scale = Math.pow(this.farPx, 1 - near), p = scale * g;   // game px to a sea px
        const mid = cam.scrollX + cx;                                        // the world x at the screen's middle
        // sea x = (world x - this.at) / scale + this.base: continuous from frame to frame
        if (this.scale === null) { this.at = mid; this.base = 0; }
        else { this.base += (mid - this.at) / this.scale; this.at = mid; }
        this.scale = scale;
        this.drift += dt / scale;
        const left = Math.floor(cam.scrollX + cx * (1 - 1 / z) - M / g);
        const cw = Math.min(Surface.MAX[0], Math.ceil(cam.width / viewZoom) + 2 * M + 1);
        const rows = Math.min(Surface.MAX[1], Math.ceil((cam.scrollY + cy + cy / z - waterY) * g) + M);
        if (rows <= 0) return false;
        const MW = Surface.MAX[0], { W, depth, idx } = this, last = depth.length - 1;
        const seaX = wx => (wx - this.at) / scale + this.base;
        const K = depth.length / WIDE.rows, dark = WIDE.darker * (1 - near);
        const blue = nr => Math.min(last, depth[Math.min(last, Math.floor(nr))] + dark * Math.max(0, 1 - nr / (K * WIDE.fadeRows)));
        const sinA = [], cosA = [];
        LIVE.streaks.forEach(([k], i) => {
            sinA[i] = new Float32Array(cw); cosA[i] = new Float32Array(cw);
            for (let c = 0; c < cw; c++) { const a = 2 * Math.PI * k * seaX(left + (c + 0.5) / g) / W; sinA[i][c] = Math.sin(a); cosA[i][c] = Math.cos(a); }
        });
        for (let r = 0; r < rows; r++) {
            const nr = (r + 0.5) / p, f = blue(nr), lo = Math.floor(f), fr = f - lo;
            const ph = this.rowPh[Math.floor(nr) % LIVE.rows];
            const sp = ph.map(v => Math.sin(2 * Math.PI * v)), cp = ph.map(v => Math.cos(2 * Math.PI * v));
            for (let c = 0; c < cw; c++) {
                let n = 0.5;
                LIVE.streaks.forEach(([, a], i) => { n += a * (sinA[i][c] * cp[i] + cosA[i][c] * sp[i]); });
                idx[r * MW + c] = lo + (fr > Math.min(1, Math.max(0, n)) ? 1 : 0);
            }
        }
        const put = (c, r, k) => { if (c >= 0 && c < cw && r >= 0 && r < rows) idx[r * MW + c] = k; };
        // The sun's path: its weight at a screen px (1 under the sun, fading to the sides; narrow at the horizon, wider
        // nearer), in the px of the sea from afar (`u` game px each).
        const u = p * K, sunC = sun && sun.a > 0 ? (sun.x - left) * g : null;
        const path = (c, r) => {
            if (sunC === null) return 0;
            const d = ((c - sunC) / u) / (SUN.hw[0] + SUN.hw[1] * (r / u));
            return Math.exp(-d * d) * sun.a;
        };
        const x0 = seaX(left), span = W * p;                               // the screen's left edge in sea px; a tile in game px
        for (const cr of this.crests) {
            const u = ((t / cr.P + cr.ph) % 1 + 1) % 1, grow = u < 0.35 ? u / 0.35 : u < 0.65 ? 1 : 1 - (u - 0.65) / 0.35;
            const n = Math.round(cr.L * grow);
            if (n < 1) continue;
            const len = Math.max(1, Math.round(n * p)), r = Math.floor(cr.y * p);
            const b = Math.round(blue(cr.y)), light = Math.max(1, b - cr.lift), shade = Math.min(last, b + 2);
            const hump = p > 0.75 && grow > 0.9 && cr.L >= 6;
            // its middle on the screen, in the first tile at or left of the screen's edge, then a tile at a time
            const at = cr.x + cr.v * this.drift, first = ((at - x0) % W + W) % W - W;
            for (let m = first * p; m < cw + len; m += span) {
                const c0 = Math.round(m - len / 2);
                for (let i = 0; i < len; i++) {
                    const up = hump && i > len / 3 && i < 2 * len / 3 ? 1 : 0, w = path(c0 + i, r);
                    put(c0 + i, r - up, Math.round(light - w * light));
                    if (cr.shadow && w < 0.5) put(c0 + i, r + 1 - up, shade);
                }
            }
        }
        // The sun's glints: each a few px of white or pale coming and going quickly, along the path.
        if (sunC !== null && sun.a > 0.5) {
            for (const gl of this.glints) {
                const v = ((t / gl.P + gl.ph) % 1 + 1) % 1;
                if (v > 0.55) continue;
                const grow = v < 0.2 ? v / 0.2 : v < 0.35 ? 1 : 1 - (v - 0.35) / 0.2, n = Math.max(1, Math.round(gl.L * grow));
                const d = gl.dx / (SUN.hw[0] + SUN.hw[1] * gl.y), w = Math.exp(-d * d), k = w > 0.6 ? 0 : w > 0.3 ? 1 : 2;
                const len = Math.max(1, Math.round(n * u)), c0 = Math.round(sunC + gl.dx * u - len / 2), r = Math.round(gl.y * u);
                for (let i = 0; i < len; i++) put(c0 + i, r, k);
            }
        }
        for (const k of evening ? [0, 1] : [0]) {
            const pal = k ? this.eve : this.day, buf = this.buf[k];
            for (let r = 0; r < rows; r++) for (let c = 0; c < cw; c++) buf[r * MW + c] = pal[idx[r * MW + c]];
            this.tex[k].getContext().putImageData(this.img[k], 0, 0, 0, 0, cw, rows);
            this.tex[k].refresh();
        }
        this.size = [cw, rows];
        this.x = left;
        return true;
    }

    // The far sea's band over the waterline, `rows` tall (its top under the horizon), by day and at sunset.
    band(scene, rows) {
        const { W } = this;
        for (const [k, key] of [[0, 'sea-band'], [1, 'sea-band-dusk']]) {
            const tex = scene.textures.exists(key) ? scene.textures.get(key) : scene.textures.createCanvas(key, W, LIVE.band.max);
            const ctx = tex.getContext(), img = ctx.createImageData(W, LIVE.band.max), buf = new Uint32Array(img.data.buffer);
            const pal = k ? this.eve : this.day, { from, rowShift } = LIVE.band;
            for (let y = 0; y < rows; y++) {
                const f = from + (this.depth[0] - from) * (y / rows);
                for (let x = 0; x < W; x++) buf[y * W + x] = pal[this.streak(f, x, y + rowShift)];
            }
            ctx.putImageData(img, 0, 0);
            tex.refresh();
        }
    }
}

// The sea in the world: its surface from the waterline `y` (drawn onto the screen, `Surface`), the deep water under it to
// `bottom` over [x0, x1]; the foam along the hull from `bowX` to `sternX`, the bow wave at `bowX`, the wake from `sternX`.
// `depth` is the sea's own depth, in front of the hull (its foot is under water); `front` the depth of the foam over the
// waterline; `bandDepth` the far sea's band's, behind the ship.
export class Sea {
    constructor(scene, { x0, x1, y, bottom, bowX, sternX, depth, front, bandDepth }) {
        makeSeaTextures(scene);
        this.scene = scene;
        this.y = y;
        const w = x1 - x0;
        this.w = w;
        const meta = scene.cache.json.get('sea-meta');
        this.surface = new Surface(scene, meta.width, meta.depth, VIEW.zoom / WIDE.zoom / (meta.depth.length / WIDE.rows));
        const laid = o => o.setOrigin(0).setVisible(false);
        this.sea = laid(scene.add.image(0, y, 'sea-surface')).setDepth(depth);
        this.seaDusk = laid(scene.add.image(0, y, 'sea-surface-dusk')).setDepth(depth + 0.0005);
        // The far sea's band over the waterline, behind the ship (`bandDepth`: over the far sea, under its islands).
        this.surface.band(scene, 1);
        this.bandRows = 0;
        this.band = scene.add.tileSprite(x0, y, w, 1, 'sea-band').setOrigin(0, 1).setDepth(bandDepth).setVisible(false);
        this.bandDusk = scene.add.tileSprite(x0, y, w, 1, 'sea-band-dusk').setOrigin(0, 1).setDepth(bandDepth + 0.0001).setVisible(false);
        // (Under the surface, wherever it does not reach.)
        this.deep = scene.add.image(x0, y, 'sea-deep').setOrigin(0).setDisplaySize(w, Math.max(1, bottom - y)).setDepth(depth - 0.001);
        this.deepDusk = scene.add.image(x0, y, 'sea-deep-dusk').setOrigin(0).setDisplaySize(w, Math.max(1, bottom - y)).setDepth(depth - 0.0005);
        // Foam along the waterline, from the stem to the stern.
        this.foam = scene.add.tileSprite(bowX, y - 2, sternX - bowX, 10, 'sea-foam').setOrigin(0).setDepth(front);
        // The bow wave against the stem.
        this.bow = scene.add.sprite(bowX + 10, y + BOW_UNDER, 'sea-bow', 0)
            .setOrigin(BOW_FORE / (BOW_FORE + BOW_TAIL), 1).setDepth(front + 0.001);
        // The wake: churned white water trailing aft from the stern.
        this.wake = new Wake(scene, sternX - 4, y, front - 0.001);
        // The foam runs on past the stern, breaking up into the wake (the user, 2026-11-07: it was
        // cut off square at the stern).
        this.tail = new FoamTail(scene, this.foam, sternX, y - 2, front);
        this.time = 0;
        this.dt = 0;
        this.shown = false;
        this.sun = null;
        this.objects = [this.sea, this.seaDusk, this.band, this.bandDusk, this.deep, this.deepDusk, this.foam, this.bow, this.wake.img, this.tail.img];
        this.setDusk(0);
    }

    // The sunset coming on (0 the day, 1 the full sunset): its pictures over the day's, the foam warmer.
    setDusk(k) {
        this.dusk = k;
        this.seaDusk.setAlpha(k).setVisible(this.shown && k > 0);
        this.deepDusk.setAlpha(k).setVisible(k > 0);
        const [r, g, b] = DUSK_FOAM.map(v => Math.round(255 + (v - 255) * k));
        for (const o of [this.foam, this.bow, this.wake.img, this.tail.img]) o.setTint((r << 16) | (g << 8) | b);
    }

    // The surface drawn for the camera as it stands (play's zoom `viewZoom`) and laid in the world on the waterline where
    // it was drawn for, a px of it `viewZoom` of the screen's; nothing while the waterline is under the screen. Called once
    // the camera has been moved for the frame (the ship scene's `laySea`). `lays`: how many frames' drift to count.
    layFar(cam, viewZoom, lays = 1) {
        // (`sun`: set by the intro each frame its sun is up, `{ x, a }`, the world x and how much it shows; used once.)
        this.shown = this.surface.draw(this.time, this.dt * lays, cam, viewZoom, this.y, this.dusk > 0, this.sun);
        this.sun = null;
        this.sea.setVisible(this.shown);
        this.seaDusk.setVisible(this.shown && this.dusk > 0);
        if (!this.shown) return;
        const [cw, rows] = this.surface.size;
        for (const o of [this.sea, this.seaDusk]) o.setCrop(0, 0, cw, rows).setScale(viewZoom / cam.zoom).setPosition(this.surface.x, this.y);
    }

    // The far sea's band from under the horizon (`horizonOnScreen`, screen px) to the waterline, streaked, while the
    // waterline is on the screen and the band no taller than `LIVE.band.max` (overboard); else none.
    layBand(cam, horizonOnScreen) {
        const z = cam.zoom, worldY = s => cam.scrollY + (cam.height / 2) * (1 - 1 / z) + s / z;
        const rows = horizonOnScreen === undefined ? 0 : Math.round(this.y - (Math.round(worldY(horizonOnScreen)) + LIVE.band.below));
        const show = rows >= 1 && rows <= LIVE.band.max && worldY(cam.height) > this.y;
        if (show && rows !== this.bandRows) {
            this.bandRows = rows;
            this.surface.band(this.scene, rows);
            this.band.setSize(this.w, rows);
            this.bandDusk.setSize(this.w, rows);
        }
        this.band.setVisible(show);
        this.bandDusk.setVisible(show && this.dusk > 0).setAlpha(this.dusk);
    }

    update(dt) {
        this.time += dt;
        this.dt = dt;
        this.foam.tilePositionX -= 70 * dt;
        this.tail.update();
        this.wake.update(dt);
        this.bow.setFrame(Math.floor(this.time * 7) % 4);
    }
}
