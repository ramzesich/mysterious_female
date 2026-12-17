// The tai chi class on deck 12's sun deck (part 11's deck 12, 55; the user, 2026-12-17: "Teacher and two pupils", 12AB to 12AD). One clock for the three:
// at the rail, their backs to us, the arms sinking and rising (`TAICHI.rail` s), out of her way and washed; they turn and step into her lane together
// (`step` s), hold the pose (`hold` s), and step back as they came. In her lane they are passengers as any (10f; a hop clears each). In full colour from the
// first moment of the step (the tell), in her way from `solidFrom` s into it to `freeFrom` s into the way back; never all at once on top of her: whoever
// turns round onto the spot she is on lets her by first. Her dash goes through them and only the man notices ("Only the man wobbles"): on one leg,
// arms going round, the class holding its pose until he is back in it. A tangerine bounces off whoever is in her way
// ("They don't want it"), and flies by the rest. With the cake they carry
// on as ever (the user's A); "Excuse me!" lets her by. A `QUEUES` line (tools/population.py `haz_taichi_12`, `taichi`); their pictures:
// assets/source/people/taichi-raw/.

import { Queue } from './hazards.js';
import { TAICHI as C, CRY, PLAYER } from '../config.js';
import { sfx } from '../sfx.js';

export class TaiChi extends Queue {
    constructor(world, def) {
        super(world, def);
        this.t = 0;                     // s into the round, from the rail on
        this.man = this.people.find(p => p.who === 'taichi_man');
        for (const p of this.people) this.show(p, 'arms', 0);
    }

    show(p, clip, i) {
        p.dir = -1;
        p.moving = 0;
        p.sprite.anims.stop();
        p.sprite.setFrame(p.meta.anims[clip][i]);
        this.world.people.place(p);
    }

    get stage() {
        return this.t < C.rail ? 'rail' : this.t < C.rail + C.step ? 'in' : this.t < C.rail + C.step + C.hold ? 'hold' : 'out';
    }

    standing(dt, time) {
        const s = this.scene, her = s.player, d = this.def, round = C.rail + 2 * C.step + C.hold, holdEnd = C.rail + C.step + C.hold;
        if (this.wobble !== undefined && this.stage === 'hold') this.wobble += dt;
        if (this.wobble > C.wobble) this.wobble = undefined;
        // (They stay in the pose while the man finds his balance, and while whoever has just bounced off one of them is down.)
        const down = time < (this.bouncedAt ?? 0) && s.mode !== 'play';
        const stay = this.stage === 'hold' && (this.wobble !== undefined || down);
        this.t = stay ? Math.min(this.t + dt, holdEnd - 0.001) : (this.t + dt) % round;
        this.breath = this.stage === 'hold' ? (this.breath ?? 0) + dt : 0;
        const stage = this.stage, at = this.t - { rail: 0, in: C.rail, hold: C.rail + C.step, out: holdEnd }[stage];
        const solid = stage === 'hold' || (stage === 'in' && at >= C.solidFrom) || (stage === 'out' && at < C.freeFrom);
        const reach = PLAYER.bodyWidth / 2 + C.reach + 2, level = Math.abs(her.y - d.y) < 60;
        const onFloor = her.body.blocked.down || her.body.touching.down;
        for (const p of this.people) {
            const A = p.meta.anims, n = A.step.length;
            if (stage === 'rail') this.show(p, 'arms', Math.min(A.arms.length - 1, Math.floor(at / C.rail * A.arms.length)));
            else if (stage === 'in') this.show(p, 'step', Math.min(n - 1, Math.floor(at / C.step * n)));
            else if (stage === 'out') this.show(p, 'step', n - 1 - Math.min(n - 1, Math.floor(at / C.step * n)));
            else if (p === this.man && this.wobble !== undefined) this.show(p, 'wobble', Math.min(A.wobble.length - 1, Math.floor(this.wobble / C.wobble * A.wobble.length)));
            else this.show(p, 'hold', Math.floor(this.breath / C.breath * (A.hold.length - 1)) % (A.hold.length - 1));
            // (Their colours come back as they begin to step, before they are in her way.)
            p.washBy = stage === 'in' ? 0 : undefined;
            if (!solid) p.lets = level && Math.abs(her.x - p.x) < reach;
            else if (p.lets && !(level && Math.abs(her.x - p.x) < reach)) p.lets = false;
            p.blocking = solid && !p.lets && time >= (this.criedUntil ?? 0);
            // (Run into on the floor, at their stretched-out foot, or she sat down on it; over them or past them only their body counts.)
            d.reach = onFloor && her.body.velocity.x * (p.x - her.x) > 0 ? C.reach : C.body;
            if (p.blocking) this.hold(p, time);
        }
    }

    // Her dash through them: the man alone loses his balance (in the middle of the step, once he is in the pose).
    dashed(p) {
        if (p !== this.man || this.wobble !== undefined || this.stage === 'out') return;
        this.wobble = 0;
        sfx.at(p.x, this.def.y).oh();
    }

    // "Excuse me!" with a load: she is let by a while. Her cry alone they do not hear.
    heard() {
        if (!this.world.carry || !this.people.some(p => this.world.hears(p.x, this.def.y))) return;
        this.criedUntil = this.scene.time.now + CRY.startleMs;
    }

    // A tangerine thrown at one of them in her way: it bounces off, either way. One she could walk by it flies by too (the user: "the tangerine only bumps
    // off them when they are not passable, otherwise it is not affected").
    offered(t) {
        const s = this.scene, d = this.def, time = s.time.now, b = t.img.body;
        if (this.gone || t.resting || !b || t.route !== 'inside' || time < (t.bouncedUntil ?? 0)) return false;
        const p = this.people.find(q => q.on && q.blocking && s.loose.near(t, q.x, d.y - 29, 12, 31, 'inside'));
        if (!p) return false;
        const way = Math.sign(t.img.x - p.x) || -Math.sign(b.velocity.x) || 1;
        b.setVelocity(way * Math.max(C.offV[0], Math.abs(b.velocity.x) * 0.4), -C.offV[1]);
        t.bouncedUntil = time + 350;
        sfx.at(t.img.x, d.y).plop();
        return false;
    }

    state() {
        return { stage: this.stage, t: this.t, wobble: this.wobble ?? null, x: this.people.map(p => p.x), blocking: this.people.map(p => !!p.blocking), frames: this.people.map(p => p.sprite.frame.name) };
    }
}
