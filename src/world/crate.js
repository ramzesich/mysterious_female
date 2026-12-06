// The galley's crate broken (`sec_crate_galley`, the secrets' refinement 19; the user, 2026-12-06: "When we dash and
// break the crate, I want a small animation. With splinters, that vanish shortly after", and "The tangerines are not
// picked up automatically when the crate breaks"): its own picture in pieces (two posts, six bits of plank, `CRATE.cuts`)
// and a few splinters of its wood, out in arcs mostly the way her dash goes, tumbling by quarter turns, down on the
// floor (a post lies down), stopped by the room's walls, faded; its two tangerines hop out one after the other toward
// where she came from and are hers only `CRATE.wait` after each lands (`held`, read by the ship scene's `checkPickups`).
// One clock from the first frame after the hit: every place a function of it (the animatic approved:
// assets/source/things/tries/crate-galley/animatic.py).
import { CRATE } from '../config.js';

export class CrateBreak {
    constructor(world, t, dir) {
        const s = world.scene;
        this.world = world;
        this.scene = s;
        this.id = t.id;
        this.def = { route: t.route };
        this.x = t.x;
        this.floor = t.y;
        this.dir = dir;
        this.from = null;
        this.tans = [];
        const room = world.rooms?.[t.route]?.def;
        this.walls = room ? [room.x0, room.x0 + room.width] : [-Infinity, Infinity];
        this.depth = t.items[0]?.depth ?? s.DEPTH.props;
        const R = Phaser.Math.FloatBetween;
        const fly = () => (Math.random() < 0.7 ? dir * R(25, 85) : -dir * R(15, 45));
        // (Each crate of a stack by its own picture where it stood: deck 11's two.)
        this.pieces = [];
        t.items.forEach((img, n) => {
            const key = img.texture.key, tex = s.textures.get(key);
            const left = img.x - img.width / 2, top = img.y - img.height;
            CRATE.cuts.forEach(([x0, y0, x1, y1], i) => {
                const frame = `break-${i}`;
                if (!tex.has(frame)) tex.add(frame, 0, x0, y0, x1 - x0, y1 - y0);
                const pic = s.add.image(left + (x0 + x1) / 2, top + y1, key, frame).setDepth(this.depth + n * 0.0001);
                this.pieces.push({ img: pic, x: left + (x0 + x1) / 2, y: top + y1, w: x1 - x0, h: y1 - y0, vx: fly(),
                                   vy: -R(110, 200) * (n ? 0.6 : 1), spin: Math.random() < 0.5 ? -1 : 1 });
            });
        });
        for (let i = 0; i < CRATE.specks * t.items.length; i++) {
            const w = Math.random() < 0.5 ? 1 : 2;
            const img = s.add.rectangle(0, 0, w, 1, CRATE.wood[i % CRATE.wood.length]).setDepth(this.depth);
            this.pieces.push({ img, x: t.x + R(-6, 6), y: t.y - R(4, 14 + 18 * (t.items.length - 1)), w, h: 1, speck: true, spin: 0,
                               vx: dir * R(40, 130) * (Math.random() < 0.33 ? -0.6 : 1), vy: -R(140, 240) });
        }
        world.add(this.pieces.map(p => p.img));
        for (const p of this.pieces) {
            p.land = (-p.vy + Math.sqrt(p.vy * p.vy + 2 * CRATE.gravity * (this.floor - p.y))) / CRATE.gravity;
            this.place(p, 0);
        }
        this.done = false;
    }

    // One of its tangerines, as the world puts it down: it waits in the crate's place and hops out on its turn.
    tangerine(tt) {
        const [out, at] = CRATE.tans[Math.min(this.tans.length, CRATE.tans.length - 1)];
        tt.held = true;
        tt.sprite.setDepth(Math.max(tt.sprite.depth, this.depth + 0.002));
        tt.glint.setDepth(tt.sprite.depth);
        this.tans.push({ tt, to: this.x - this.dir * out, at });
        this.hop(this.tans[this.tans.length - 1], 0);
    }

    hop(h, ms) {
        const k = Math.max(0, Math.min(1, (ms - h.at) / CRATE.fly));
        const x = Math.round(this.x + (h.to - this.x) * k), y = Math.round(this.floor - 2 - CRATE.hop * Math.sin(Math.PI * k) + 2 * k);
        if (!h.tt.sprite.active) return;
        h.tt.sprite.setPosition(x, y).setVisible(ms >= h.at || k > 0);
        h.tt.glint.setPosition(x - 2, y - 6).setVisible(h.tt.sprite.visible);
        if (ms >= h.at + CRATE.fly + CRATE.wait) h.tt.held = false;
    }

    // A piece at `ms` after the hit: in the air by its arc and turning, then lying, then fading.
    place(p, ms) {
        const t = ms / 1000;
        let x, foot, turn = 0;
        if (t < p.land) {
            x = p.x + p.vx * t;
            foot = p.y + p.vy * t + CRATE.gravity * t * t / 2;
            if (p.spin) turn = (Math.floor(ms / CRATE.spinMs) % 4) * p.spin;
        } else {
            x = p.x + p.vx * p.land + p.vx * 0.15 * Math.min(t - p.land, 0.12);
            foot = this.floor;
            if (p.spin && p.h > p.w) turn = 1;
        }
        const across = turn % 2 ? p.h : p.w, tall = turn % 2 ? p.w : p.h;
        x = Math.max(this.walls[0] + across / 2 + 1, Math.min(this.walls[1] - across / 2 - 1, x));
        const end = p.land * 1000 + (p.speck ? CRATE.speckLie : CRATE.lie);
        const a = ms < end ? 1 : Math.max(0, 1 - (ms - end) / CRATE.fade);
        // (Its middle on whole px, or half a px either way flickers under the rounding.)
        p.img.setPosition(Math.round(x - across / 2) + across / 2, Math.round(foot - tall) + tall / 2).setAngle(90 * turn).setAlpha(a);
        return a > 0;
    }

    update(dt, time) {
        if (this.done) return;
        this.from ??= time;
        const ms = time - this.from;
        let left = 0;
        for (const p of this.pieces) if (this.place(p, ms)) left++;
        for (const h of this.tans) this.hop(h, ms);
        if (left === 0 && this.tans.every(h => !h.tt.held)) {
            this.pieces.forEach(p => p.img.destroy());
            this.pieces = [];
            this.done = true;
        }
    }
}
