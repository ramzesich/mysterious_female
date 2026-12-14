// Deck 11's towel war (part 11's deck 11, item 1, the two sunbathers made over; the user, 2026-12-13: "VS"): two ladies, a
// glamorous one in a coral turban and a sporty older one in a purple tracksuit, both want the one lounger between the chess set
// and the first pool, and tug one of the ship's deck towels between them (its colours from the user's photo). "Either one of
// them bounces her. When she jumps over, she lands on the towel, and is bounced up and forward (her direction). The towel does
// not go down, they tug it and it stays pulled tight between them."
// - The tug: one picture of the two (`tools/build_towelwar.py`), their feet planted, the towel drawn to and fro, always tight.
// - Run into, either of them: she bounces off and sits (46), then her checkpoint; met in the air she is knocked back the way
//   she came. Pressed against them standing, she is held at their side.
// - Over the nearer one she comes down on the towel (or on the arms that hold it): a dent under her feet for a moment, drawn
//   column by column, then up and on, as fast as carries her clear over the other one (`spring`, `SPRUNG` in the ship scene).
// - Her dash goes through, she in front of them; the towel flies up between them like a sail and snaps tight again (11J).
// - A tangerine that comes down on the towel springs off it as she does; off one of the two it drops (11L). Nobody lets go.
// - With a load in her hands, or Bumbot, she passes in front of them.

import { TOWELWAR as C, PLAYER } from '../config.js';
import { sfx } from '../sfx.js';

export class TowelWar {
    constructor(world, def) {
        const s = world.scene;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x (the middle between them), y }
        this.meta = s.cache.json.get('towelwar-meta');
        this.t = 0;                 // the tug's clock, s
        this.flying = null;         // the towel's flight, s from its start
        this.dent = null;           // { at, way, t0, frame }
        this.through = false;       // she went in by her dash: nobody stops her until she is out again
        const m = this.meta;
        this.pic = s.add.sprite(def.x, def.y + C.drop, 'towelwar', 0).setOrigin(m.mid / m.w, m.floor / m.h).setDepth(s.DEPTH.props + 0.04);
        // (The dented towel's picture, drawn anew each time.)
        this.canvas = s.textures.exists('towelwar-dent') ? s.textures.get('towelwar-dent') : s.textures.createCanvas('towelwar-dent', m.w, m.h);
        this.dentPic = s.add.image(def.x, def.y + C.drop, 'towelwar-dent').setOrigin(m.mid / m.w, m.floor / m.h).setDepth(this.pic.depth).setVisible(false);
        world.add([this.pic, this.dentPic]);
        this.ladies = C.ladies.map(dx => def.x + dx);
        world.towelWar = this;
    }

    near() {
        const p = this.scene.player;
        return Math.abs(p.x - this.def.x) < 900 && Math.abs(p.y - this.def.y) < 300;
    }

    // (On their deck or over it: never from the deck below, where her jump under them comes within 80 px of their floor: deck 10's
    // cart at 118 m, the user, 2026-12-14: "a partial invisible wall ... One time it even bounced me".)
    here() {
        const s = this.scene, p = s.player;
        return s.route === 'inside' && s.mode === 'play' && p.y < this.def.y + 8 && p.y > this.def.y - 110;
    }

    // Nothing of theirs is in her way: a load or Bumbot in her hands, her dash.
    passable() {
        return !!this.world.carry || this.scene.holding || this.through || this.flying !== null;
    }

    get frame() {
        return Math.floor(this.t * C.tugFps) % this.meta.tug;
    }

    // The towel's two ends now, in the world, and its top.
    span() {
        const [a, z] = this.meta.ends[this.frame], x0 = this.def.x - this.meta.mid;
        return { a: x0 + a, z: x0 + z, y: this.def.y - C.top };
    }

    update(dt, time) {
        const s = this.scene, p = s.player, d = this.def;
        if (!this.near()) return;
        if (s.mode !== 'play' || s.route !== 'inside' || s.viewing) this.graceUntil = time + 1000;
        // (Out of the pool 1 m aft of them, the way still held, she is only stopped by the one there: no bump until she has
        // come to a stand, or turned from them, on the rim.)
        if (s.mode === 'swim') this.wet = true;
        else if (this.wet && s.mode === 'play' && s.grounded && (Math.abs(p.body.velocity.x) < 2 && !this.pressed || (p.x - d.x) * p.body.velocity.x > 20)) this.wet = false;
        this.pressed = false;
        if (s.sprung && (s.mode !== 'play' || s.grounded || s.respawning)) s.sprung = 0;
        const off = Math.abs(p.x - d.x);
        // Her dash: the towel up and over her.
        if (this.here() && s.lungeUntil > time && off < C.dashAt && Math.abs(p.y - d.y) < 80) {
            if (!this.through) {
                this.flying = 0;
                sfx.at(d.x, d.y).whoosh();
                sfx.at(d.x, d.y).flap();
            }
            this.through = true;
        } else if (this.through && (off > C.half + 12 || !this.here())) this.through = false;
        if (this.flying !== null) {
            this.flying += dt;
            const i = Math.floor(this.flying * C.flyFps);
            if (i >= C.fly.length) {
                this.flying = null;
                this.t = 0;
                sfx.at(d.x, d.y).flump();
            } else this.pic.setFrame(this.meta.tug + C.fly[i]);
        }
        if (this.flying === null) {
            if (!this.dent) this.t += dt;
            this.pic.setFrame(this.frame);
        }
        this.pic.setVisible(!this.dent && !this.fruitDent);
        this.dentPic.setVisible(!!this.dent || !!this.fruitDent);
        if (this.fruitDent && (this.fruitDent.left -= dt) <= 0) this.fruitDent = null;
        if (this.here() && !this.passable() && !s.sprung && !this.dent) for (const x of this.ladies) this.hold(x, time);
    }

    // One of the two in her way: come at, or met in the air by her middle, she bounces off; else held at their side.
    hold(x, time) {
        const s = this.scene, p = s.player, d = this.def, dx = p.x - x, reach = PLAYER.bodyWidth / 2 + (s.grounded ? C.reach : C.air);
        if (s.gagPending || p.y <= d.y - C.over || Math.abs(dx) >= reach) return;
        const v = p.body.velocity.x, toward = v * -dx > 0 && Math.abs(v) > C.runAt, out = Math.sign(x - d.x);
        if (s.grounded ? toward : Math.abs(dx) < C.air) {
            if (!this.wet && time > (this.graceUntil ?? 0) && time > (this.bouncedAt ?? 0)) {
                this.bouncedAt = time + 1500;
                // (From the middle between them: in the air she is always knocked back outward, never in under the towel.)
                if (s.scareContact(s.grounded ? x : d.x, 'towelwar', { vx: 0, dir: -out })) return;
            }
        }
        const side = s.grounded ? Math.sign(dx) || out : out, to = x + side * reach;
        this.pressed = v * -dx > 0;
        p.body.x += to - p.x;
        p.x = to;
        if (p.body.velocity.x * side < 0) p.body.velocity.x = 0;
    }

    // Asked by the ship scene first thing in her own update: coming down on the towel she is the towel's until it throws her.
    carries(dt, time) {
        const s = this.scene, p = s.player, b = p.body, d = this.def;
        if (this.dent) {
            const g = this.dent, k = Math.floor((time - g.t0) / C.dentMs);
            if (k < C.dent.length) {
                if (k !== g.k) {
                    g.k = k;
                    this.drawDent(p.x, C.dent[k]);
                }
                b.setVelocity(0, 0);
                p.x += g.way * 20 * dt;
                p.y = g.y + C.dent[k];
                s.pose('fall');
                s.feetWas = p.y;
                return true;
            }
            this.dent = null;
            this.spring(g.way);
            s.pose('rise');
            this.was = p.y;
            return true;
        }
        const was = this.was ?? p.y;
        this.was = p.y;
        if (!this.here() || this.passable() || s.gagPending || s.respawning || b.velocity.y <= 0 || b.blocked.down) return false;
        const t = this.span();
        if (was > t.y + 2 || p.y < t.y - 1 || p.x < t.a - C.arms || p.x > t.z + C.arms) return false;
        // (The way she was going; straight down on it, the way she faces.)
        const way = Math.abs(b.velocity.x) > 15 ? Math.sign(b.velocity.x) : p.flipX ? -1 : 1;
        if (s.gliding) {
            s.gliding = false;
            this.world.showParasol(false);
        }
        this.dent = { t0: time, way, k: -1, y: t.y };
        sfx.at(p.x, t.y).flump();
        return this.carries(dt, time);
    }

    // Up off it, and on: clear over the far one, whatever part of the towel she came down on.
    spring(way) {
        const s = this.scene, p = s.player, b = p.body, far = this.ladies[way > 0 ? 1 : 0] + way * C.clear;
        const need = Math.abs(far - p.x) / C.flightS;
        s.sprung = way * Phaser.Math.Clamp(need, PLAYER.runSpeed, C.maxOn);
        p.y = this.span().y;
        b.setVelocity(s.sprung, -C.up);
        sfx.at(p.x, p.y).boing();
    }

    // The towel pressed down `depth` px at `x`, straight from there to both fists: each of its columns moved down.
    drawDent(x, depth) {
        const m = this.meta, f = this.frame, [a, z] = m.ends[f], [top, low] = m.cloth, ctx = this.canvas.getContext();
        const src = this.scene.textures.get('towelwar').getSourceImage(), sx = f % m.cols * m.w, sy = Math.floor(f / m.cols) * m.h;
        const at = Phaser.Math.Clamp(Math.round(x - (this.def.x - m.mid)), a + 3, z - 3);
        ctx.clearRect(0, 0, m.w, m.h);
        ctx.drawImage(src, sx, sy, m.w, m.h, 0, 0, m.w, m.h);
        for (let c = a + 2; c < z - 1; c++) {
            const dy = Math.round(depth * (c <= at ? (c - a) / (at - a) : (z - c) / (z - at)));
            if (!dy) continue;
            ctx.clearRect(c, top, 1, low - top + dy);
            ctx.drawImage(src, sx + c, sy + top, 1, low - top, c, top + dy, 1, low - top);
        }
        this.canvas.refresh();
    }

    // A tangerine: off the towel up and on its way; off one of the two, down.
    offered(t) {
        const s = this.scene, d = this.def, img = t.img, b = img.body;
        if (t.resting || t.route !== 'inside' || !b || Math.abs(img.x - d.x) > 200 || img.y > d.y + 8 || img.y < d.y - 130) return false;
        const foot = img.y + 3, was = t.towelWas ?? foot, v = b.velocity;
        t.towelWas = foot;
        if (this.flying !== null) return false;
        const w = this.span();
        if (v.y > 0 && was <= w.y + 2 && foot >= w.y && img.x > w.a && img.x < w.z) {
            img.y = w.y - 3;
            // (Off it on its way, over whoever is at that end: it never hops to and fro between the two.)
            const way = t.towelWay ??= Math.sign(v.x) || 1;
            b.setVelocity(way * Math.max(Math.abs(v.x), C.fruitOn), -C.fruitUp);
            t.towelWas = undefined;
            if (!this.dent) {
                this.fruitDent = { left: 0.1 };
                this.drawDent(img.x, 2);
            }
            sfx.at(img.x, w.y).plop();
            return false;
        }
        if (t.towelWay) return false;
        for (const x of this.ladies) {
            const up = d.y - img.y;
            if (up < C.tall && Math.abs(img.x - x) < 9 && v.x * (x - img.x) > 0) {
                b.setVelocity(-v.x * 0.2, v.y);
                sfx.at(img.x, d.y).thump();
            }
        }
        return false;
    }

    // (For the tests.)
    state() {
        const s = this.scene, w = this.span();
        return { x: this.def.x, frame: this.frame, pic: Number(this.pic.frame.name), flying: this.flying, dent: this.dent?.k ?? null,
                 through: this.through, sprung: s.sprung ?? 0, a: w.a, z: w.z, top: w.y, ladies: this.ladies, dented: this.dentPic.visible };
    }
}
