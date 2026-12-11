// Deck 9 aft's kid in a towel cape "on patrol" (part 11's row 63, the user, 2026-12-11: the ship's white towel knotted at his
// neck as a cape, goggles pushed up, about 7; "Spins, hero pose" at her dash; a tangerine eaten). A `QUEUES` line of one
// (tools/population.py `haz_capekid_9`, `capekid`): between his two doors at 235.6 and 239.6 m, at each his ear to it with his
// back to us (`listen`, out of her way: she passes in front); walking, in her way he only holds her (people-rules D.16: a kid
// not running), and a hop clears him; with a load he turns to his door and lets her by. Her dash: he is spun round by it,
// his towel flaring, and lands facing us in a hero pose, fists on hips (`spin`, set from one clock, its last frame held),
// then on with his patrol. His pictures: assets/source/people/capekid-raw/.

import { Queue } from './hazards.js';
import { CAPEKID as C, CRY } from '../config.js';
import { sfx } from '../sfx.js';

export class CapeKid extends Queue {
    // Her cry: only "Excuse me!" with a load turns him to his door; her D with her hands free is her dash, and his answer to
    // it is `dashed` (the cry and the dash are one action).
    heard() {
        if (!this.world.carry || !this.world.hears(this.people[0].x, this.def.y)) return;
        this.criedUntil = this.scene.time.now + CRY.startleMs;
    }

    // In her dash she is through him: spun round, then his hero pose (once a dash: not again until it is over).
    dashed(p, time) {
        if (p.spunAt !== undefined || p.eating || time < (p.spinAgain ?? 0)) return;
        p.spunAt = time;
        p.giggled = false;
        sfx.at(p.x, this.def.y).whoosh();
    }

    // The spin while it lasts, then what the line holds him for (eating).
    busy(p, time) {
        if (p.spunAt !== undefined) {
            const A = p.meta.anims.spin, i = Math.floor((time - p.spunAt) * C.spinFps / 1000);
            if (i < A.length + Math.round(C.holdMs * C.spinFps / 1000)) {
                if (i >= C.giggleAt && !p.giggled) {
                    p.giggled = true;
                    sfx.at(p.x, this.def.y).giggle();
                }
                p.sprite.anims.stop();
                p.sprite.setFrame(A[Math.min(i, A.length - 1)]);
                p.moving = 0;
                this.world.people.place(p);
                p.blocking = false;
                return true;
            }
            delete p.spunAt;
            p.spinAgain = time + C.againMs;
        }
        return super.busy(p, time);
    }

    // (For the tests.)
    state() {
        const p = this.people[0];
        return { x: p.x, dir: p.dir, blocking: !!p.blocking, spinning: p.spunAt !== undefined, listening: !!p.lookUntil,
                 aside: !!p.aside, eating: !!p.eating, frame: p.sprite.frame.name };
    }
}
