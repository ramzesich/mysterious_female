// The sofa stuck on the midship stairs, deck 10 up to the pool deck (the user, 2026-12-13, 10X to 10AD): what keeps her from
// region 6 until she has come to it the long way (`BLOCKS` in tools/ship_layout.py, `sofa`; it was a table of towel animals
// with a rope). No rope and no sign: she sees why. A newcomer heaves it up from below, the sofa gives a little and slides
// back; the old hand, sitting over it, scratches his head, then points the other way, the newcomer wiping his forehead and
// listening; round again, all of it one clock (`SOFA` in src/config.js). Gone once the block is lifted. They are up on the
// stairs, out of her reach: no dash, no tangerine (the user). Drawn just behind where she is on a flight (`playerBehind`:
// she comes up out of the floor in front of them, the user, 2026-12-17), the glass railing in front of them all (`balustrade`). The pictures: tools/build_sofa.py.

import { SOFA as C } from '../config.js';
import { sfx } from '../sfx.js';

export class StuckSofa {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH.playerBehind - 0.05;
        this.world = world;
        this.scene = s;
        this.def = def;                 // { x, y: the stairs' foot on its floor; block }
        const m = this.meta = s.cache.json.get('sofa-meta');
        const pic = ([x, y], clip, over) => s.add.image(x, y, 'sofa', m.anims[clip][0]).setOrigin(0).setDepth(D + over);
        // (The old hand behind the sofa, his pointing hand over it, the newcomer in front of it.)
        this.old = pic(m.at.old, 'raise', 0.01);
        this.sofa = pic(m.at.sofa, 'sofa', 0.02);
        this.arm = pic(m.at.old, 'arm', 0.03).setVisible(false);
        this.young = pic(m.at.young, 'heave', 0.04);
        this.items = [this.old, this.sofa, this.arm, this.young];
        world.add(this.items);
        // (A slight wash, as the background's: the user, 2026-12-13.)
        for (const o of this.items) o.hlLevel = { x: def.x, y: def.y, route: 'inside', washOwn: C.wash };
        this.beat = -1;         // (not `heard`: a mover's method, her cry)
    }

    get on() { return !this.scene.progress.blockLifted(this.def.block); }

    // The newcomer's clip and frame at a moment of the round, and the old hand's.
    youngAt(t) {
        const heaves = C.heaves * 8 * C.heaveMs, wiped = heaves + 12 * C.wipeMs;
        if (t < heaves) return ['heave', Math.floor(t / C.heaveMs) % 8];
        if (t < wiped) return ['wipe', Math.floor((t - heaves) / C.wipeMs)];
        if (t < C.bendAt) return ['wipe', 12];
        return t < C.bendAt + 4 * C.wipeMs ? ['wipe', 13 + Math.floor((t - C.bendAt) / C.wipeMs)] : ['heave', 0];
    }

    oldAt(t) {
        const up = C.raiseAt + 6 * C.raiseMs, down = C.lowerAt + 6 * C.raiseMs;
        if (t < C.raiseAt) return ['raise', 0];
        if (t < up) return ['raise', 1 + Math.floor((t - C.raiseAt) / C.raiseMs)];
        if (t < C.lowerAt) return ['scratch', Math.floor((t - up) / C.scratchMs) % 8];
        if (t < down) return ['raise', 6 - Math.floor((t - C.lowerAt) / C.raiseMs)];
        return t >= C.pointAt && t < C.pointAt + 17 * C.pointMs ? ['point', Math.floor((t - C.pointAt) / C.pointMs)] : ['raise', 0];
    }

    update(dt, time) {
        const on = this.on, s = this.scene, A = this.meta.anims;
        if (on !== this.sofa.visible) for (const i of this.items) i.setVisible(on);
        if (!on) return;
        for (const o of this.items) s.highlight?.restPicture(o, 1, this.def.x, this.def.y);
        const t = this.t = time % C.round;
        const [yc, yk] = this.youngAt(t), [oc, ok] = this.oldAt(t);
        this.young.setFrame(A[yc][yk]);
        this.old.setFrame(A[oc][Math.min(ok, A[oc].length - 1)]);
        this.arm.setVisible(oc === 'point');
        if (oc === 'point') this.arm.setFrame(A.arm[ok]);
        // (The sofa up the stairs with the heave and back.)
        const [dx, dy] = yc === 'heave' && t < C.heaves * 8 * C.heaveMs ? C.rock[yk] ?? [0, 0] : [0, 0];
        this.sofa.setPosition(this.meta.at.sofa[0] + dx, this.meta.at.sofa[1] + dy);
        this.pose = { young: yc, old: oc, rock: -dy };
        // Its creak as it gives, its thump as it is back.
        const step = t < C.heaves * 8 * C.heaveMs ? Math.floor(t / C.heaveMs) : -1;
        if (step === this.beat) return;
        this.beat = step;
        if (step < 0 || Math.abs(s.player.x - this.def.x) > C.near) return;
        if (step % 8 === 2) sfx.at(this.def.x + 60, this.def.y).sofaCreak();
        if (step % 8 === 6) sfx.at(this.def.x + 60, this.def.y).sofaThump();
    }

    // (For the playtests.)
    state() { return { on: this.sofa.visible, t: this.t, ...this.pose }; }
}
