// Le Bistro's violinist (part 11's deck 12, 53; the user, 2026-12-18: 12AL, a concert violinist in a midnight-blue gown, her eyes closed). She plays at the
// beehive lady's table (`at` the line's first end, 12AR), her back to us, out of her way and washed as the room, walks across to the couple's table, plays
// there, and back: only walking is she in Bumbusik's way (10f, a passenger as any). She never walks into her standing: back to the table she came from.
// Dashed through, she hits a wrong note ("A wrong note"): the bow slips, her eyes fly open, she looks the way Bumbusik went, closes them and plays on. A
// tangerine that comes at her walking she bats back with a flick of the bow, her eyes shut; at a table, or low on the floor, it goes by her. The couple at the
// window kiss while she is at the lady's table, never behind her (`pair`). Her music is a recording (assets/source/sound/violin/README.md), looped, as loud as
// she is near, broken off by the wrong note. A `QUEUES` line of one (tools/population.py `haz_violin_12`, `violin`); her pictures:
// assets/source/people/violinist-raw/.

import { Queue } from './hazards.js';
import { CRY, VIOLIN as C } from '../config.js';
import { sfx } from '../sfx.js';

export class Violinist extends Queue {
    constructor(world, def) {
        super(world, def);
        this.p = this.people[0];
        this.stage = 'lady';            // 'lady', 'couple' (at a table), 'walk'
        this.t = 0;                     // s into it
        this.way = 1;                   // (the way of her next walk)
        this.play = 0;                  // s of her playing, her arm's clock
        this.kiss = -C.kissAt;          // s into the couple's kiss
        if (this.p) this.show('play', 0, -1);
    }

    show(clip, i, dir) {
        const p = this.p, A = p.meta.anims[clip];
        p.dir = dir;
        p.sprite.anims.stop();
        p.sprite.setFrame(A[Math.max(0, Math.min(A.length - 1, i))]);
        this.world.people.place(p);
    }

    go(stage) {
        this.stage = stage;
        this.t = 0;
        if (stage === 'lady') this.kiss = -C.kissAt;
    }

    browse(dt, time) {
        const s = this.scene, her = s.player, p = this.p, d = this.def;
        if (!p || !(dt > 0)) return;
        this.t += dt;
        this.play += dt;
        p.moving = 0;
        const loop = (clip, fps) => Math.floor(this.play * fps) % p.meta.anims[clip].length;
        if (this.act) this.acting(dt, time);
        else if (this.stage !== 'walk') {
            // (The picture from behind has the violin to her left: turned round at the lady's table, so that the bow is clear of her glass.)
            this.show('play', loop('play', C.playFps), this.stage === 'lady' ? -1 : 1);
            if (this.t >= C.stay) {
                this.way = this.stage === 'lady' ? 1 : -1;
                this.go('walk');
            }
        } else {
            const to = this.way, end = to > 0 ? d.x1 : d.x0, step = d.v * 48 * dt, ahead = (her.x - p.x) * to;
            const down = time < (this.bouncedAt ?? 0) && s.mode !== 'play';             // (she has just bounced off her: she plays on where she stands)
            const met = s.mode === 'play' && s.route === 'inside' && Math.abs(her.y - d.y) < 60 && ahead > 0 && ahead < C.near && Math.abs(her.body.velocity.x) < 20;
            if (met) this.way = -to;
            else if (!down) {
                p.x = (end - p.x) * to <= step ? end : p.x + to * step;
                p.moving = to * d.v * 48;
            }
            this.show('walk', loop('walk', C.walkFps), this.way);
            if (p.x === end && !met) this.go(to > 0 ? 'couple' : 'lady');
        }
        p.blocking = this.stage === 'walk' && this.act?.clip !== 'note' && time >= (this.criedUntil ?? 0);
        if (p.blocking) this.hold(p, time);
        this.pair(dt);
        this.music();
    }

    // The wrong note, or the flick of the bow.
    acting(dt, time) {
        const a = this.act, fps = a.clip === 'note' ? C.noteFps : C.batFps;
        a.t += dt;
        if (a.t >= this.p.meta.anims[a.clip].length / fps) {
            this.act = null;
            this.play = 0;
            return;
        }
        this.show(a.clip, Math.floor(a.t * fps), a.dir);
        if (a.ball) this.bat(a, time);
    }

    // The couple at the window: hand in hand, his kiss once she is at the other table; after the catch, when she is gone, every so often.
    pair(dt) {
        const p = this.world.people.byId.amb_bistro_pair;
        if (!p?.on) return;
        if (p.state !== 'acting') { p.state = 'acting'; p.owned = true; }
        this.kiss += dt;
        const A = p.meta.anims.kiss, i = Math.floor(this.kiss * p.meta.fps.kiss), on = this.kiss >= 0 && i < A.length;
        if (this.gone && this.kiss > A.length / p.meta.fps.kiss) this.kiss = -C.kissRest;
        p.sprite.anims.stop();
        p.sprite.setFrame(on ? A[i] : p.meta.stand);
        this.kissing = on;
    }

    // Her music, as loud as it is near; none on another deck, or while the wrong note has it.
    music() {
        const s = this.scene, p = this.p, near = Math.abs(s.player.x - p.x) < C.from && Math.abs(s.player.y - this.def.y) < 60;
        if (near) sfx.preload(C.src);
        const level = near && !this.gone && this.act?.clip !== 'note' ? sfx.reaches(p.x, this.def.y - 40, C.full, C.from) : 0;
        if (level > 0.02) {
            this.song ??= sfx.loop(C.src, 0, 0.1, { from: C.loop[0], length: C.loop[1] });
            this.song.level(C.gain * level);
        } else this.silent();
    }

    silent() {
        this.song?.stop();
        this.song = null;
    }

    update(dt, time) {
        super.update(dt, time);
        if (this.gone) {
            this.silent();
            this.pair(dt);
        } else if (this.song && (Math.abs(this.scene.player.x - this.p.x) > C.from || Math.abs(this.scene.player.y - this.def.y) > 60 || this.scene.route !== 'inside')) this.silent();
    }

    // Dashed through: the wrong note, her eyes after Bumbusik.
    dashed(p) {
        if (this.act?.clip === 'note') return;
        const her = this.scene.player;
        this.act = { clip: 'note', t: 0, dir: (her.body.velocity.x || (her.flipX ? -1 : 1)) < 0 ? -1 : 1 };
        this.silent();
        sfx.at(p.x, this.def.y).wrongNote();
    }

    // "Excuse me!" with a load: she is let by a while. The cry alone, with nobody through her, she does not hear.
    heard() {
        if (!this.world.carry || !this.world.hears(this.p.x, this.def.y)) return;
        this.criedUntil = this.scene.time.now + CRY.startleMs;
    }

    // A tangerine on its way to her walking: her flick begins so that the bow is there as it comes.
    offered(t) {
        const p = this.p, d = this.def, b = t.img.body, time = this.scene.time.now;
        if (this.gone || !p?.on || this.act || t.resting || !b || t.route !== 'inside' || !p.blocking || time < (t.battedUntil ?? 0)) return false;
        const dx = t.img.x - p.x, side = Math.sign(dx) || 1, v = -b.velocity.x * side;       // (px/s toward her)
        if (v < 20 || Math.abs(dx) < 4) return false;
        const at = C.batAt / C.batFps, eta = Math.max(0, (Math.abs(dx) - C.bow) / v);
        if (eta > at) return false;
        // (How high it will be there: over her head it flies on over her, under her bow it rolls on.)
        const g = this.scene.physics.world.gravity.y + b.gravity.y, high = d.y - t.img.y - b.velocity.y * eta - g * eta * eta / 2;
        if (high < C.batHigh[0] || high > C.batHigh[1]) return false;
        this.act = { clip: 'bat', t: Math.max(0, at - eta), dir: side, at, ball: t };
        return false;
    }

    bat(a, time) {
        if (a.done || a.t < a.at) return;
        a.done = true;
        const t = a.ball, b = t.img?.body;
        if (!b || !t.img.active || Math.abs(t.img.x - this.p.x) > C.bow + 30) return;
        b.setVelocity(a.dir * C.batV[0], -C.batV[1]);
        t.battedUntil = time + 600;
        sfx.at(t.img.x, this.def.y).bowFlick();
    }

    // (For the tests.)
    state() {
        const p = this.p;
        return { x: p.x, dir: p.dir, way: this.way, stage: this.stage, blocking: !!p.blocking, act: this.act?.clip ?? null, kissing: !!this.kissing, playing: !!this.song, level: this.song?.gain ?? 0, frame: p.sprite.frame.name, on: p.on };
    }
}
