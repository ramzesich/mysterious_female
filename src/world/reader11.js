// The Great Outdoors' reader (deck 11, the table at 237 m; plan-the-rest row 71, the user, 2026-12-15: 11CS, 11CV, 11CZ with "A real cover"): an old lady with a
// tablet in the terrace's own patio chair. Now and then she folds its cover shut and lays it on the table (the warning), slides back with the chair, stands and
// stretches in Bumbusik's way, sits again, pulls the chair in and reads on: a plain round. Up, she bounces her (a `QUEUES` line of one, tools/population.py
// `haz_reader_11`, `reader11`); sitting, Bumbusik passes in front.
// **The dash** ("Both"): past her reading, she looks up after her (or back over her shoulder); at her stretching, she drops into her chair at the shout, gets her
// breath back and reads on. **A tangerine:** reading, she takes no notice of it; up, she catches it, sits down with it and eats it. A load near her, or "Excuse
// me!": she does not get up, or sits down again, out of the way.
// Every frame is set from one list of [clip, frame, ms] with the chair's place and the tangerine's by the frame. assets/source/people/reader11-raw/ (README.md).

import { Queue } from './hazards.js';
import { READER11 as C } from '../config.js';
import { sfx } from '../sfx.js';

const FRUIT = ['tangerine', 'tangerine-bit1', 'tangerine-bit2'];
const seq = (clip, frames, ms) => frames.map(f => [clip, f, ms]);
const span = (a, b) => Array.from({ length: Math.abs(b - a) + 1 }, (_, i) => a + i * Math.sign(b - a || 1));

// What she does, frame by frame (the paces approved by the user on the previews, 2026-12-15).
const SHUTS = [['tab', 4, 130], ['tab', 5, 160], ['tab', 6, 200], ...seq('tab', span(7, 11), 110), ...seq('tab', [13, 14], 120)];
const RISES = seq('tab', span(15, 28), 120);
const STRETCH = seq('tab', [29, 30, 31, 30], 160);
const OPENS = seq('tab', [14, 13, 11, 10, 9, 8, 7, 6, 5, 4], 110);
const PULLS = seq('tab', [19, 18, 17, 16], 110);                // (the chair back to the table)
const DROPS = [['drop', 1, 60], ['drop', 2, 120], ['drop', 3, 260], ['drop', 5, 90], ['drop', 6, 100], ...seq('drop', [7, 9], 110), ['drop', 12, 700]];
const CATCHES = [['catch', 0, 120], ...seq('catch', [2, 3, 4, 5, 6], 110), ['catch', 7, 300]];
const BITE = seq('bite', [0, 2, 3, 4, 5, 6, 7, 8], 120);
const LOWERS = seq('lower', [1, 2, 3, 4], 100);

export class Reader11 extends Queue {
    constructor(world, def) {
        super(world, { ...def, reach: C.reach });
        const s = world.scene, p = this.people[0];
        // (Behind Bumbusik, in front of the table, the chair and the umbrella's pole: the furniture nearer to us is cut out of her frames.)
        p.depth0 = s.DEPTH.decor + 0.12;
        p.sprite.setDepth(p.depth0);
        this.floorY = p.sprite.y;
        // Her chair is the map's own piece, moved with her.
        this.chair = s.worldLayer.list.find(o => String(o.frame?.name).startsWith('patio-chair') && Math.abs(o.x - (p.x - C.chair)) < 3 && Math.abs(o.y - def.y) < 3);
        this.chairX = this.chair?.x;
        this.read();
        this.set('tab', 0);
    }

    // 'read', 'shut', 'rise', 'up', 'sit' (down again and back to her tablet), 'look' (after a dash), 'drop', 'fly' (a tangerine on its way to her hands), 'eat'
    go(stage, list, then) {
        this.stage = stage;
        this.list = [...list];
        this.then = then;
        this.left = 0;
    }

    read() {
        this.go('read', [['tab', 0, C.readMs]], () => this.go('shut', SHUTS, () => this.go('rise', RISES, () =>
            this.go('up', span(1, C.stretches).flatMap(() => STRETCH), () => this.sits()))));
    }

    // Down into the chair from where she is in her rise, and back to the table.
    sits(ms = 120) {
        const at = this.clip === 'tab' && this.at > 15 ? Math.min(this.at, 28) : 20;
        this.go('sit', [...seq('tab', span(at, 20), ms), ...PULLS, ...OPENS], () => this.read());
    }

    set(clip, i) {
        const p = this.people[0], was = this.clip === clip ? this.at : -1;
        this.clip = clip;
        this.at = i;
        p.sprite.anims.stop();
        p.sprite.setFrame(p.meta.anims[clip][i]);
        this.world.people.place(p);
        const dx = clip === 'tab' ? C.slide[i] : clip === 'look' || clip === 'lookback' ? 0 : C.slide[20];
        if (this.chair) this.chair.x = this.chairX + dx;
        // (Her chair's legs on the deck, each way; the tablet laid down.)
        if (clip === 'tab' && was >= 0) {
            if ((was < 17 && i === 17) || (was > 18 && i === 18 && this.stage === 'sit')) sfx.at(p.x, p.y).scrape();
            if (this.stage === 'shut' && i === 11) sfx.at(p.x, p.y).frameDown();
        }
        const f = this.fruit && C.fruit[clip]?.[i];
        if (f) this.fruit.setPosition(p.x + f[0], p.y - f[1]);
    }

    browse(dt, time) {
        const s = this.scene, her = s.player, d = this.def, p = this.people[0];
        p.moving = 0;
        // Bumbusik ran into her: she stands as she is until Bumbusik is gone.
        if (this.struck) {
            p.blocking = true;
            if (s.gagPending || s.scareFrom || s.respawning || s.mode !== 'play' || time - this.struck < 300) return;
            this.struck = 0;
            this.read();                    // (Bumbusik gone to her checkpoint: back at her tablet by the time she is here again)
            this.step(0);
        }
        const level = s.mode === 'play' && s.route === 'inside' && Math.abs(her.y - d.y) < 60, dx = her.x - (p.x - C.middle);
        this.dash(level, dx, p);
        // A load near her or an "Excuse me!": down again; and she never gets up into Bumbusik standing there.
        const load = level && !!this.world.carry && Math.abs(dx) < C.load || time < (this.criedUntil ?? 0);
        if (load && (this.stage === 'up' || this.stage === 'rise')) this.sits(80);
        const waits = this.stage === 'read' && this.left > 0 && (load || level && Math.abs(dx) < C.stands && Math.abs(her.body.velocity.x) < 20);
        if (this.stage === 'fly') this.flies(dt);
        else if (!waits || this.left > 400) this.step(dt * 1000);
        p.blocking = (this.stage === 'rise' || this.stage === 'up' || this.stage === 'sit') && this.clip === 'tab' && this.at >= C.upFrom && !load;
        if (p.blocking) this.hold(p, time);
    }

    step(ms) {
        this.left -= ms;
        while (this.left <= 0) {
            if (!this.list.length) return this.then();
            const [clip, i, n] = this.list.shift();
            this.left += n;
            this.set(clip, i);
            this.each?.(clip, i);
        }
    }

    // Her dash past: looked at from where it goes by; at its shout, near, she drops into her chair.
    dash(level, dx, p) {
        const s = this.scene, v = s.player.body.velocity.x, way = Math.sign(v);
        if (!level || !s.isLunging() || !way) { this.seen = false; return; }
        if (this.seen) return;
        if (this.stage === 'read' && dx * way > -C.by && Math.abs(dx) < C.hears) {
            this.seen = true;
            const [clip, up] = way > 0 ? ['look', [2, 3, 4]] : ['lookback', [1, 2, 3, 4]];
            this.go('look', [...seq(clip, up, 80), [clip, 5, 1100], ...seq(clip, [...up].reverse(), 90)], () => this.read());
        } else if ((this.stage === 'up' || this.stage === 'rise' || this.stage === 'sit') && this.clip === 'tab' && this.at >= C.upFrom && dx * way < 8 && Math.abs(dx) < C.hears) {
            this.seen = true;
            sfx.at(p.x, p.y).oh();
            // (Only half up yet, or half down: down into it from there, quickly.)
            if (this.at < 24) this.sits(60);
            else this.go('drop', DROPS, () => this.go('sit', [...PULLS, ...OPENS], () => this.read()));
        }
    }

    // (Through her in the dash: `dash` has it already.)
    dashed() {}

    heard() {
        if (this.world.carry) super.heard();
    }

    bump(p) {
        const hit = super.bump(p);
        if (hit) this.struck = this.scene.time.now;
        return hit;
    }

    // What Bumbusik meets of her is her body, a little forward of her picture's middle.
    hold(p, time) {
        const x = p.x;
        p.x = x - C.middle;
        super.hold(p, time);
        p.x = x;
    }

    // A tangerine in the air at her stretching: up into her raised hands. Reading, or along the floor, she takes no notice.
    offered(t) {
        const s = this.scene, d = this.def, p = this.people[0];
        if (this.gone || !p.on || this.struck || this.stage !== 'up' || t.resting || t.route !== 'inside' || t.img.y > d.y - C.catchLow) return false;
        if (!s.loose.near(t, p.x - C.middle, d.y - 52, 30, 54, 'inside')) return false;
        const img = this.fruit = s.loose.claim(t);
        img.setOrigin(0.5).setFlipX(false).setDepth(p.sprite.depth - 0.001);
        p.eatImg = img;
        this.from = { x: img.x, y: img.y, t: 0 };
        this.stage = 'fly';
        this.set('tab', 29);
        return true;
    }

    flies(dt) {
        const p = this.people[0], f = this.from, [hx, hy] = C.fruit.catch[0], u = Math.min(1, (f.t += dt * 1000) / C.flyMs), x1 = p.x + hx, y1 = p.y - hy;
        this.fruit.setPosition(f.x + (x1 - f.x) * u, f.y + (y1 - f.y) * u - 4 * C.arc * u * (1 - u));
        if (u < 1) return;
        sfx.at(p.x, p.y).take();
        p.eating = true;
        let bites = 0;
        this.each = (clip, i) => {
            if (clip === 'bite' && i === 4) sfx.at(p.x, p.y).munch();
            if (clip !== 'bite' || i !== 6) return;
            bites += 1;
            if (FRUIT[bites]) this.fruit.setTexture(FRUIT[bites]);
            else this.drops();
        };
        this.go('eat', [...CATCHES, ...span(1, 3).flatMap(k => [...BITE, ['bite', 0, k < 3 ? 320 : 200]]), ...LOWERS], () => {
            this.each = null;
            p.eating = false;
            this.go('sit', [...PULLS, ...OPENS], () => this.read());
        });
    }

    // The last of it eaten.
    drops() {
        this.people[0].eatImg = null;
        this.fruit?.destroy();
        this.fruit = null;
    }

    // (For the tests.)
    state() {
        const p = this.people[0];
        return { x: p.x, stage: this.stage, clip: this.clip, at: this.at, blocking: !!p.blocking, chair: this.chair ? this.chair.x - this.chairX : null,
                 fruit: this.fruit ? [this.fruit.x, this.fruit.y, this.fruit.texture.key] : null, eating: !!p.eating, struck: !!this.struck, frame: Number(p.sprite.frame.name) };
    }
}
