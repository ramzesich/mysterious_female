// The aerobics studio's man with the elastic band (deck 11, 70 m, region 9; the user, 2026-12-17: "come up with some unique obstacle here"; 11EF, the step
// class's man). The band is tied to the wall bars behind her way and held by him, a little nearer to us: across it. A plain round: low while he squats, hauled
// up to his chest, held there, let down. Low she hops it; high she crawls under it (or a well-timed jump). **Run into, it stretches with her** (48): held at
// the waist her feet scramble on the spot, he is jerked onto his toes; then it slings her back over the way she came, onto her bottom. **Her dash** goes
// through it and he takes no notice (the user). **A tangerine** he eats, the band slack on the floor meanwhile, her way free (the user). Until the catch.
// A `QUEUES` line of one (tools/population.py `haz_band_11`, `band`). His pictures: assets/source/aerobics/README.md; the band is drawn here, px by px.

import { Queue } from './hazards.js';
import { PLAYER, BAND as C, GAGS } from '../config.js';
import { sfx } from '../sfx.js';

const ROUND = C.lowMs + C.liftMs + C.highMs + C.liftMs;

export class ElasticBand extends Queue {
    constructor(world, def) {
        super(world, def);
        const s = world.scene, D = s.DEPTH, p = this.people[0];
        this.t = 0;                         // ms into his round
        this.hitAt = 0;
        this.gag = null;
        // The band behind her, and the part of it before her, under him.
        this.far = s.add.graphics().setDepth(D.player - 0.01);
        this.near = s.add.graphics().setDepth(D.player + 0.015);
        world.add([this.far, this.near]);
        if (!p) return;
        p.until = def.until;                // (else the people's own refresh shows him again after the catch)
        p.dir = -1;
        p.sprite.setDepth(D.player + 0.02);
        world.people.place(p);
        for (const o of [p.sprite, this.far, this.near]) s.behindShell(o, p.x, def.y);
    }

    // His frame in his round, the band's end in his fists.
    round(t) {
        const n = C.pull.length - 1, at = u => Math.max(0, Math.min(n, Math.floor(u * (n + 1))));
        if (t < C.lowMs) return 0;
        if (t < C.lowMs + C.liftMs) return at((t - C.lowMs) / C.liftMs);
        if (t < C.lowMs + C.liftMs + C.highMs) return n;
        return n - at((t - C.lowMs - C.liftMs - C.highMs) / C.liftMs);
    }

    heard() {}
    dashed() {}

    offered(t) {
        return this.gag ? false : super.offered(t);
    }

    update(dt, time) {
        super.update(dt, time);
        if (this.gone) this.clear();
    }

    clear() {
        this.far.clear();
        this.near.clear();
    }

    browse(dt, time) {
        const p = this.people[0], d = this.def, s = this.scene;
        if (!p) return;
        const bar = [d.x0 + C.bar[0], d.y - C.bar[1]];
        p.dir = -1;
        this.clear();
        if (this.busy(p, time)) {
            // He eats: it hangs from the bars and lies along the floor to his other hand.
            this.t = 0;
            this.slack(bar, [p.x - C.hip[0], d.y - C.hip[1]]);
            return;
        }
        p.moving = 0;
        p.blocking = true;                  // (in her way, so in his full colours)
        if (this.gag) return this.play(p, bar, time);
        const was = this.t;
        this.t = (this.t + dt * 1000) % ROUND;
        if (was < C.lowMs && this.t >= C.lowMs) sfx.at(p.x, d.y).bandPull();
        const i = this.round(this.t);
        this.show(p, 'pull', i);
        const fist = this.fist(p, C.pull[i]);
        this.taut(bar, fist);
        this.meet(p, bar, fist, time);
    }

    show(p, clip, i) {
        p.sprite.anims.stop();
        p.sprite.setFrame(p.meta.anims[clip][i]);
        this.world.people.place(p);
    }

    fist(p, [ahead, up]) {
        return [p.x - ahead, this.def.y - up];
    }

    // Across her, standing, in a jump or on hands and knees?
    meet(p, bar, fist, time) {
        const s = this.scene, her = s.player, d = this.def;
        if (s.mode !== 'play' || s.route !== 'inside' || s.gagPending || s.holding || s.viewing || time < this.hitAt || time < (this.graceUntil ?? 0)) return;
        const up = d.y - her.y;
        if (up < -4 || up > 90 || her.x < bar[0] - C.half || her.x > fist[0] + C.half || s.lungeSafe() || s.isSafe()) return;
        const k = Math.max(0, Math.min(1, (her.x - bar[0]) / (fist[0] - bar[0]))), band = d.y - (bar[1] + (fist[1] - bar[1]) * k);
        if (up > band - C.forgive || up + (her.body?.height ?? PLAYER.bodyHeight) < band + C.forgive) return;
        this.hitAt = time + 1500;
        const vx = her.body.velocity.x, dir = Math.abs(vx) > 10 ? Math.sign(vx) : her.flipX ? -1 : 1;
        if (this.world.carry) return this.world.carryBox.spill(her.x, false, 'band');
        s.scareContact(her.x + dir, 'band', { ride: { now: true, play: done => this.caught(dir, done), show: () => this.tidy() } });
    }

    // --- Her gag (48, `thingGag`) --------------------------------------------------------------------

    caught(dir, done) {
        const s = this.scene, her = s.player, d = this.def, m = s.cache.json.get('her-mishaps-meta').anims;
        const pic = s.add.sprite(her.x, her.y, 'her-mishaps', m['band-strain'][1]).setOrigin(0.5, 1).setDepth(her.depth).setFlipX(dir < 0);
        s.worldLayer.add(pic);
        const far = dir > 0 ? Math.max(d.x0 + C.far[0], her.x + 40) : Math.min(d.x0 + C.far[1], her.x - 40);
        this.gag = { t0: s.time.now, x: her.x, up: d.y - her.y, dir, far, land: d.x0 + C.land[dir > 0 ? 0 : 1], pic, done, m };
        her.setFlipX(dir < 0);
        sfx.at(her.x, d.y).bandStretch();
        this.play(this.people[0], [d.x0 + C.bar[0], d.y - C.bar[1]], s.time.now);
    }

    // A frame of it, all from the moment it caught her.
    play(p, bar, time) {
        const s = this.scene, g = this.gag, d = this.def, G = GAGS.band, u = time - g.t0, v = u - G.strainMs;
        let x, y = d.y + PLAYER.sink, f;
        if (v < 0) {
            // On, slower and slower, her feet scrambling, he pulled onto his toes.
            const i = u < G.runMs ? 1 + Math.floor(u / G.runMs * 11) : 6 + Math.floor((u - G.runMs) / G.scrambleMs) % 6;
            x = g.x + (g.far - g.x) * (1 - Math.exp(-u / G.easeMs)) + (u > 600 ? Math.floor(u / 40) % 2 : 0);
            y -= Math.max(0, g.up * (1 - u / G.downMs));
            f = g.m['band-strain'][i];
            this.show(p, 'tug', Math.min(5, 1 + Math.floor(u / 160)));
            const fist = this.fist(p, C.tug[Math.min(5, 1 + Math.floor(u / 160))]), [wx, wu] = C.waist[i], w = [Math.round(x) + g.dir * wx, Math.round(y) - wu];
            const back = [w[0] - g.dir * 8, w[1]];
            this.line(this.far, bar, back);
            this.line(this.near, fist, back);
            this.line(this.near, back, w);
            this.ends(bar, fist);
        } else {
            if (!g.slung) {
                g.slung = true;
                sfx.at(g.far, d.y).twang();
            }
            const k = Math.min(1, v / G.slingMs), i = Math.min(5, Math.floor(v / 100)), j = Math.min(7, 5 + Math.floor(v / 120)), done = v >= 360;
            x = g.far + (g.land - g.far) * k;
            y -= G.rise * 4 * k * (1 - k);
            if (i >= 3) y += G.sitPx;
            f = g.m['cart-bounce'][i];
            if (i >= 3 && !g.sat && k >= 1) {
                g.sat = true;
                sfx.at(g.land, d.y).thump();
            }
            this.show(p, done ? 'pull' : 'tug', done ? C.pull.length - 1 : j);
            const fist = this.fist(p, done ? C.pull[C.pull.length - 1] : C.tug[j]);
            // It swings a while.
            const sag = v < 1200 ? 10 * Math.cos(v * 0.016) * Math.exp(-v * 0.003) : 0;
            this.curve(this.near, bar, fist, sag);
            this.ends(bar, fist);
            if (v > G.slingMs + G.seatedMs && !g.ended) {
                g.ended = true;
                g.done();
            }
        }
        // (The bounce's own middle is 18 px behind hers, the strain's is hers.)
        g.pic.setFrame(f).setPosition(Math.round(x) - (v < 0 ? 0 : g.dir * 18), Math.round(y));
        const her = s.player;
        her.body.x += x - her.x;
        her.x = x;
    }

    tidy() {
        this.gag?.pic.destroy();
        this.gag = null;
        this.t = C.lowMs + C.liftMs;        // (on from where he holds it, high)
    }

    // --- The band --------------------------------------------------------------------------------------

    taut(bar, fist) {
        const mid = [(bar[0] + fist[0]) / 2, (bar[1] + fist[1]) / 2];
        this.line(this.far, bar, mid);
        this.line(this.near, mid, fist);
        this.ends(bar, fist);
    }

    curve(g, a, b, sag) {
        let was = a;
        for (let i = 1; i <= 10; i++) {
            const k = i / 10, q = [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k + sag * 4 * k * (1 - k)];
            this.line(g, was, q);
            was = q;
        }
    }

    slack(bar, hand) {
        const floor = this.def.y - 2;
        let was = bar;
        for (let i = 1; i <= 16; i++) {
            const k = i / 16, q = [bar[0] + (hand[0] - bar[0]) * k, Math.min(floor, bar[1] + (hand[1] - bar[1]) * k + 240 * k * (1 - k))];
            this.line(this.far, was, q);
            was = q;
        }
        this.ends(bar, null);
    }

    // Its knot round a rung, its handle in his fists.
    ends(bar, fist) {
        this.far.fillStyle(C.dark, 1).fillRect(Math.round(bar[0]) - 3, Math.round(bar[1]) - 2, 5, 5);
        if (fist) this.near.fillStyle(C.grip, 1).fillRect(Math.round(fist[0]) - 2, Math.round(fist[1]) - 3, 2, 7);
    }

    // Two px of its green and one of its shade under them, px by px along the longer way.
    line(g, a, b) {
        const [x0, y0, x1, y1] = [...a, ...b].map(Math.round), n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), 1), steep = Math.abs(y1 - y0) > Math.abs(x1 - x0);
        for (const [colour, dx, dy, w, h] of steep ? [[C.dark, 1, 0, 1, 1], [C.light, -1, 0, 2, 1]] : [[C.dark, 0, 1, 1, 1], [C.light, 0, -1, 1, 2]]) {
            g.fillStyle(colour, 1);
            for (let i = 0; i <= n; i++) g.fillRect(Math.round(x0 + (x1 - x0) * i / n) + dx, Math.round(y0 + (y1 - y0) * i / n) + dy, w, h);
        }
    }

    // (For the tests.)
    state() {
        const p = this.people[0], i = this.round(this.t);
        return { t: this.t, frame: i, high: i === C.pull.length - 1, low: i === 0, eating: !!p?.eating, gone: !!this.gone, gag: this.gag && { dir: this.gag.dir, slung: !!this.gag.slung, sat: !!this.gag.sat, x: this.gag.pic.x, y: this.gag.pic.y } };
    }
}
