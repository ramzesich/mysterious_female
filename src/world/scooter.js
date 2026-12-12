// Deck 9's holiday granny on her red mobility scooter in the atrium's gallery (part 11's row 73, the user, 2026-12-12: OH, OS;
// a straw hat, a floral blouse, a wicker basket on the front). A `QUEUES` line of one (tools/population.py `haz_scooter_9`,
// `pair`): to and fro over 83 to 89.5 m, clear of the glass lifts, a pause at each end and flipped round (no turning clip: the
// user, "The turn doesn't look good. Drop it. Make her turn without that animation"). Run into, she bounces her (10f); a hop
// clears her; with a load, or at "Excuse me!", she stops and lets her by. Her dash (OK): she brakes with a jolt, rocks
// forward over the handlebar, pats her hat down and sits back (`brake`, set from one clock), then drives on. A tangerine
// (OP): she stops and eats it sitting on her scooter (the line's own). Her pictures: assets/source/people/scooter-raw/.

import { Queue } from './hazards.js';
import { SCOOTER as C, CRY } from '../config.js';
import { sfx } from '../sfx.js';

export class Scooter extends Queue {
    // Her cry: only "Excuse me!" with a load stops her; her D with her hands free is her dash, and the answer to it is
    // `dashed` (the cry and the dash are one action).
    heard() {
        if (!this.world.carry || !this.world.hears(this.people[0].x, this.def.y)) return;
        this.criedUntil = this.scene.time.now + CRY.startleMs;
    }

    // In her dash she is through her: the brake (once a dash: not again until it is over).
    dashed(p, time) {
        if (p.brakedAt !== undefined || p.eating || time < (p.brakeAgain ?? 0)) return;
        p.brakedAt = time;
        sfx.at(p.x, this.def.y).oh();
    }

    // The brake's frame now, or -1 once it is over.
    brakeFrame(p, time) {
        if (p.brakedAt === undefined) return -1;
        const A = p.meta.anims.brake, i = Math.floor((time - p.brakedAt) * C.brakeFps / 1000);
        if (i < A.length) return A[i];
        delete p.brakedAt;
        p.brakeAgain = time + C.againMs;
        return -1;
    }

    // While she brakes the line holds still (`busy`), and her frame is set after the line has placed her.
    busy(p, time) {
        return p.brakedAt !== undefined || super.busy(p, time);
    }

    update(dt, time) {
        super.update(dt, time);
        const p = this.people[0];
        if (!p || p.eating) return;
        const f = this.brakeFrame(p, time);
        if (f < 0) return;
        p.sprite.anims.stop();
        p.sprite.setFrame(f);
        p.moving = 0;
        this.world.people.place(p);
        p.blocking = false;
    }

    // (For the tests.)
    state() {
        const p = this.people[0];
        return { x: p.x, dir: p.dir, blocking: !!p.blocking, braking: p.brakedAt !== undefined, aside: !!p.aside,
                 eating: !!p.eating, frame: p.sprite.frame.name };
    }
}
