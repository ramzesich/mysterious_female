// Los Lobos' bartender and his blender (deck 12; the user, 2026-12-18: 12AT, "A blender with no lid"). Behind his counter he flips a bottle over his head and
// catches it. As Bumbusik comes he proudly presses the blender's button: it judders (the tell), and, having no lid, bursts up to the lamps and comes down on both
// sides of the bar, over her and over him. He looks, all green, ducks under the counter with it, comes up clean with it full, and flips his bottle on.
// Caught under it (50): green from her head to her waist, she stops, looks at her hands; her checkpoint. Like the flares it answers her coming: the button is
// pressed so that the drink comes down as she is there, with a lull after; standing near, she sees it burst now and then. Her cry near him startles him: the
// bottle hops out of his hand and he hugs it. A tangerine thrown to him he squeezes into a glass, which stays on the counter; with one standing there he wants
// no other. Nobody to bump into: the counter is between them. His pictures: tools/build_blender.py. `BLENDER` in the config.

import { BLENDER as C, GAGS, PLAYER } from '../config.js';
import { sfx } from '../sfx.js';
import { runFrame } from './movers.js';

const sum = L => L.reduce((a, b) => a + b, 0);

export class Blender {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH, M = this.meta = s.cache.json.get('blender');
        this.world = world;
        this.scene = s;
        this.def = def;                 // { x (the room's left edge: his canvas' column 0 is `C.dx` on), y (the floor), pinata }
        this.left = def.x + C.dx;
        this.top = def.y - M.floor;
        this.him = s.add.sprite(this.left + M.x0, this.top, 'blender-him', M.him.toss[0]).setOrigin(0).setDepth(D.decor + 0.01);
        this.glass = s.add.image(this.left + M.glass[0], this.top + M.glass[1], 'blender-glass').setOrigin(0).setDepth(D.decor + 0.011).setVisible(false);
        this.juice = s.add.sprite(this.left, this.top, 'blender-juice', 0).setOrigin(0).setDepth(D.player + 0.05).setVisible(false);
        world.add([this.him, this.glass, this.juice]);
        this.mode = 'toss';             // 'toss', 'round' (the blender), 'fumble', 'serve' (a tangerine)
        this.t = 0;                     // ms into it
        this.next = 0;
        this.coolUntil = 0;
        this.hitAt = -1e9;
        this.wetMs = [...Array(C.burst).fill(C.burstMs), ...Array(M.him.wet.length - 2 - C.burst).fill(C.fallMs)];      // (from its frame 2 on)
        this.stages = [['press', M.him.press.length * C.pressMs], ['judder', C.judderMs], ['wet', sum(this.wetMs)], ['green', C.greenMs], ['reach', C.reachMs],
            ['sink', C.sinkMs], ['under', C.underMs], ['rise', C.sinkMs], ['back', M.him.press.length * C.pressMs]];
        // From the button to the drink at her head's height.
        this.meetMs = this.stages[0][1] + C.judderMs + sum(this.wetMs.slice(0, C.hit[0] - 2));
        this.roundMs = sum(this.stages.map(a => a[1]));
    }

    here() {
        const s = this.scene, her = s.player, d = this.def;
        return s.route === 'inside' && Math.abs(her.x - d.x - 144) < 520 && her.y <= d.y + 4 && her.y > d.y - 140;
    }

    go(mode, t = 0) {
        this.mode = mode;
        this.t = t;
        this.done = new Set();
    }

    // Once in this round, as its clock passes it.
    once(key, f) {
        if (this.done.has(key)) return;
        this.done.add(key);
        f();
    }

    show(clip, i, down = 0) {
        const A = this.meta.him[clip], [w, h] = this.meta.cell;
        this.him.setFrame(A[Math.max(0, Math.min(A.length - 1, Math.floor(i)))]);
        this.him.setCrop(0, 0, w, Math.max(0, h - down)).setY(this.top + down).setVisible(down < h);
    }

    rest() {
        this.go('toss');
        this.juice.setVisible(false);
        this.fruit?.img.destroy();
        this.fruit = null;
        this.show('toss', 0);
    }

    update(dt, time) {
        const s = this.scene;
        if (!this.here()) {
            if (!this.away) this.rest();
            this.away = true;
            if (Math.abs(s.player.x - this.left) > 700 || Math.abs(s.player.y - this.def.y) > 200) this.glass.setVisible(false);
            return;
        }
        if (this.away !== false) {
            this.away = false;
            this.next = Math.max(this.next, time + C.periodMs);
        }
        const ms = dt * 1000;
        this.t += ms;
        this[this.mode](ms, time);
    }

    // His bottle up and caught, a rest, and again. The button is pressed only with the bottle in his hand: in the air it is caught first, quicker.
    toss(ms, time) {
        const n = this.meta.him.toss.length, i = Math.floor(this.t / C.tossMs), air = i >= C.air[0] && i <= C.air[1];
        const want = this.startled ? 'fumble' : this.wanted(time, air ? (C.air[1] + 1) * C.tossMs - this.t : 0);
        if (want && air) this.t += ms;
        else if (want) {
            this.startled = false;
            this.go(want);
            return this[want](0, time);
        }
        // (With her on her way no new toss: she comes to him with it in his hand.)
        if (this.t > n * C.tossMs + C.restMs) this.t = this.soon() ? n * C.tossMs : 0;
        this.show('toss', i >= n ? 0 : i);
    }

    // How long until she is under the drink, ms, if she is running at it; the pinata on her way takes her longer (crawled under).
    eta() {
        const s = this.scene, her = s.player, v = her.body?.velocity.x ?? 0, x = this.def.x + C.mid, way = Math.sign(x - her.x);
        if (s.mode !== 'play' || s.holding || Math.abs(v) < 20 || Math.sign(v) !== way) return null;
        const hung = this.world.breakables?.some(b => b.id === this.def.pinata && !b.done);
        return Math.abs(x - her.x) / Math.max(Math.abs(v), PLAYER.runSpeed) * 1000 + (way < 0 && hung && her.x > this.def.x + C.pinata ? C.crawlMs : 0);
    }

    soon() {
        const e = this.eta();
        return e !== null && e < this.meetMs + 1400;
    }

    wanted(time, late) {
        const s = this.scene;
        if (time < this.coolUntil || s.mode !== 'play' || s.holding) return null;
        const e = this.eta();
        if (e !== null) return e <= this.meetMs + late / 2 && e >= this.meetMs * C.nearK ? 'round' : null;
        // (With her standing by, now and then: only once she is in the room, or she would come in on him wiping up.)
        const x = s.player.x - this.def.x;
        if (x < C.room[0] || x > C.room[1]) this.next = Math.max(this.next, time + C.firstMs);
        return time >= this.next && Math.abs(s.player.body.velocity.x) < 20 ? 'round' : null;
    }

    round(ms, time) {
        let t = this.t, k = 0;
        while (k < this.stages.length && t >= this.stages[k][1]) t -= this.stages[k++][1];
        if (k >= this.stages.length) {
            this.coolUntil = time + C.coolMs;
            this.next = time + C.periodMs;
            return this.rest();
        }
        const [stage, len] = this.stages[k], u = t / len, M = this.meta, y = this.def.y, x = this.left + C.jug;
        this.stage = stage;
        this.juice.setVisible(false);
        if (stage === 'press') this.show('press', t / C.pressMs);
        else if (stage === 'judder') {
            this.once('motor', () => sfx.at(x, y - 50).blenderRun((C.judderMs + C.burst * C.burstMs) / 1000));
            this.show('judder', Math.floor(t / C.shakeMs) % 4);
        } else if (stage === 'wet') {
            let i = 2;
            for (const a of this.wetMs) { if (t < a) break; t -= a; i++; }
            this.once('burst', () => sfx.at(x, y - 60).blenderBurst());
            if (i >= C.splat[0]) this.once('floor', () => sfx.at(x, y).splat());
            if (i >= C.splat[1]) this.once('head', () => sfx.at(this.left + 50, y - 60).splat());
            this.show('wet', i);
            this.juice.setFrame(M.juice.wet[Math.min(i, M.juice.wet.length - 1)]).setVisible(true);
            if (i >= C.hit[0] && i <= C.hit[1]) this.meets(time);
        } else if (stage === 'green') this.show('wet', M.him.wet.length - 1);
        else if (stage === 'reach') this.show('wet', M.him.wet.length - 2);
        else if (stage === 'sink' || stage === 'under') {
            const down = stage === 'sink' ? Math.round(u * C.down) : 99;
            this.show('wet', M.him.wet.length - 2, down);
            // (The glass with it.)
            if (this.glass.visible) {
                this.glass.setCrop(0, 0, 7, Math.max(0, 9 - down)).setY(this.top + M.glass[1] + down);
                if (down >= 9) this.glass.setVisible(false);
            }
        } else if (stage === 'rise') {
            this.show('press', 99, Math.round((1 - u) * C.down));
            if (u > 0.8) this.once('set', () => sfx.at(x, y - 42).blenderDown());
        } else this.show('press', M.him.press.length - 1 - t / C.pressMs);
    }

    // The drink coming down over her: the whole of the floor in front of the bar.
    meets(time) {
        const s = this.scene, b = s.player.body, d = this.def;
        if (!b || s.mode !== 'play' || s.holding || time - this.hitAt < 1500) return;
        if (runFrame(s.player) % 2 === 0) return;       // (her clips start from her stride's odd frames: the next frame)
        if (b.right < d.x + C.zone[0] || b.left > d.x + C.zone[1] || Math.abs(s.player.y - d.y) > 60) return;
        this.hitAt = time;
        if (this.world.carry) this.world.carryBox.spill(s.player.x, false, 'blender');
        else s.scareContact(s.player.x - (s.player.flipX ? -8 : 8), 'blender', { ride: this.ride() });
    }

    // 50, the ship scene's `thingGag`: caught in her stride or standing, she stops, green to her waist, looks at her hands.
    ride() {
        const s = this.scene, p = s.player, g = GAGS.blender, M = this.meta, hit = runFrame(p), y = this.def.y;
        return {
            play: (done) => {
                const n = runFrame(p) >= 0 ? runFrame(p) : hit, dir = p.flipX ? -1 : 1, run = n % 2 === 1;
                const A = [...M.her[run ? `run${n}` : 'stand'].map(f => [f, g.frameMs]), ...M.her.drip.map(f => [f, g.dripMs])];
                const pic = this.pic = s.add.sprite(p.x + (run ? dir * (M.herX - M.herRun) : 0), y + PLAYER.sink, 'blender-her', A[0][0])
                    .setOrigin(0.5, M.herFloor / 96).setFlipX(dir < 0).setDepth(p.depth);
                this.world.add([pic]);
                const x0 = pic.x, end = s.stopShort(p.x, x0 + dir * PLAYER.runSpeed * g.slideMs / 2000, y, 16);
                let t = 0, over = false;
                s.script = (dt) => {
                    t += dt * 1000;
                    if (run) {
                        const u = Math.min(1, t / g.slideMs), x = x0 + dir * PLAYER.runSpeed * g.slideMs / 1000 * (u - u * u / 2);
                        pic.x = dir > 0 ? Math.min(x, Math.max(end, x0)) : Math.max(x, Math.min(end, x0));
                    }
                    let a = t, i = 0;
                    while (i < A.length - 1 && a >= A[i][1]) a -= A[i++][1];
                    pic.setFrame(A[i][0]);
                    p.x = pic.x;
                    if (!over && i === A.length - 1 && a >= A[i][1]) {
                        over = true;
                        done();
                    }
                };
            },
            show: () => {
                this.pic?.destroy();
                this.pic = null;
            },
        };
    }

    // Her cry near him: the bottle hops out of his hand.
    heard() {
        if (this.away !== false || this.mode !== 'toss' || !this.world.hears(this.left + 50, this.def.y, 'inside', C.hears)) return;
        this.startled = true;
    }

    fumble() {
        let t = this.t, i = 0;
        while (i < C.fumble.length && t >= C.fumble[i]) t -= C.fumble[i++];
        if (i >= C.fumble.length) return this.rest();
        this.once('slip', () => sfx.at(this.left + 40, this.def.y - 60).oh());
        this.show('fumble', i);
    }

    // A tangerine thrown to him over the counter.
    offered(t) {
        const s = this.scene, b = t.img.body;
        if (this.away !== false || this.mode !== 'toss' || this.startled || this.glass.visible || t.resting || !b || t.route !== 'inside') return false;
        const high = this.def.y - t.img.y;
        if (Math.abs(t.img.x - this.left - 54) > C.catch[0] || high < C.catch[1] || high > C.catch[2]) return false;
        // (With the bottle in the air his eyes are on it: a moment later.)
        const i = Math.floor(this.t / C.tossMs);
        if (i >= C.air[0] && i <= C.air[1] - 2) return false;
        const img = s.loose.claim(t);
        this.fruit = { img, x: img.x, y: img.y };
        img.setDepth(this.him.depth + 0.002);
        this.go('serve');
        this.next = Math.max(this.next, s.time.now + 6000);
        return true;
    }

    // His hand up as it comes, caught, squeezed into a glass, a friendly nod; the glass stays.
    serve() {
        const M = this.meta, f = this.fruit, n = M.him.squeeze.length;
        let t = this.t;
        if (t < C.catchMs) {
            const u = t / C.catchMs, x = this.left + C.palm[0], y = this.top + C.palm[1];
            f.img.setPosition(f.x + (x - f.x) * u, f.y + (y - f.y) * u - C.arc * 4 * u * (1 - u));
            return this.show('hold', u * 4);
        }
        this.once('caught', () => {
            f.img.destroy();
            this.fruit = null;
            sfx.at(this.left + 66, this.def.y - 60).take();
        });
        if ((t -= C.catchMs) < C.lookMs) return this.show('hold', 4);
        if ((t -= C.lookMs) < n * C.squeezeMs + C.fullMs) {
            if (t > 4 * C.squeezeMs) this.once('juice', () => sfx.at(this.left + 57, this.def.y - 46).juice());
            return this.show('squeeze', t / C.squeezeMs);
        }
        t -= n * C.squeezeMs + C.fullMs;
        if (t < C.squeezeMs) return this.show('nod', 1);
        if ((t -= C.squeezeMs) < C.nodMs) return this.show('nod', 2 + Math.floor(t / C.nodStepMs) % 2);
        if (t - C.nodMs < C.squeezeMs) return this.show('nod', 5);
        this.glass.setCrop().setY(this.top + M.glass[1]).setVisible(true);
        this.rest();
    }

    state() {
        return { mode: this.mode, stage: this.mode === 'round' ? this.stage : null, t: Math.round(this.t), frame: +this.him.frame.name, shown: this.him.visible, juice: this.juice.visible, glass: this.glass.visible,
            away: this.away !== false, gag: !!this.pic };
    }
}
