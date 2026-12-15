// Entourage, the teen club (deck 7), from the toy car's table aft: its two hazards and what the room was redecorated with for
// them (deck 7's play-test, 3; the user, 2026-12-07; its pictures: tools/build_entourage.py, `ENTOURAGE` in src/config.js).
// **The racing drone** (GC): a girl in the orange beanbag by the glass door, goggles over her eyes, flies it through two
// glowing rings. Its route is its own each time ("erratic routes, making it harder to predict"): it darts, dips and hovers,
// now and then at her head. It never comes lower than her crawl. **From one side of a ring to the other only through its
// opening**, never its edge or its stand (the user): level with the opening before it, and until past. On her (38): it tangles
// in her hair, its blades spin her like a top, and she sits dizzy with it on her head till it wobbles off; the girl pushes her
// goggles up and stares. **The vending machine** (GE): jammed. It shudders (the tell) and spits a can, forward or aft, which
// rolls `roll` px and stops; stepped on, a can is the slip (1), lying still too (the user); it shoots out from under her. Both stop for good with the catch: her
// beanbag empty, the drone on the floor by it.

import { ENTOURAGE as C, GAGS } from '../config.js';
import { sfx } from '../sfx.js';
import { runFrame } from './movers.js';

const rnd = (a, b) => a + Math.random() * (b - a);
const pick = list => list[Math.floor(Math.random() * list.length)];
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

export class Entourage {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x, y (the floor), machine, rings: [x, x], pilot: [x, px up], places: [[picture, x, px up, 'left'|'mid', depth]] }
        const depth = { wall: 0.06, back: 0.11, near: 0.13 };
        const all = def.places.map(([name, x, up, how, d]) => {
            const img = s.add.image(x, def.y - up, `entourage-${name}`).setOrigin(0, 1).setDepth(D.decor + depth[d]);
            if (how === 'mid') img.x -= Math.floor(img.width / 2);
            return img;
        });
        this.machine = s.add.image(def.machine, def.y, 'entourage-machine').setOrigin(0, 1).setDepth(D.decor + 0.11);
        this.machine.x -= Math.floor(this.machine.width / 2);
        this.machineX = this.machine.x;
        this.flash = s.add.rectangle(0, 0, 20, 43, 0xffffff, 0.4).setOrigin(0, 0).setDepth(D.decor + 0.111).setVisible(false);
        this.pilot = s.add.sprite(def.pilot[0] - 32, def.y - def.pilot[1], 'entourage-pilot', 0).setOrigin(0, 1).setDepth(D.decor + 0.14);
        this.img = s.add.sprite(0, 0, 'entourage-drone', 0).setOrigin(0.5, 0.5).setDepth(D.decor + 0.12);
        world.add([...all, this.machine, this.flash, this.pilot, this.img]);
        // Its course: forward of the first ring, between the two, aft of the second.
        const [a, b] = def.rings;
        this.zones = [[a - C.clear - C.pocket, a - C.clear], [a + C.clear, b - C.clear], [b + C.clear, b + C.clear + C.pocket]];
        this.x = (a + b) / 2;
        this.h = 70;                // px over the floor, its middle
        // (There from the start: through the intro, before its first update, it hung at the world's corner, a speck in the sky.)
        this.img.setPosition(this.x, def.y - this.h);
        this.legs = [];
        this.on = null;             // on her: { t0 }
        this.air = null;            // since when she spins in the air
        this.pic = null;            // her gag's own picture
        this.gag = null;
        this.away = null;           // wobbling off her: { t0, x, h }
        this.hitAt = -1e9;
        this.oops = null;           // the girl's goggles: { t0, back }
        this.cans = [];
        this.shot = { phase: 'wait', at: 0 };
        this.n = 0;
        // (On her head after the physics: a frame behind, it hung over her as she fell.)
        this.onPost = () => {
            if (this.air && this.pic) this.inAir(s.time.now);
            if (this.on) this.onHead(s.time.now);
        };
        s.events.on('postupdate', this.onPost);
        s.events.once('shutdown', () => s.events.off('postupdate', this.onPost));
    }

    gone() { return this.world.cond('flag:catch'); }

    here() {
        const s = this.scene, d = this.def, p = s.player;
        return s.route === 'inside' && Math.abs(p.x - d.x) < C.near && p.y <= d.y + 4 && p.y > d.y - 130;
    }

    // --- The drone's flight ---------------------------------------------------------------------

    zone(x) {
        const [a, b] = this.def.rings;
        return x < a ? 0 : x < b ? 1 : 2;
    }

    leg(ms, x, h) {
        const last = this.legs.at(-1) ?? { x1: this.x, h1: this.h, t1: Math.max(this.scene.time.now, this.t1 ?? 0) };
        this.legs.push({ t0: last.t1, t1: last.t1 + ms, x0: last.x1, h0: last.h1, x1: x, h1: h });
    }

    // What it does next: a dart (at her head, now and then), a hover, or through a ring, toward her if she is there.
    choose() {
        const s = this.scene, her = s.player, z = this.zone(this.x), [z0, z1] = this.zones[z];
        const near = this.here() && s.mode === 'play' && her.x > this.zones[0][0] - 60 && her.x < this.zones[2][1] + 60;
        const hz = this.zone(her.x);
        let nz = pick([z - 1, z, z, z + 1].filter(q => q >= 0 && q <= 2));
        if (near && Math.random() < C.follow) nz = z + Math.sign(hz - z);
        if (nz !== z) {
            const g = this.def.rings[Math.min(z, nz)], side = Math.sign(nz - z), h = rnd(...C.gate);
            const from = Math.abs(g - side * C.clear - this.x);
            this.leg(Math.max(120, from * 2.2), g - side * C.clear, h);
            this.leg(C.gateMs, g + side * C.clear, clamp(h + rnd(-5, 5), ...C.gate));
        } else if (near && hz === z && Math.random() < C.dive) {
            this.leg(rnd(260, 380), clamp(her.x + (her.body?.velocity.x ?? 0) * 0.3, z0, z1), rnd(...C.diveH));
        } else {
            const x = rnd(z0, z1), h = rnd(...C.high);
            this.leg(rnd(180, 380), x, h);
            if (Math.random() < 0.3) this.leg(rnd(100, 300), x, h);
        }
        if (this.here()) sfx.at(this.x, this.def.y - this.h).droneBuzz();
    }

    fly(time) {
        while (this.legs.length && time >= this.legs[0].t1) {
            const l = this.legs.shift();
            this.x = l.x1;
            this.h = l.h1;
            this.t1 = l.t1;
        }
        if (!this.legs.length) {
            this.t1 = time;
            this.choose();
        }
        const l = this.legs[0], u = clamp((time - l.t0) / (l.t1 - l.t0), 0, 1), e = u * u * (3 - 2 * u);
        this.x = l.x0 + (l.x1 - l.x0) * e;
        this.h = l.h0 + (l.h1 - l.h0) * e;
        this.tilt = l.x1 > l.x0 + 20 ? 2 : l.x1 < l.x0 - 20 ? 1 : 0;
    }

    show(time) {
        const t = time / 1000, s = this.scene;
        // (Its frames: level, nose down forward, nose down aft; two blades' each.)
        const blades = Math.floor(t * 20) % 2;
        this.px = Math.round(this.x + 1.5 * Math.sin(t * 9));
        this.py = Math.round(this.def.y - this.h - 1.5 * Math.sin(t * 13 + 1));
        this.img.setFrame((this.tilt ?? 0) * 2 + blades).setPosition(this.px, this.py).setDepth(s.DEPTH.decor + 0.12);
    }

    touch(time) {
        const s = this.scene, b = s.player.body;
        if (s.mode !== 'play' || !b || s.gagPending || s.holding || time < this.hitAt) return;
        if (this.px + 9 < b.left || this.px - 9 > b.right || this.py + 5 < b.top + 2 || this.py - 5 > b.bottom) return;
        this.hitAt = time + 1500;
        if (this.world.carry) return this.world.carryBox.spill(this.px, false, 'drone');
        const l = this.legs[0], vx = l ? (l.x1 - l.x0) / (l.t1 - l.t0) * 1000 : 0;
        // (Her stride as it struck: thingGag stops her before her gag plays.)
        this.stride = s.grounded ? runFrame(s.player) : -1;
        if (!s.scareContact(this.px, 'drone', { vx, ride: this.ride() })) return;
        this.on = { t0: time };
        this.legs = [];
        this.oops = { t0: time + 500 };
        sfx.at(this.px, this.py).whirrDown();
        // Hit in a jump: she spins from that moment, all the way down (the user: "start her spin right away, while falling").
        if (s.gagPending) {
            s.player.body.setVelocity(0, Math.max(0, s.player.body.velocity.y));
            this.spinner();
            this.air = time;
            s.player.setVisible(false);
            sfx.spin();
        }
    }

    // --- On her head ----------------------------------------------------------------------------

    // Her spin's picture (the jogger's, 9a): her middle where she is, from her stride or her stand.
    spinner() {
        const s = this.scene, p = s.player, m = s.cache.json.get('gags-meta'), face = p.flipX ? -1 : 1, n = this.stride;
        const clip = m.anims[`jog-spin${n >= 0 ? (n % 2 ? n : (n + 1) % 8) : '-stand'}`], [x0, x1] = m.jog.spin;
        const pic = this.pic = s.add.sprite(p.x, p.y + 1, 'gags', clip[2]).setOrigin((face < 0 ? m.cell - 1 - x0 : x0) / m.cell, m.floor / m.cell).setFlipX(face < 0).setDepth(p.depth);
        s.worldLayer.add(pic);
        this.spin = { clip, face, end: x1 - x0 };
    }

    // Spinning down to the floor.
    inAir(time) {
        const s = this.scene, k = Math.floor((time - this.air) / 1000 * GAGS.drone.fps);
        this.turned = k;
        this.pic.setFrame(this.spin.clip[2 + k % 5]).setPosition(s.player.x, s.player.y + 1);
        s.player.setVisible(false);
    }

    ride() {
        const s = this.scene, g = GAGS.drone;
        return {
            play: done => {
                const p = s.player, fell = !!this.air;
                if (!fell) this.spinner();
                const { clip, face, end } = this.spin, L = clip.length;
                // A few turns of it, then down; its last frame left out, her own sit instead. (Down out of a jump she goes on
                // from the frame she is in: the turns she has left, at least `least`.)
                const seq = fell ? [] : this.stride >= 0 ? [0, 1] : [1];
                const at = fell ? this.turned % 5 : 0, n = fell ? Math.max(g.least * 5, g.turns * 5 - this.turned) : g.turns * 5;
                for (let k = at; k < n || k % 5; k++) seq.push(2 + k % 5);
                for (let k = 7; k < L - 1; k++) seq.push(k);
                this.air = null;
                this.pic.setFrame(clip[seq[0]]).setPosition(p.x, p.y + 1);
                this.gag = { t0: s.time.now, seq, clip, sat: L - 3, k: -1, pic: this.pic, done, face, end, x: p.x, y: p.y };
            },
            show: () => this.off(),
        };
    }

    runGag(time) {
        const s = this.scene, q = this.gag, g = GAGS.drone, u = (time - q.t0) / 1000, k = Math.floor(u * g.fps);
        if (k < q.seq.length) {
            if (k === q.k) return;
            q.k = k;
            const i = q.seq[k];
            // **Sat, her bottom on the floor** (`sits`: the clip's seat is 5 px over its floor row).
            q.pic.setFrame(q.clip[i]).setY(q.y + (i >= q.sat ? g.sitPx : 1));
            if (i === 2) sfx.spin();
            if (i === q.sat) sfx.thump();
            return;
        }
        if (!q.sitting) {
            q.sitting = time;
            q.pic.setOrigin(0.5, 1).setPosition(q.x + q.face * q.end, q.y + g.dazedPx).play('her-dazed-sit-plain');
        }
        if (!q.left && time - q.sitting > g.headMs) {
            q.left = true;
            this.away = { t0: time, x: this.px, h: this.def.y - this.py };
            this.on = null;
            sfx.at(this.px, this.py).droneBuzz();
        }
        if (!q.over && time - q.sitting > g.headMs + g.dazedMs) {
            q.over = true;
            q.done();
        }
    }

    // It sits on her head, in whichever picture shows her.
    onHead(time) {
        const s = this.scene, sprite = this.pic ?? s.player, h = s.popups.headOf(sprite), spun = this.air || this.gag && !this.gag.sitting;
        if (!h) return;
        this.px = Math.round(h.x);
        this.py = Math.round(h.top) - 4;
        this.x = this.px;
        this.h = this.def.y - this.py;
        const k = Math.floor(time / 60);
        this.img.setFrame((spun ? [0, 1, 0, 2][k % 4] : Math.floor(time / 400) % 3) * 2 + k % 2).setPosition(this.px, this.py).setDepth(s.player.depth + 0.002);
    }

    // Off her: up and away, wobbling.
    wobble(time) {
        const a = this.away, u = (time - a.t0) / 1000;
        this.x = a.x + 6 * Math.sin(u * 9);
        this.h = Math.min(84, a.h + 40 * u);
        this.tilt = Math.floor(u * 8) % 3;
        this.show(time);
        this.img.setDepth(this.scene.player.depth + 0.002);
    }

    off() {
        this.pic?.destroy();
        this.pic = null;
        if (this.air) this.scene.player.setVisible(true);
        this.air = null;
        this.gag = null;
        this.on = null;
        this.away = null;
        if (this.oops) this.oops = { t0: this.oops.t0, back: this.scene.time.now };
        // (Back over its course, between the rings.)
        const [z0, z1] = this.zones[1];
        this.x = clamp(this.x, z0, z1);
        this.h = clamp(this.h, ...C.high);
        this.legs = [];
        this.t1 = this.scene.time.now;
    }

    // The girl: flying it, her head and thumbs going; her goggles pushed up at a hit, down again once it is over.
    girl(time) {
        const o = this.oops;
        if (!o || time < o.t0) return this.pilot.setFrame(Math.floor(time / 1000 * C.flyFps) % 8);
        const up = Math.floor((time - o.t0) / 1000 * C.oopsFps);
        if (o.back !== undefined) {
            const k = 5 - Math.floor((time - o.back) / 1000 * C.oopsFps);
            if (k < 0) this.oops = null;
            return this.pilot.setFrame(8 + Math.max(0, k));
        }
        this.pilot.setFrame(8 + (up < 6 ? up : 6 + Math.floor(time / 300) % 2));
    }

    // --- The machine ----------------------------------------------------------------------------

    jam(time) {
        const s = this.scene, d = this.def, S = this.shot, near = this.here() && Math.abs(s.player.x - d.machine) < C.canNear;
        const shaking = S.phase === 'shake';
        this.machine.x = this.machineX + (shaking ? (Math.floor(time / 50) % 2 ? 1 : -1) : 0);
        this.flash.setVisible(shaking && Math.floor(time / 100) % 2 === 0).setPosition(this.machine.x + 5, this.machine.y - 62);
        if (!near || s.mode !== 'play') {
            S.phase = 'wait';
            S.at = time + rnd(...C.waitMs);
            return;
        }
        if (time < S.at) return;
        if (S.phase === 'wait') {
            S.phase = 'shake';
            S.at = time + C.shakeMs;
            sfx.at(d.machine, d.y - 30).rattle();
            s.time.delayedCall(C.shakeMs / 2, () => sfx.at(d.machine, d.y - 30).rattle());
            return;
        }
        S.phase = 'wait';
        S.at = time + rnd(...C.waitMs);
        const hers = Math.sign(s.player.x - d.machine) || 1, way = Math.random() < C.atHer ? hers : -hers;
        const img = s.add.sprite(0, 0, 'entourage-cans', 0).setOrigin(0.5, 1).setDepth(s.DEPTH.player + 0.02);
        s.worldLayer.add(img);
        this.cans.push({ img, way, t0: time, col: this.n++ % 4, live: true, x: d.machine, h: 9, roll: rnd(...C.roll) });
        sfx.at(d.machine, d.y).plop();
        sfx.at(d.machine, d.y).clink();
    }

    moveCan(c, time) {
        const d = this.def, u = (time - c.t0) / 1000, out = C.outS, x0 = d.machine - 5 + c.way * 8;
        let turning = true;
        if (u < out) {
            c.x = x0 + c.way * 110 * u;
            c.h = Math.max(0, 9 + 60 * u - 235 * u * u);
        } else {
            const T = 2 * c.roll / C.v, q = Math.min(T, u - out), far = C.v * q - C.v * q * q / (2 * T);
            if (!c.landed) {
                c.landed = true;
                sfx.at(c.x, d.y).clink();
            }
            c.x = x0 + c.way * (110 * out + far);
            c.h = Math.abs(Math.sin(far / 13)) * 3 * (1 - far / c.roll);
            turning = q < T;
            if (!turning) c.img.setDepth(this.scene.DEPTH.player - 0.01);
            const left = C.lieS - (u - out - T);
            c.img.setVisible(left > 0.6 || Math.floor(time / 70) % 2 === 0);
            if (left <= 0) return false;
        }
        if (c.kick) {
            const q = Math.min(1, (time - c.kick.t0) / 500);
            c.x = c.kick.x + c.kick.dir * 46 * (1 - (1 - q) ** 2);
            c.h = 0;
            turning = q < 1;
        }
        c.rolling = turning;
        const k = turning ? ((Math.round(Math.abs(c.x - x0) / 4) * c.way) % 8 + 8) % 8 : c.way > 0 ? 2 : 6;
        // (Each turn's own lowest row: the cell is 13, the can 10 tall upright, 7 lying, 11 or so on a corner.)
        const under = [1, 0, 3, 0, 1, 0, 3, 0][k];
        c.img.setFrame(c.col * 8 + k).setPosition(Math.round(c.x), Math.round(d.y - c.h) + under + 1);
        return true;
    }

    trip(c, time) {
        const s = this.scene, p = s.player, b = p.body;
        if (!c.live || s.mode !== 'play' || !b || s.gagPending || s.holding || time < (this.slipAt ?? 0)) return;
        const up = this.def.y - p.y;
        if (Math.abs(c.x - p.x) > b.halfWidth + 3 || up > c.h + 7 || !c.rolling && Math.abs(b.velocity.x) < 20) return;
        const dir = -Math.sign(b.velocity.x) || c.way;
        this.slipAt = time + 1500;
        if (this.world.carry) return this.world.carryBox.spill(c.x, false, 'can');
        if (!s.scareContact(c.x, 'can', { vx: c.way * C.v })) return;
        c.live = false;
        c.kick = { t0: time, x: c.x, dir };
    }

    // --- Each frame -----------------------------------------------------------------------------

    lunged(kind) {
        if (kind !== 'drone' && kind !== 'can') return false;
        if (kind === 'drone') {
            // (She is through: it veers up.)
            this.legs = [];
            this.t1 = this.scene.time.now;
            const z = this.zones[this.zone(this.x)];
            this.leg(220, clamp(this.x, ...z), C.high[1]);
        }
        return true;
    }

    respawned() {
        if (this.on || this.gag) this.off();
        for (const c of this.cans) c.img.destroy();
        this.cans = [];
    }

    update(dt, time) {
        const s = this.scene, d = this.def;
        if (this.gone() && !this.gag) {
            this.flash.setVisible(false);
            this.machine.x = this.machineX;
            this.pilot.setFrame(17);
            this.img.setFrame(0).setPosition(d.pilot[0] - 46, d.y - 4).setDepth(s.DEPTH.decor + 0.12);
            for (const c of this.cans) c.img.destroy();
            this.cans = [];
            return;
        }
        // (Far off it holds still.)
        if (!this.here() && !this.on && !this.gag) {
            for (const c of this.cans) c.img.destroy();
            this.cans = [];
            this.legs = [];
            this.t1 = time;
            this.show(time);
            return;
        }
        this.girl(time);
        if (this.on && !this.gag && !s.gagPending && time - this.on.t0 > 400) this.off();     // (nothing came of it)
        if (this.gag) this.runGag(time);
        if (this.away) this.wobble(time);
        else if (!this.on) {
            this.fly(time);
            this.show(time);
            this.touch(time);
        }
        this.jam(time);
        this.cans = this.cans.filter(c => this.moveCan(c, time) || (c.img.destroy(), false));
        for (const c of this.cans) this.trip(c, time);
    }

    // (For the tests.)
    state() {
        return { x: this.px, y: this.py, h: this.h, on: !!this.on, gag: this.gag && { k: this.gag.k, sitting: !!this.gag.sitting }, oops: !!this.oops, away: !!this.away,
                 pilot: this.pilot.frame.name, shot: this.shot.phase, cans: this.cans.map(c => [Math.round(c.x), Math.round(c.h), c.live]),
                 pic: this.pic && [this.pic.x, this.pic.y, this.pic.texture.key, this.pic.frame.name], rings: this.def.rings, zones: this.zones };
    }
}
