// The shaft's fan, its gusts and its spiders (the linen room's shaft; the user, 2026-12-07). The fan stands upright at the forward
// end behind its wire grille, turning slowly in the calm and fast in a gust. One round (`SHAFT.wind`): a calm, the tell (dust
// stirs, the steel rattles), the gust down the whole shaft. **In the gust she is slid back**, unless she had stopped at one of its
// joints, where she has a flange to hold: then she stays as long as no way is held. Four spiders hang on their threads in her way
// (`data.duct.spiders`): up out of it from the tell until a moment after the gust, so that she slips under as the wind drops; crawled
// into, or coming down on her, **"it gets tangled in her hair, she is furiously trying to get it out, respawn"** (the user: 42, `thingGag`). The round starts
// with her, in the calm, each time she comes into the shaft. The pictures: tools/build_shaft.py (`wind_pieces`).

import { PLAYER, SHAFT, VERBS } from '../config.js';
import { sfx } from '../sfx.js';
import { rumbleNow } from '../rumble.js';

const CELL = 84;

export class ShaftWind {
    constructor(world, depth) {
        const s = world.scene, D = s.DEPTH, L = s.cache.json.get('shaft').wind;
        this.world = world;
        this.scene = s;
        this.L = L;
        this.fan = s.add.sprite(L.fan[0], L.fan[1], 'shaft-fan', 0).setOrigin(0).setDepth(depth);
        // The threads; each spider behind her (its place its thread's, at whole px).
        this.threads = s.add.graphics().setDepth(depth + 0.0002);
        this.spiders = world.data.duct.spiders.map(x => ({ x, down: 1, taken: false, grace: false,
            img: s.add.sprite(x - 7, 0, 'shaft-spider', 0).setOrigin(0).setDepth(depth + 0.0004) }));
        // The dust and the wind, over her and under the joints' near halves.
        this.air = s.add.graphics().setDepth(D.player + 0.04);
        world.add([this.fan, this.threads, ...this.spiders.map(q => q.img), this.air]);
        const rnd = new Phaser.Math.RandomDataGenerator(['shaft']);
        this.motes = Array.from({ length: 40 }, () => [rnd.frac(), rnd.between(0, 29), rnd.between(60, 120)]);
        this.streaks = Array.from({ length: 14 }, () => [rnd.frac(), rnd.between(0, 29), rnd.between(330, 450), rnd.between(12, 28)]);
        this.t = 0;                 // s into the round
        this.turn = 0;
        this.rate = SHAFT.wind.slow;
        this.held = null;           // in a gust: 'grip' or 'slide'
        this.outS = 0;              // s left of her coming up out of the braced pose
        this.gag = null;
        this.show(0);
    }

    // The round's part: 'calm', 'tell', 'blow', and s into it.
    phase() {
        const w = SHAFT.wind, t = this.t;
        return t < w.calm ? ['calm', t] : t < w.calm + w.tell ? ['tell', t - w.calm] : ['blow', t - w.calm - w.tell];
    }

    // Shown with the shaft's own pictures (`shown`, 0 to 1; 0 in the outside view: the world's `shaftAway`).
    show(shown) {
        const on = shown > 0;
        for (const o of [this.fan, this.threads, this.air]) o.setVisible(on).setAlpha(shown);
        for (const q of this.spiders) q.img.setVisible(on && !q.taken).setAlpha(shown);
    }

    // Whether the wind has her: in play on the shaft's run.
    on() {
        const s = this.scene;
        return s.mode === 'play' && s.route === 'duct' && s.player.y >= this.world.data.duct.lower - 2;
    }

    update(dt, time) {
        const s = this.scene, sh = this.world.shaft, w = SHAFT.wind, inDuct = s.route === 'duct';
        if (inDuct && !this.was) this.reset();
        this.was = inDuct;
        if (this.gag) this.playGag(dt);
        const shown = sh.away ? 0 : sh.shown;
        this.show(shown);
        if (!shown) return;
        const before = this.phase()[0];
        if (this.on()) this.t = (this.t + dt) % (w.calm + w.tell + w.blow);
        const [phase, q] = this.phase();
        if (phase !== before) {
            if (phase === 'tell') {
                sfx.gust(w.tell + w.blow);
                sfx.rattle();
                s.time.delayedCall(w.tell * 500, () => { if (s.route === 'duct') sfx.rattle(); });
            }
            if (before === 'blow') {
                if (this.held) this.outS = 0.15;
                this.held = null;
            }
        }
        // The fan: its blades' pace, easing; in the gust their blur.
        const wind = phase === 'blow';
        const want = phase === 'tell' || (phase === 'calm' && q < 0.6 && this.gusted) ? w.quick : w.slow;
        if (wind) this.gusted = true;
        this.rate += (want - this.rate) * Math.min(1, dt * 6);
        this.turn += dt * this.rate;
        this.fan.setFrame(wind ? 8 + Math.floor(time / 50) % 4 : Math.floor(this.turn) % 8);
        this.updateSpiders(dt, time, phase, q);
        this.drawAir(time / 1000, phase);
    }

    reset() {
        this.t = 0;
        this.gusted = false;
        this.held = null;
        this.outS = 0;
        for (const q of this.spiders) Object.assign(q, { down: 1, taken: false, grace: false });
    }

    // Back at her checkpoint: the shaft's pictures gone under the fade, its spiders back on their threads.
    respawned() {
        if (!this.gag) return;
        this.gag = null;
        this.reset();
        // (`?stay`, back where she was hit: the spider there up, until she is out from under it.)
        const x = this.scene.player.x, near = SHAFT.wind.under;
        for (const q of this.spiders) if (Math.abs(q.x - x) < near) Object.assign(q, { down: 0, grace: true });
        const sh = this.world.shaft;
        sh.shown = Math.min(sh.shown, 0.01);
    }

    // --- Her in the gust ------------------------------------------------------------------------------

    // Asked by the ship scene each frame of play with the way she holds: null, 'grip' or 'slide'.
    hold(dir) {
        if (!this.on() || this.scene.holding || this.phase()[0] !== 'blow') return null;
        if (!this.held) this.held = !dir && this.joint() !== null ? 'grip' : 'slide';
        else if (this.held === 'grip' && dir) this.held = 'slide';
        return this.held;
    }

    // Where she is with her hands on the joint nearest them, if one is within reach.
    joint() {
        const w = SHAFT.wind, x = this.scene.player.x;
        const at = this.world.data.duct.joints.map(j => j + 2 + w.hand).reduce((a, b) => Math.abs(b - x) < Math.abs(a - x) ? b : a);
        return Math.abs(at - x) <= w.grip ? at : null;
    }

    // Her speed in the gust, px/s: onto the joint's flange; or slid back, as far as the slope's foot.
    speed(dt) {
        const w = SHAFT.wind, p = this.scene.player, q = this.phase()[1];
        if (this.held === 'grip') {
            const to = this.joint() ?? p.x;
            return Phaser.Math.Clamp((to - p.x) / Math.max(dt, 1 / 120), -60, 60);
        }
        if (this.world.shaftEnd()) return 0;
        rumbleNow('gust', 400);
        return w.slide * Math.min(1, q / 0.2, Math.max(0, (w.blow - q) / 0.2));
    }

    // Her picture in the gust, braced (and coming up out of it): true while it is this one.
    pose(dt) {
        const s = this.scene, p = s.player, F = this.L.anims.brace;
        let i;
        if (this.held && this.phase()[0] === 'blow') {
            const n = Math.floor(this.phase()[1] * VERBS.crawlFps);
            i = n < 3 ? n : 3 + (n - 3) % (F.length - 3);
        } else {
            if (this.outS <= 0 || Math.abs(p.body.velocity.x) > 5) { this.outS = 0; return false; }
            i = Math.min(2, Math.floor(this.outS * VERBS.crawlFps));
            this.outS -= dt;
        }
        s.idle = null;
        s.idleAt = s.time.now + 4000;
        p.anims.stop();
        p.setTexture('her-shaft', F[i]).setFlipX(true);
        return true;
    }

    // --- The spiders ----------------------------------------------------------------------------------

    updateSpiders(dt, time, phase, q) {
        const s = this.scene, p = s.player, w = SHAFT.wind, d = this.world.data.duct, top = d.lower - d.height;
        const up = phase !== 'calm' || (this.gusted && q < w.up);
        const g = this.threads.clear();
        for (const sp of this.spiders) {
            if (sp.taken) continue;     // (in her hair: nothing left of its thread, the user)
            // (Down onto her too, if she is still under it: the user, 2026-12-07.)
            const was = sp.down;
            sp.grace &&= Math.abs(p.x - sp.x) < w.under;
            if (up || sp.grace) sp.down = Math.max(0, sp.down - dt * w.upRate);
            else sp.down = Math.min(1, sp.down + dt * w.downRate);
            const y = top + 2 + Math.round(sp.down * w.hang);
            if (sp.down > 0.02) g.fillStyle(0xbec8d2, 1).fillRect(sp.x, top + 1, 1, y - top);
            sp.img.setPosition(sp.x - 7, y).setFrame(sp.down !== was && Math.floor(time / 100) % 2 ? 1 : 0);
            // Crawled into, her face at it, whichever way she goes; or down onto her head, her back (her shins are under it).
            if (!this.on() || this.gag || sp.down < 0.4) continue;
            const ahead = (sp.x - p.x) * (p.flipX ? -1 : 1);
            if (ahead > w.face || ahead < -w.back) continue;
            if (s.scareContact(sp.x, 'spider', { ride: this.ride(sp) }) === null) continue;
            return;
        }
    }

    // Her gag (42): she starts, the spider off its thread onto her head; then both hands tearing at her hair, it stuck fast.
    ride(sp) {
        const s = this.scene;
        return {
            play: done => {
                const p = s.player;
                sp.taken = true;
                sp.img.setVisible(false);
                const pic = s.add.sprite(p.x, p.y, 'her-shaft', this.L.anims.start[0]).setFlipX(p.flipX).setDepth(p.depth);
                pic.setDisplayOrigin(CELL / 2, CELL - PLAYER.sink - VERBS.crawlDrop);
                const bug = s.add.sprite(sp.img.x, sp.img.y, 'shaft-spider', 0).setOrigin(0).setDepth(p.depth + 0.001);
                s.worldLayer.add([pic, bug]);
                this.gag = { t: 0, pic, bug, from: [sp.img.x, sp.img.y], done };
            },
            show: () => {
                this.gag?.pic.destroy();
                this.gag?.bug.destroy();
            },
        };
    }

    playGag(dt) {
        const G = this.gag, w = SHAFT.wind, A = this.L.anims, steps = w.start;
        if (!G.pic.active) return;
        G.t += dt;
        const n = Math.floor(G.t * VERBS.crawlFps);
        if (n < steps.length) {
            G.pic.setFrame(A.start[steps[n]]);
            // (Onto her head, then with it: her hair's top in each frame, from the builder.)
            const [hx, hy] = this.L.on[steps[n]], left = G.pic.x - CELL / 2, topY = G.pic.y - G.pic.displayOriginY;
            const to = [left + (G.pic.flipX ? CELL - hx - 14 : hx), topY + hy], k = Math.min(1, (n + 1) / 3);
            G.bug.setPosition(Math.round(G.from[0] + (to[0] - G.from[0]) * k), Math.round(G.from[1] + (to[1] - G.from[1]) * k));
            return;
        }
        const q = G.t - steps.length / VERBS.crawlFps, i = Math.floor(q * w.tangleFps), F = A.tangle;
        G.bug.setVisible(false);
        G.pic.setFrame(F[i < 2 ? i : 2 + (i - 2) % (F.length - 2)]);
        // (Her hands in her hair: a rustle now and then.)
        if (i >= 2 && i % 6 === 2 && G.rustled !== i) {
            G.rustled = i;
            sfx.cloth();
        }
        if (q >= w.tangle && G.done) {
            const done = G.done;
            G.done = null;
            done();
        }
    }

    // --- The air --------------------------------------------------------------------------------------

    drawAir(t, phase) {
        const g = this.air.clear();
        if (phase === 'calm') return;
        const d = this.world.data.duct, v = this.scene.cameras.main.worldView;
        const x0 = Math.max(v.x - 30, d.x0 + 20), x1 = Math.min(v.right + 10, d.slopeFoot - 24), W = v.width + 40, y = d.lower - d.height + 3;
        for (const [k, dy, sp] of this.motes) {
            const x = Math.floor(v.x - 20 + (k * W + t * sp * (phase === 'blow' ? 4 : 1)) % W);
            if (x >= x0 && x < x1) g.fillStyle(0xbeb4a5, 0.7).fillRect(x, y + 2 + dy, 1, 1);
        }
        if (phase !== 'blow') return;
        for (const [k, dy, sp, len] of this.streaks) {
            const x = Math.floor(v.x - 30 + (k * W + t * sp) % W), a = Math.max(x, x0), b = Math.min(x + len, x1);
            if (b > a) g.fillStyle(0xebebeb, 0.42).fillRect(a, y + dy, b - a, 1);
        }
    }
}
