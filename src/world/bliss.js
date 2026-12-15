// Bliss Ultra Lounge (deck 6, 110 to 124 m), redecorated from the user's photos (2026-12-15: "the evening of your video"; "The
// disco ball should also beam light rays"; washed 20%). Its whole back is one picture (tools/build_bliss.py, `bliss-room`),
// behind every prop and person. What lives on it is here: the star curtain's small lights, twinkling slowly; the eight lamps
// over the stage, each its colour, still; and while she dances there (alone or with her husband, the world's `quirk` and
// `coupleDance` wake it) the lamps change colour to the groove's beat, their beams sweep the stage, and the disco ball sends
// thin white rays round the room, behind everybody, over the crew door. And the lady with the martini on the sofa: she watches
// the couple twist, her foot goes to the music, now and then she sips (her waits drawn anew each time).

import { BLISS as C } from '../config.js';

export const mix = (a, b, k) => a.map((v, i) => Math.round(v + (b[i] - v) * k));
export const hex = ([r, g, b]) => (Math.min(255, r) << 16) | (Math.min(255, g) << 8) | Math.min(255, b);

// A polygon's part inside a rectangle (a ray over the crew door, which stands in front of the room's picture).
export function inside(points, x0, y0, x1, y1) {
    const cut = (pts, keep, at) => pts.flatMap((p, i) => {
        const q = pts[(i + 1) % pts.length], a = keep(p), b = keep(q);
        return a ? (b ? [p] : [p, at(p, q)]) : b ? [at(p, q)] : [];
    });
    const onX = x => (p, q) => ({ x, y: p.y + (q.y - p.y) * (x - p.x) / (q.x - p.x) });
    const onY = y => (p, q) => ({ x: p.x + (q.x - p.x) * (y - p.y) / (q.y - p.y), y });
    let out = cut(points, p => p.x >= x0, onX(x0));
    out = cut(out, p => p.x <= x1, onX(x1));
    out = cut(out, p => p.y >= y0, onY(y0));
    return cut(out, p => p.y <= y1, onY(y1));
}

export class Bliss {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH.decor - 0.5, L = this.L = s.cache.json.get('bliss');
        this.world = world;
        this.scene = s;
        this.def = def;             // { x: its left edge, y: its floor, door: the crew door's middle }
        this.left = def.x;
        this.top = def.y - L.height;
        this.from = -Infinity;      // (its light's show: from, to, the scene's clock)
        this.to = -Infinity;
        this.drawnAt = 0;
        const at = (x, y, key, depth) => s.add.image(this.left + x, this.top + y, key).setOrigin(0).setDepth(D + depth);
        this.lens = s.textures.get('bliss-lens');
        L.lamps.forEach((l, i) => { if (!this.lens.has(`l${i}`)) this.lens.add(`l${i}`, 0, i * L.lens[0], 0, ...L.lens); });
        this.lamps = L.lamps.map(([x, y], i) => at(x, y, 'bliss-lens', 0.01).setFrame(`l${i}`).setOrigin(0));
        this.stars = s.add.graphics().setDepth(D + 0.01);
        this.light = s.add.graphics().setDepth(D + 0.02);
        this.onDoor = s.add.graphics().setDepth(s.DEPTH.trunkDoor + 0.005);
        const ball = s.textures.get('bliss-ball').getSourceImage();
        s.worldLayer.add([at(0, 0, 'bliss-room', 0), ...this.lamps, this.stars, this.light, this.onDoor,
                          at(L.ball[0] - Math.floor(ball.width / 2), L.ball[1], 'bliss-ball', 0.03)]);
        this.ball = { x: this.left + L.ball[2], y: this.top + L.ball[3] };
        this.drawStars(0);
        this.colour(0, 0);
    }

    // The light's show, `ms` long: her dance's, theirs.
    wake(ms) {
        this.from = this.scene.time.now;
        this.to = this.from + ms;
    }

    // How much of the show is on now, 0 to 1 (fading in and out).
    level(time) {
        return Math.max(0, Math.min(1, (time - this.from) / C.fadeMs, (this.to - time) / C.fadeMs));
    }

    // The lamps' colours: each its own at rest (washed as the room), moving on one lamp a beat in the show.
    colour(beat, k) {
        this.lamps.forEach((l, i) => l.setTint(hex(mix(mix(C.colours[(i + beat) % C.colours.length], this.L.wall, this.L.wash), C.colours[(i + beat) % C.colours.length], k))));
    }

    drawStars(time) {
        const g = this.stars.clear(), t = time / 1000;
        for (const [x, y, f, big] of this.L.stars) {
            const k = 0.55 + 0.45 * Math.sin(t * C.twinkle + f), c = hex(mix(C.star[big === 2 ? 1 : 0], this.L.wall, this.L.wash));
            const px = this.left + x, py = this.top + y;
            if (big) g.fillStyle(c, 0.24 * k).fillRect(px - 1, py, 3, 1).fillRect(px, py - 1, 1, 3);
            g.fillStyle(c, 0.4 + 0.6 * k).fillRect(px, py, 1, 1);
        }
    }

    // The show's light: the lamps' beams over the stage, the ball's rays over the room (and over the crew door).
    drawLight(time, k) {
        const g = this.light.clear(), o = this.onDoor.clear(), L = this.L;
        if (k <= 0) return;
        const t = (time - this.from) / 1000, beat = Math.floor(t * C.beat), foot = this.def.y, [s0, s1] = L.stage.map(x => this.left + x);
        const shape = (pts, c, a) => {
            g.fillStyle(c, a).fillPoints(pts, true);
        };
        L.lamps.forEach(([, , mid], i) => {
            const x = this.left + mid, to = x + Math.sin(t * C.sweep + i * 1.1) * C.swing, y = this.top + L.beams;
            const pts = inside([{ x: x - 3, y }, { x: x + 3, y }, { x: to + 14, y: foot }, { x: to - 14, y: foot }], s0, y, s1, foot);
            if (pts.length > 2) shape(pts, hex(C.colours[(i + beat) % C.colours.length]), C.beam * k);
        });
        const { x: bx, y: by } = this.ball, w0 = this.left, w1 = this.left + L.width, d0 = this.def.door - 14, d1 = this.def.door + 14, dy = this.def.y - 74;
        for (let i = 0; i < C.rays; i++) {
            const a = 2 * Math.PI * i / C.rays + t * C.turn + 0.12 * Math.sin(i * 5.1), reach = C.reach[i % C.reach.length], c = C.white[i % C.white.length];
            const ux = Math.cos(a), uy = Math.sin(a), n = 7;
            const at = (u, side) => ({ x: bx + ux * reach * u - uy * side * (0.6 + 2.6 * u), y: by + uy * reach * u + ux * side * (0.6 + 2.6 * u) });
            for (let q = 0; q < n; q++) {
                const u0 = 0.1 + 0.9 * q / n, u1 = 0.1 + 0.9 * (q + 1) / n, alpha = k * (C.ray - C.ray * 0.74 * u0);
                const pts = [at(u0, 1), at(u1, 1), at(u1, -1), at(u0, -1)];
                const here = inside(pts, w0, this.top + 6, w1, foot);
                if (here.length > 2) shape(here, c, alpha);
                const door = inside(pts, d0, dy, d1, foot);
                if (door.length > 2) o.fillStyle(c, alpha).fillPoints(door, true);
            }
            const ex = bx + ux * reach, ey = by + uy * reach;
            if (ey > this.top + 8 && ey < foot - 4) (ex > d0 + 4 && ex < d1 - 4 && ey > dy + 2 ? o : g).fillStyle(c, C.spot * k).fillEllipse(ex, ey, 8, 4);
        }
    }

    // The lady's round: still a while, her foot to the music a few times, still, and after a few of those a sip.
    lady(time) {
        const p = this.world.people.byId.amb_bliss_lady;
        if (!p?.meta.anims.sip) return;
        if (!this.plan?.length) {
            const R = Phaser.Math.Between, A = p.meta.anims, still = ms => [p.meta.stand, ms];
            const nods = Array.from({ length: R(2, 4) }, () => [...A.nod.map(f => [f, C.nodMs]), still(R(150, 400))]).flat();
            this.nodded = (this.nodded ?? 0) + 1;
            const sip = this.nodded >= (this.sipAfter ??= R(2, 3));
            this.plan = [still(R(1200, 4200)), ...nods, ...(sip ? [still(R(700, 1600)), ...A.sip.map((f, i) => [f, C.sipHold.includes(i) ? C.sipHoldMs : C.sipMs])] : [])];
            if (sip) Object.assign(this, { nodded: 0, sipAfter: R(1, 3) });
            this.until = time;
        }
        if (time < this.until) return;
        const [frame, ms] = this.plan.shift();
        this.until = time + ms;
        p.sprite.anims.stop();
        p.sprite.setFrame(frame);
    }

    update(dt, time) {
        const s = this.scene, her = s.player, L = this.L;
        if (her.x < this.left - 500 || her.x > this.left + L.width + 500 || Math.abs(her.y - this.def.y) > 200) {
            if (this.lit) this.drawLight(time, 0);
            this.lit = false;
            return;
        }
        this.lady(time);
        const k = this.level(time);
        if (k > 0 || this.lit) {
            this.lit = k > 0;
            this.colour(k > 0 ? Math.floor((time - this.from) / 1000 * C.beat) : 0, k);
            this.drawLight(time, k);
        }
        if (time > this.drawnAt + C.starMs) {
            this.drawnAt = time;
            this.drawStars(time);
        }
    }

    // (For the tests.)
    state() {
        const p = this.world.people.byId.amb_bliss_lady;
        return { level: this.level(this.scene.time.now), lit: !!this.lit, tints: this.lamps.map(l => l.tintTopLeft), lady: p?.sprite.frame.name, stars: this.L.stars.length };
    }
}
