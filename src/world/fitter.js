// The carpet fitter of deck 7's atrium walk and the bulge under his carpet (deck 7's play-test, 4, GT; the user, 2026-12-07: "He
// will fix the carpet, and be an obstacle"). He walks to the bulge, jumps on it with both boots (GX, his legs hanging); it goes
// flat, runs along under the carpet as a low ripple, trembles where it stops and pops up there, **"in random places"** (about
// half of them where Bumbusik is, or will be as she runs); he scratches his head and goes after it. **"If it pops under the player,
// the player is bumped up and falls on their bottom (the gag). If the player is running at that moment, they fall forward and lay
// flat (the gag)"**: 40, 40b (`thingGag`, her clips the jogger's, set from one clock); run into when it is up, 40b too; a hop, the
// low one with a load, clears it. He himself is in her way as any walker (the `Queue`'s hold, his bounce, his turned back for a
// load). A `QUEUES` line of one (tools/population.py `haz_fitter_7`, `fitter`). Until the catch. His pictures: tools/build_fitter.py.

import { Queue } from './hazards.js';
import { FITTER as C, GAGS } from '../config.js';
import { sfx } from '../sfx.js';

const M = 48;                   // px a metre

export class Fitter extends Queue {
    constructor(world, def) {
        super(world, def);
        const s = world.scene, p = this.people[0];
        p.until = def.until;        // (else the people's own refresh shows him again after the catch)
        this.img = s.add.sprite(0, 0, 'fitter-bulge', 0).setOrigin(0.5, C.line / C.cell[1]).setDepth(s.DEPTH.props + 0.1).setVisible(false);
        world.add([this.img]);
        this.floorY = p.sprite.y;
        this.stage = 'walk';        // 'walk', 'stomp', 'scratch'
        // The bulge: 'up' at x since t0; 'run' from x to `to` since t0; 'tremble' at x since t0.
        this.b = { at: 'up', x: def.x1 - 130, t0: -1e9 };
        p.x = def.x0 + 20;
        p.dir = 1;
        world.people.place(p);
        this.gag = null;            // { t0, pic, ... } while her gag plays
        this.hitAt = 0;
    }

    // --- The bulge ---------------------------------------------------------------------------------

    // Where it may come up: along the walk, clear of the stairs' sign.
    free(x) {
        const d = this.def;
        return x >= d.x0 + C.half && x <= d.x1 - C.half && !(d.clear && x > d.clear[0] && x < d.clear[1]);
    }

    // Where it goes next: at random, not close by; half the time where she is, or will be as it comes up.
    next(from) {
        const s = this.scene, her = s.player, d = this.def;
        const on = s.mode === 'play' && s.route === 'inside' && Math.abs(her.y - d.y) < 70 && !this.world.carry && !s.isSafe() && !s.holding;
        if (on && Math.random() < C.atHer) {
            let to = her.x;
            for (let i = 0; i < 5; i++) to = her.x + her.body.velocity.x * (Math.abs(to - from) / C.run + C.trembleMs / 1000);
            to = Math.round(to + Phaser.Math.Between(-4, 4));
            if (this.free(to) && Math.abs(to - from) > C.near / 2) return to;
        }
        for (let i = 0; i < 40; i++) {
            const to = Phaser.Math.Between(Math.ceil(d.x0 + C.half), Math.floor(d.x1 - C.half));
            if (this.free(to) && Math.abs(to - from) >= C.near) return to;
        }
        return from;
    }

    // Off from under his boots: **only his landing on it moves it** (the user: "only his landing on the bulge should trigger the
    // bulge move to another location").
    off(time) {
        const b = this.b;
        this.b = { at: 'run', x: b.x, to: this.next(b.x), t0: time };
        sfx.at(b.x, this.def.y).paperSlide();
    }

    // How high it stands, up for u ms: past its height and back.
    tall(u) {
        const t = Math.max(0, u) / 1000;
        return C.high * (1 - Math.exp(-t * 16) * Math.cos(t * 26));
    }

    bulge(time) {
        const s = this.scene, d = this.def, held = !!this.gag || !!s.scareFrom;
        let b = this.b;
        if (b.at === 'run') {
            const k = (time - b.t0) / 1000 * C.run / Math.max(1, Math.abs(b.to - b.x));
            if (k >= 1) this.b = b = { at: 'tremble', x: b.to, t0: time };
            else this.set('fitter-ripple', C.ripple, b.x + (b.to - b.x) * k);
        }
        if (b.at === 'tremble') {
            if (time - b.t0 >= C.trembleMs && !held) {
                this.b = b = { at: 'up', x: b.x, t0: time };
                sfx.at(b.x, d.y).plop();
            } else this.set('fitter-ripple', Math.floor(time / 50) % 2 ? C.ripple + 2 : C.ripple, b.x);
        }
        if (b.at === 'up') {
            // (His boots on it: flat as they come down.)
            const sq = this.stage === 'stomp' && this.boots ? Math.min(1, Math.max(0, (this.boots - time) / 60)) : 1;
            this.set('fitter-bulge', this.tall(time - b.t0) * sq, b.x);
        }
        this.img.setVisible(!this.gone && this.world.people.shown(this.people[0]));
    }

    set(key, h, x) {
        this.img.setTexture(key, Math.max(0, Math.min(C.frames[key], Math.round(h)))).setPosition(Math.round(x), this.def.y);
    }

    // She on it as it comes up, or run into while it is up.
    touch(time) {
        const s = this.scene, her = s.player, d = this.def, b = this.b;
        if (b.at !== 'up' || s.mode !== 'play' || s.route !== 'inside' || !s.grounded || s.gagPending || s.holding || s.viewing || time < this.hitAt) return;
        if (Math.abs(her.y - d.y) > 6) return;
        const dx = b.x - her.x, v = her.body.velocity.x, rising = time - b.t0 < C.popMs, runs = Math.abs(v) > 40;
        if (Math.abs(dx) > (rising ? C.under : C.meet)) return;
        if (!rising && !(runs && (dx * v > 0 || Math.abs(dx) < 6))) return;
        this.hitAt = time + 1500;
        if (this.world.carry) return this.world.carryBox.spill(b.x, false, 'bulge');
        s.scareContact(b.x, runs ? 'bulgeRun' : 'bulge', { ride: runs ? this.flat(v) : this.bumped() });
    }

    // --- Her gags (`thingGag`) ----------------------------------------------------------------------

    ride(kind, dir) {
        const s = this.scene;
        return {
            play: done => {
                const p = s.player, pic = s.add.sprite(p.x, p.y, 'gags', 0).setDepth(p.depth);
                s.worldLayer.add(pic);
                this.gag = { kind, t0: s.time.now, x: p.x, y: p.y, dir, pic, done, way: Math.abs(s.stopShort(p.x, p.x + dir * GAGS.bulgeRun.way, p.y, 12) - p.x) };
                if (kind === 'up') p.setFlipX(dir < 0);
                sfx.bounce();
                this.showGag(s.time.now);
            },
            show: () => this.tidy(),
        };
    }

    bumped() { return this.ride('up', this.scene.player.flipX ? -1 : 1); }

    flat(v) { return this.ride('flat', v < 0 ? -1 : 1); }

    // A frame of the gags' sheet, its floor's row at y, its middle at x; or one of hers.
    frame(sheet, clip, k, x, y) {
        const s = this.scene, g = this.gag, m = s.cache.json.get(sheet === 'gags' ? 'gags-meta' : 'her-meta');
        g.pic.setTexture(sheet, m.anims[clip][k]).setOrigin(0.5, sheet === 'gags' ? m.floor / m.cell : 1).setFlipX(g.dir < 0).setPosition(Math.round(x), Math.round(y));
    }

    showGag(time) {
        const g = this.gag, u = (time - g.t0) / 1000;
        if (g.kind === 'up') {
            // Bumped up, over backwards, and down on her bottom (its seat on the floor's level, 5 px lower).
            const G = GAGS.bulge, q = u / G.airS;
            if (q < 1) this.frame('gags', 'jog-bowled', 1 + Math.min(6, Math.floor(q * 7)), g.x - g.dir * (21 + 13 * q), g.y + 1 + 4 * q - (G.up * 4 * q * (1 - q) + 8 * (1 - q)));
            else {
                const v = u - G.airS;
                if (!g.down) sfx.thump();
                g.down = true;
                this.frame('gags', 'jog-bowled', Math.min(12, 8 + Math.floor(v * 12)), g.x - g.dir * 34, g.y + G.sitPx - (v < 0.22 ? 5 * Math.max(0, Math.sin(v * 14)) : 0));
                if (v > G.sitS) this.over();
            }
            return;
        }
        // Over it, forward, flat on her belly.
        const G = GAGS.bulgeRun, q = u / G.airS, k = g.way / G.way;
        if (q < 1) {
            const y = g.y - (G.up * 4 * q * (1 - q) + 10 * (1 - q));
            if (q < 0.45) this.frame('her', 'tripfall', q < 0.2 ? 0 : 1, g.x + g.dir * 62 * q * k, y + 1);
            else this.frame('gags', 'jog-shoved', 14, g.x + g.dir * 62 * q * k, y);
        } else if (u < G.airS + 0.15) {
            if (!g.down) sfx.bellyFlop();
            g.down = true;
            this.frame('gags', 'jog-shoved', 15, g.x + g.dir * 66 * k, g.y);
        } else {
            this.frame('her', 'dazed-lie', 1 + Math.floor((u - G.airS) * 6) % 5, g.x + g.dir * G.way * k, g.y + 2);
            if (u > G.airS + G.lieS) this.over();
        }
    }

    over() {
        const g = this.gag;
        if (g.ended) return;
        g.ended = true;
        g.done();
    }

    tidy() {
        this.gag?.pic.destroy();
        this.gag = null;
    }

    respawned() { this.tidy(); }

    // --- His round ----------------------------------------------------------------------------------

    browse(dt, time) {
        const s = this.scene, her = s.player, d = this.def, P = this.world.people, p = this.people[0];
        const level = s.route === 'inside' && Math.abs(her.y - d.y) < 60, held = !!this.gag || !!s.scareFrom;
        if (this.stage === 'stomp') return this.stomp(p, time);
        if (this.busy(p, time)) return;
        p.aside = !held && ((!!this.world.carry && level && Math.abs(her.x - p.x) < 62) || time < (this.criedUntil ?? 0));
        let walking = false;
        if (p.aside) {
            this.still(p, p.meta.back);
        } else if (this.stage === 'scratch') {
            const A = p.meta.anims.scratch, k = Math.floor((time - this.t0) / 1000 * C.scratchFps);
            if (k >= A.length) this.stage = 'walk';
            else this.still(p, A[k]);
        } else if (!held && this.b.at === 'up') walking = this.after(p, time, dt, level);
        else if (this.b.at !== 'up') p.dir = Math.sign((this.b.to ?? this.b.x) - p.x) || p.dir;
        if (!p.aside && this.stage === 'walk' && !(walking && P.anim(p, 'walk', { speed: this.pace(p) }))) this.still(p, p.meta.stand);
        p.moving = walking ? p.dir * p.v * M : 0;
        P.place(p);
        p.blocking = !p.aside;
        this.hold(p, time);
    }

    still(p, frame) {
        p.sprite.anims.stop();
        p.sprite.setFrame(frame);
    }

    // A tangerine: gathering for his jump he lets the jump be and eats it, the bulge left up for after; in the air or landing
    // he takes none (his frames are the jump's: eating then, he stood with it glued to him, the user's play).
    offered(t) {
        if (this.stage !== 'stomp') return super.offered(t);
        if (!this.boots || this.scene.time.now - this.t0 >= C.gatherMs) return false;
        if (!super.offered(t)) return false;
        this.stage = 'walk';
        this.boots = 0;
        return true;
    }

    // A step after the bulge, and beside it the jump. (Never into Bumbusik stood in his way, nor down on her.)
    after(p, time, dt, level) {
        const her = this.scene.player, b = this.b, to = Math.sign(b.x - p.x) || p.dir, gap = Math.abs(b.x - p.x), step = p.v * M * dt;
        const ahead = (her.x - p.x) * to;
        p.dir = to;
        if (gap <= C.beside + 1) {
            if (time - b.t0 < C.popMs * 2 || level && Math.abs(her.x - b.x) < C.clear) return false;
            this.stage = 'stomp';
            this.t0 = time;
            this.from = p.x;
            this.boots = time + C.gatherMs + C.airMs;
            return false;
        }
        if (level && ahead > 0 && ahead < 40 && Math.abs(her.body.velocity.x) < 20) return false;
        p.x += to * Math.min(step, gap - C.beside);
        return true;
    }

    // His jump, its frames set from one clock: he gathers, up and forward, both boots down on it, up out of his squat.
    stomp(p, time) {
        const A = p.meta.anims.stomp, t = time - this.t0, b = this.b, d = this.def;
        let k, up = 0;
        if (t < C.gatherMs) k = Math.min(4, Math.floor(t / C.gatherMs * 5));
        else if (t < C.gatherMs + C.airMs) {
            const q = (t - C.gatherMs) / C.airMs;
            k = 5 + Math.min(6, Math.floor(q * 7));
            up = C.up * 4 * q * (1 - q);
            p.x = this.from + (b.x - this.from) * q;
        } else {
            if (this.boots) {
                this.boots = 0;
                p.x = b.x;
                sfx.at(b.x, d.y).towelFlump();
                this.off(time);
            }
            k = 12 + Math.floor((t - C.gatherMs - C.airMs) / 1000 * 12);
        }
        p.moving = 0;
        p.aside = false;
        this.still(p, A[Math.min(k, A.length - 1)]);
        this.world.people.place(p);
        p.sprite.y = this.floorY - Math.round(up);
        // (With a load in her hands she gets by him in his jump too.)
        p.blocking = !(this.world.carry && Math.abs(this.scene.player.x - p.x) < 62);
        this.hold(p, time);
        if (k >= A.length) {
            this.stage = 'scratch';
            this.t0 = time;
        }
    }

    // --- Each frame ----------------------------------------------------------------------------------

    update(dt, time) {
        super.update(dt, time);
        if (this.gone) return this.img.setVisible(false);
        this.bulge(time);
        if (this.gag) this.showGag(time);
        else this.touch(time);
    }

    // (For the tests.)
    state() {
        const p = this.people[0], g = this.gag, b = this.b;
        return { x: p.x, dir: p.dir, stage: this.stage, blocking: !!p.blocking, y: p.sprite.y - this.floorY, gone: !!this.gone,
                 b: { at: b.at, x: b.x, to: b.to ?? null, h: +this.img.frame.name, seen: this.img.visible }, gag: g && { kind: g.kind, down: !!g.down, at: [g.pic.x, g.pic.y] } };
    }
}
