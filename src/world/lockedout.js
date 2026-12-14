// The guest locked out on his own balcony (deck 10 aft, 236 m; the Refinement session, the user, 2026-12-14: 10BD, 10BG; every
// picture and clip approved). Out there he goes round and round, whatever she does: he turns to her and waves, takes hold of the
// door's handle and heaves at it, steps to its window and knocks, listens, knocks, heaves once more and lets go; a padlock in his
// cloud. Her dash does nothing to him; a tangerine bounces off him. From inside his cabin he is seen through the door's window,
// knocking and calling. Let in (`guest`, the story's `guestIn` in outside.js), his door stands open on both sides. His frames are
// set from one clock; his place is 23 px aft of the handle, where the clips made at the door have it.
// Pictures: assets/source/people/balcony_guest-raw/ (README.md, setup.py), the door assets/source/balconies/tries/clean_shut.py.

import { LOCKEDOUT as C } from '../config.js';
import { sfx } from '../sfx.js';

// His round: [clip, its frames]. (`wave` is his older clip, its own place: `C.waveDx`.)
const run = n => [...Array(n).keys()];
const ROUND = [
    ['wave', [0, ...run(9), 0, 0]],
    ['grip', [0, ...run(7)]],
    ['tug', [...run(8), ...run(8)]],
    ['turn', run(7)],
    ['rap', [...run(8), 0, 0, 0, ...run(8), 0, 0]],
    ['turn', run(7).reverse()],
    ['tug', run(8)],
    ['grip', [6, 5, 4, 3, 0]],
].flatMap(([clip, frames], part) => frames.map((f, i) => ({ clip, f, part, i })));
// (What is heard: the handle at the start of each heave, his knuckles as the fist comes to the glass, his call as he waves.)
const SOUNDS = { tug: { 0: 'rattle' }, rap: { 2: 'knock', 5: 'knock', 7: 'knock' } };

export class LockedOut {
    constructor(world, person) {
        this.world = world;
        this.scene = world.scene;
        this.p = person;
        this.def = { id: person.id, route: person.route, y: person.y };
        person.owned = true;
        person.state = 'acting';
        person.sprite.anims.stop();
        person.x = this.x = world.rooms.guest10 ? world.rooms.guest10.doors.find(d => d.kind === 'balcony').outX - 1 : person.x;
        this.heads = this.scene.cache.json.get('guest-data').heads;
        this.t = 0;
        this.at = -1;
        const s = this.scene, D = s.DEPTH, r = world.rooms.guest10;
        // (Behind the room's picture, whose doorway is clear, over the live view: the door's window frames him.)
        this.face = r && s.add.image(r.def.x0 + C.window[0], r.floor - C.window[1], 'guest-inside', 0).setOrigin(0)
            .setDepth(D.exterior + 0.117).setVisible(false);
        if (this.face) world.add([this.face]);
    }

    update(dt, time) {
        const s = this.scene, p = this.p, her = s.player, room = this.world.rooms.guest10, letIn = this.world.progress.has('guest');
        // (Let in: the shut door's picture is off for good, the room's own has the doorway open.)
        if (letIn && room?.front) {
            room.front.destroy();
            room.front = null;
        }
        const inside = !letIn && room?.room.visible;
        this.face?.setVisible(!!inside);
        if (inside) {
            this.face.setAlpha(room.room.alpha);
            const n = Math.floor(time / C.frameMs) % (8 + C.rest), f = n < 8 ? n : 0;
            if (f !== this.shown) {
                this.shown = f;
                this.face.setFrame(f);
                // (Heard in the cabin as its own: his knuckles on its door.)
                if (s.route === 'guest10' && [1, 4, 7].includes(f)) {
                    sfx.speaker(null);
                    sfx.at(this.face.x, room.floor - 40).knock();
                }
            }
        }
        if (!p.on || Math.abs(her.x - p.x) > 900) return;
        this.t += dt * 1000;
        const n = Math.floor(this.t / C.frameMs) % ROUND.length, q = ROUND[n], clip = p.meta.anims[q.clip];
        if (n === this.at) return;
        this.at = n;
        // (At the door he faces forward, as it opens; only as he waves does he turn to her, on the same spot.)
        const waving = q.clip === 'wave';
        if (!waving) p.dir = -1;
        else if (q.i === 0) p.dir = her.x > this.x ? 1 : -1;
        p.x = this.x + (waving ? C.waveDx[p.dir] : 0);
        this.world.people.place(p);
        p.sprite.setFrame(clip[q.f]);
        p.bubbleDx = waving ? 0 : Math.round(p.dir * this.heads[q.clip][q.f]);
        if (waving && q.i === 3 && time > (this.heyAt ?? 0)) {
            this.heyAt = time + C.heyMs;
            sfx.at(p.x, p.y).hey();
        }
        const sound = SOUNDS[q.clip]?.[q.f];
        if (sound && (q.clip !== 'rap' || q.i < 8 || q.i > 10)) sfx.at(p.x, p.y)[sound]();
    }

    // A tangerine thrown at him: it bounces off, either way.
    offered(t) {
        const s = this.scene, p = this.p, time = s.time.now, b = t.img.body;
        if (!p.on || t.resting || !b || time < (t.bouncedUntil ?? 0) || !s.loose.near(t, this.x + C.bodyDx, p.y - 29, 12, 31, p.route)) return false;
        const way = Math.sign(t.img.x - this.x - C.bodyDx) || -Math.sign(b.velocity.x) || 1;
        b.setVelocity(way * Math.max(C.offV[0], Math.abs(b.velocity.x) * 0.4), -C.offV[1]);
        t.bouncedUntil = time + 350;
        sfx.at(t.img.x, p.y).plop();
        return false;
    }

    state() {
        const q = ROUND[this.at];
        return { on: this.p.on, clip: q?.clip, frame: q?.f, part: q?.part, x: this.p.x, dir: this.p.dir, face: !!this.face?.visible };
    }
}
