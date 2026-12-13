// The Medical Center (deck 3; plan-the-rest §7j, the user, 2026-12-07): a room with nobody in it. Three moments by E, with
// empty hands, again at every E; each a secret since 2026-12-13 (`sec_bell`, `sec_eye_chart`, `sec_scale`: the user, "every
// usable item in the Medical Center a secret"): its chime the first time she does it to its end. Any key after each one's main
// part ends it.
import { MEDICAL } from '../config.js';
import { sfx } from '../sfx.js';

export const medical = {
    // E at the desk: she steps beside the bell, brings her hand down on it (her `bell-tap`, the bell's button down while
    // her palm is on it), waits, looks round; nobody comes: she turns to us and shrugs, free as it plays.
    deskBell(thing) {
        const s = this.scene, w = this.world, her = s.player, M = MEDICAL.bell;
        const frames = s.cache.json.get('her-meta').anims['bell-tap'];
        if (w.carry || s.holding || s.towel || !frames) return false;
        const bell = thing.items[0], side = her.x < bell.x ? -1 : 1;
        this.momentAt = s.time.now;
        w.cut(async () => {
            await this.stepTo(bell.x + side * M.stand, side > 0);
            for (const [k, ms] of M.frames) {
                her.anims.stop();
                her.setTexture('her', frames[k]);
                bell.setFrame(k === M.hit ? 'desk-bell-down' : 'desk-bell');
                if (k === M.hit) sfx.at(bell.x, bell.y).deskBell();
                await w.wait(ms);
            }
            s.pose('stand');
            if (await this.waitOrKey(M.wait)) return;
            // (Her look round at its own pace, not her run's leftover one: her shrug's rule.)
            const pace = her.anims.timeScale;
            her.anims.timeScale = 1;
            her.anims.play('her-idle-look');
            const cut = await this.waitOrKey(her.anims.currentAnim.duration);
            her.anims.timeScale = pace;
            s.pose('stand');
            if (cut) return;
            s.mode = 'play';
            s.shrug();
            w.secretFound(thing.id);
        });
        return true;
    },

    // E at the eye chart: she turns her back to us and looks at it, scratches the back of her head and stays so a moment,
    // then turns to us and shrugs (the user, 2026-12-07: covering an eye, the plan's, did not read from behind).
    // The Art Gallery's cat portrait too, deck 7 (the user: "Like in the medical room"): a second still there or ↑, where
    // she stands (`here`); the handlers' painting come up to her ends it (`lookCut`, src/world/movers.js).
    eyeChart(thing) {
        const s = this.scene, w = this.world, her = s.player, M = MEDICAL.chart;
        const frames = s.cache.json.get('her-meta').anims['head-scratch'];
        if (w.carry || s.holding || s.towel || !frames) return false;
        const left = her.flipX;
        this.momentAt = s.time.now;
        w.cut(async () => {
            await this.stepTo(thing.here ? her.x : thing.x, false);
            s.pose('back');
            let key = await this.waitOrKey(M.look);
            for (const [k, ms] of M.frames) {
                if (key) break;
                her.anims.stop();
                her.setTexture('her', frames[k]);
                key = await this.waitOrKey(ms);
            }
            if (!key) {
                s.pose('back');
                key = await this.waitOrKey(M.after);
            }
            s.pose('stand');
            her.setFlipX(left);
            if (key) return;
            s.mode = 'play';
            s.shrug();
            // (Both secrets, the cat portrait (`sec_cat_look`, the user, 2026-12-09) and the eye chart: the chime the first
            // time, as she shrugs.)
            w.secretFound(thing.id);
        });
        return true;
    },

    // E at the scale: she steps onto it facing its dial, stands while the needle swings and settles, leans in to read it, and
    // steps back down. (A key while she is on it: down at once, at twice the pace.)
    weighIn(thing) {
        const s = this.scene, w = this.world, her = s.player, M = MEDICAL.scale, A = s.cache.json.get('her-meta').anims;
        if (w.carry || s.holding || s.towel || !A['lean-read']) return false;
        const floor = thing.y;
        this.momentAt = s.time.now;
        w.cut(async () => {
            await this.stepTo(thing.x + M.from, true);
            her.body.enable = false;
            await this.walkScale(thing.x, M.from, M.at, M.px, floor, () => { this.onScale = true; sfx.at(thing.x, floor).creak(); });
            let key = await this.waitOrKey(M.wait);
            for (const [k, ms] of M.lean) {
                if (key) break;
                her.anims.stop();
                her.setTexture('her', A['lean-read'][k]);
                key = await this.waitOrKey(ms);
            }
            this.onScale = false;
            await this.walkScale(thing.x, M.at, M.from, M.px * (key ? 2 : 1), floor);
            her.body.enable = true;
            her.body.reset(her.x, floor);
            if (!key) w.secretFound(thing.id);      // (read to the end: the chime as she is down again)
        });
        return true;
    },

    // Along the scale's platform and onto it or off it (backwards), from and to px from its middle, her face to its dial;
    // `onto` as she comes up on it.
    walkScale(mid, from, to, px, floor, onto) {
        const s = this.scene, her = s.player, M = MEDICAL.scale, frames = s.cache.json.get('her-meta').anims.walk;
        const dir = Math.sign(to - from), [out, up] = M.edge;
        her.anims.stop();
        her.setFlipX(true);
        return new Promise(done => {
            let t = 0;
            const step = (time, delta) => {
                t += delta / 1000;
                const d = dir > 0 ? Math.min(to, from + px * t) : Math.max(to, from - px * t);
                const k = Phaser.Math.Clamp((out - d) / (out - up), 0, 1), i = Math.floor(t * M.fps * px / M.px) % frames.length;
                her.x = Math.round(mid + d);
                her.y = floor - Math.round(M.up * k);
                her.setTexture('her', frames[dir < 0 ? i : frames.length - 1 - i]);
                if (k > 0.5) { onto?.(); onto = null; }
                if (d !== to) return;
                s.events.off('update', step);
                s.pose('stand');
                done();
            };
            s.events.on('update', step);
        });
    },

    // The scale's needle: a spring to where it should be, stopped at both its ends; drawn px by px over the dial.
    updateScale(dt) {
        const s = this.scene, w = this.world, M = MEDICAL.scale;
        const t = this.scaleThing ??= w.things.find(q => q.id === 'sec_scale');
        if (!t || s.route !== t.route) return;
        if (!this.needle) {
            this.needle = s.add.graphics().setDepth(t.items[0].depth + 0.002);
            w.add([this.needle]);
            t.items.push(this.needle);
            this.swing = { at: M.rest, v: 0, drawn: null };
        }
        const q = this.swing;
        const to = this.onScale ? Math.min(M.stop, M.her + M.each * (s.infiniteTangerines() ? 99 : s.save.tangerines)) : M.rest;
        // (In small steps, so that a slow frame does not throw it.)
        for (let left = Math.min(dt, 0.1); left > 0; left -= 1 / 120) {
            const h = Math.min(left, 1 / 120);
            q.v += (M.spring * (to - q.at) - M.drag * q.v) * h;
            q.at += q.v * h;
            if (q.at < M.rest || q.at > M.stop) {
                q.at = Phaser.Math.Clamp(q.at, M.rest, M.stop);
                q.v *= -0.3;
            }
        }
        const deg = Math.round(q.at);
        if (deg === q.drawn) return;
        q.drawn = deg;
        const x = t.x + M.hub[0], y = t.y - M.hub[1], a = deg * Math.PI / 180, g = this.needle.clear();
        g.fillStyle(0xc82c38, 1);
        for (let r = 1; r <= M.long; r++) g.fillRect(x + Math.round(Math.sin(a) * r), y - Math.round(Math.cos(a) * r), 1, 1);
        g.fillStyle(0x2e222f, 1).fillRect(x, y, 1, 1);
    },

    // A few steps to a spot, facing the way given once there.
    async stepTo(x, left) {
        const s = this.scene, her = s.player;
        her.body.setVelocity(0, 0);
        if (Math.abs(her.x - x) > 1) {
            s.pose('run', 0.6);
            her.setFlipX(x < her.x);
            await this.world.tween({ targets: her, x, duration: Math.abs(x - her.x) * 9 + 40 });
            s.pose('stand');
        }
        her.x = x;
        her.setFlipX(left);
    },

    // So long, or until a key is pressed afresh: whether one was. (Not one still held from her walk here, and not the E
    // that began it, `momentAt`. `lookCut`: when the gallery's handlers came up to her, which ends it too.)
    waitOrKey(ms) {
        const s = this.scene, KEYS = ['left', 'right', 'up', 'down', 'jump', 'dash', 'throw', 'activate', 'escape'];
        return new Promise(done => {
            let t = 0;
            const step = (time, delta) => {
                const key = this.lookCut > this.momentAt || (s.time.now > this.momentAt + 50 && KEYS.some(k => s.controls.state[`${k}Pressed`]));
                t += delta;
                if (!key && t < ms) return;
                s.events.off('update', step);
                done(key);
            };
            s.events.on('update', step);
        });
    },
};
