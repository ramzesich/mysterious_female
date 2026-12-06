// Tradewinds' perfume tester (part 11's third round, row 23; the user, 2026-12-06): the shopper at the shop's forward end
// (`amb_shopper`, her bottle in every clip: assets/source/people/shopper-raw/spray/cut.py) tries a perfume now and then:
// the bottle held out at arm's length (`spray-jet`), pressed twice, and each time the spray comes back at her and covers
// her in a cloud (the user, after seeing two ways at random: "She has to hold it like on the jet preview. And the spray has
// to go back at herself, and cover her in the perfume cloud ... That leaves us with only one variant"). Her arm going up
// is the tell. Caught in the cloud while it is thick: the Library dust's coughing fit (32: "The gag should be as the one
// in the library"). The cloud is drawn as the sauna's steam is (`Steam`'s `puff`, kept inside the shop's glass doors).
// **The carton (row 31) and she** (EK; the user: "Lowers the bottle and looks at the screen, in portrait", "she is annoyed, and looks around, foot tapping"): while it rolls near her she holds her spray (a puff already out is
// gone at once, so a ride past her is always safe), lowers the bottle and turns to us, tapping her foot (`tap`); "if the
// carton stops obscuring the lady, she stays in her profile mode, bottle down. Waiting, until the carton is cleared. That
// way we can block her for good". Her frames are set from one clock here, as the cork's barman's (src/world/cork.js);
// between sprays she is the people's (her idle with the bottle). Drawn only while she is inside on deck 7.

import { PERFUME as P } from '../config.js';
import { sfx } from '../sfx.js';
import { Steam } from './bow.js';
import { Duster } from './movers.js';

const near = (s, x, y) => Math.abs(s.player.x - x) < 700 && Math.abs(s.player.y - y) < 200;

export class Perfume extends Steam {
    constructor(world, def) {
        super(world, def);          // { x (her place), y (the floor), shopper, dolly, x0, x1, top (the puffs' walls) }
        // (Over her, the carton and the shop's props, under Bumbusik: she coughs in front of it, as in the Library's dust.)
        this.g.setDepth(world.scene.DEPTH.props + 0.1);
        this.mode = 'idle';         // 'idle' (hers between sprays), 'spray', 'front' (the carton rolling by), 'blocked'
        this.round = null;          // { t0, pressed }
        this.puffs = [];            // { t0, from, face, at } (world px)
        this.next = 0;
        this.t0 = 0;
    }

    person() { return this.world.people.byId[this.def.shopper]; }
    dolly() { return this.dolly_ ??= this.world.movers.find(m => m.def?.id === this.def.dolly); }

    // A px of her 64 px canvas (its lowest row, 61, on her floor) in the world, the way she faces.
    at(p, [cx, cy]) { return { x: p.x + p.dir * (cx - 32), y: p.y - 62 + cy }; }

    frame(p, f) {
        p.state = 'acting';
        p.sprite.anims.stop();
        p.sprite.setFrame(f);
        this.world.people.place(p);
    }

    stop(p, time) {
        if (p.state === 'acting') this.world.people.idle(p);
        this.round = null;
        this.mode = 'idle';
        this.next = time + P.periodMs;
    }

    update(dt, time) {
        const s = this.scene, d = this.def, her = s.player, g = this.g.clear(), p = this.person();
        this.now = time;
        if (!p?.on) return;
        if (!near(s, d.x, d.y) || s.route !== 'inside' || Math.abs(her.y - d.y) > 72) {
            if (this.mode !== 'idle' && this.mode !== 'blocked') this.stop(p, time);
            this.puffs = [];
            return;
        }
        const dl = this.dolly(), gap = dl ? Math.abs(dl.x - p.x) : Infinity;
        // The carton rolling near her: she holds her spray, turns to us and taps her foot until it has stopped.
        if (dl?.rolling && gap < P.nearPx) {
            if (this.mode !== 'front') {
                this.mode = 'front';
                this.round = null;
                this.puffs = [];
                this.t0 = time;
            }
            const A = p.meta.anims.tap;
            this.frame(p, A[Math.floor((time - this.t0) / 1000 * P.fps) % A.length]);
            return;
        }
        if (this.mode === 'front') {
            this.world.people.idle(p);
            this.mode = 'idle';
            this.next = time + P.resumeMs;
        }
        // Stopped in front of her: she waits in profile, the bottle down, until it is moved off.
        if (dl && !dl.rolling && gap < P.coverPx) {
            if (this.mode === 'spray') this.stop(p, time);
            this.mode = 'blocked';
            this.next = time + P.resumeMs;
        } else if (this.mode === 'blocked') this.mode = 'idle';
        // A spray, when her wait is over and she stands as she does (not turned to a tangerine).
        if (this.mode === 'idle' && time >= this.next && p.state === 'idle' && p.dir === (p.face ?? 1)) this.begin(time);
        if (this.mode === 'spray') this.spray(p, time);
        this.drawPuffs(g, time);
        this.hit(time);
    }

    // (A spray now; with no `time`, on the clock this is updated by, `now`: the tests call it.)
    begin(time = this.now) {
        this.mode = 'spray';
        this.round = { t0: time, pressed: new Set() };
    }

    // Her clip from the round's clock; at each press a spritz, and a puff: back from the cap to her face, then round her.
    spray(p, time) {
        const r = this.round, A = p.meta.anims[P.clip];
        const k = Math.floor((time - r.t0) / 1000 * P.fps);
        if (!A || k >= A.length) return this.stop(p, time);
        this.frame(p, A[k]);
        for (const i of P.press) {
            if (k < i || r.pressed.has(i)) continue;
            r.pressed.add(i);
            const from = this.at(p, P.nozzle);
            sfx.at(from.x, from.y).spritz();
            this.puffs.push({ t0: time, from, face: this.at(p, P.face), at: this.at(p, P.at) });
        }
    }

    // A puff at its age: the stream's way (0 to 1), the cloud's size, how thick (0 to 1), the box it is thick in.
    shape(f, time) {
        const a = (time - f.t0) / 1000, u = a * 1000 / P.lifeMs, sMs = P.streamMs / 1000;
        const env = u > 0.6 ? Math.max(0, (1 - u) / 0.4) : 1;
        const stream = Math.min(1, a / sMs), c = Math.max(0, a - sMs * 0.6);
        const R = P.radius * (1 - Math.exp(-c / 0.2)), rise = a * 10;
        return { a, u, env, stream, R, x0: f.at.x - R, x1: f.at.x + R, y0: f.at.y - R * 0.9 - rise, y1: f.at.y + R * 0.9 - rise };
    }

    drawPuffs(g, time) {
        this.puffs = this.puffs.filter(f => time - f.t0 < P.lifeMs);
        const T = P.tints;
        for (const f of this.puffs) {
            const h = this.shape(f, time);
            // (The stream: out of the cap and back at her face, thinning as the cloud takes over.)
            const sa = (h.stream < 1 ? 0.7 : Math.max(0, 0.7 - (h.a - P.streamMs / 1000) * 3)) * h.env;
            for (let i = 0; i < 8 && sa > 0; i++) {
                const q = (i / 7) * h.stream;
                const x = f.from.x + (f.face.x - f.from.x) * q, y = f.from.y + (f.face.y - f.from.y) * q + Math.sin(i * 1.9) * 1.2;
                this.puff(g, x, y, 1.2 + q * 2, T[i % T.length], sa);
            }
            // (The cloud round her: swelling from her face over her head and chest, rising a little, thinning.)
            if (h.R < 1) continue;
            for (let i = 0; i < 18; i++) {
                const th = i * 2.399, rho = h.R * Math.sqrt((i * 0.618) % 1);
                const x = f.at.x + Math.cos(th) * rho + Math.sin(time / 260 + i) * 1;
                const y = f.at.y + Math.sin(th) * rho * 0.85 - h.a * 10;
                this.puff(g, x, y, 3 + h.R * 0.3, T[i % T.length], 0.42 * h.env);
            }
        }
    }

    // Caught in the cloud while it is thick: 32, the dust's coughing fit. Never while she rides the carton (EK: a ride past her is always safe).
    hit(time) {
        const s = this.scene, her = s.player, b = her.body, dl = this.dolly();
        if (!b || s.mode !== 'play' || time < this.hitAt) return;
        if (dl?.rolling && dl.on(her, true)) return;
        for (const f of this.puffs) {
            const h = this.shape(f, time);
            if (h.u < P.thick[0] || h.u > P.thick[1]) continue;
            if (b.right < h.x0 || b.left > h.x1 || b.bottom < h.y0 || b.top > h.y1) continue;
            this.hitAt = time + 1500;
            if (this.world.carry) this.world.carryBox.spill(her.x, false, 'dust');
            else s.scareContact(f.at.x, 'dust', { ride: this.ride() });
            return;
        }
    }

    // Her coughing fit in the cloud, the Library dust's (32; the user, 2026-12-06: "The gag should be as the one in the
    // library"): her own clip `cough` where she stands, then her checkpoint (`Duster.ride`).
    ride() { return Duster.prototype.ride.call(this); }

    // (For the tests.)
    state() {
        const p = this.person();
        return { mode: this.mode, spraying: !!this.round, puffs: this.puffs.length, frame: p?.sprite.frame.name, dir: p?.dir };
    }
}
