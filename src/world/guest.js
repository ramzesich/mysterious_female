// Deck 10's guest of 10230 (row 65, the Refinement session's deck 10; the user, 2026-12-12, every picture and clip approved
// one by one, 10L to 10O): in the ship's white dressing gown he paces his stretch of the cabin corridor (173.5 to 180.5 m),
// at each end a look at his watch, waiting for his tea. Walked into, he bounces her (10f); her dash past him, from either
// side, his look back after her past his front (10N), from behind only out of her way (the user's corrections); a tangerine,
// he eats it (10O). **The tea
// is his** (10L, "Waiting, and he takes it", "At his door"): once it is hers (picked up 60 m forward, out of his sight) he is
// at his door (187.6 m), open, waiting on its threshold turned to her, a look at his watch now and then (the user, 2026-12-12:
// "Already waiting": had he set off only when he saw her she would have stood at his door a while); if he is in the picture
// then, he walks there; E there, she stands a step from the door on her side of him holding it out, he takes it from her
// hands (his `take`: the game's own tray and pot in its frames, on the very px where her hands held them, so the hand-over
// is exact), her hands down at his grip and half a pace back; book 13 hers (its cover), and the door shuts on him (no heart). He is not seen
// again (`until` the delivery's flag). If it goes cold first, he goes back to pacing. Any other load near, or her cry with
// one, his back to her a while. She hands it over from the side of him she presses E on. His watch is on his left wrist, so his side clips are made for each way (`-l`). His frames
// are set from one clock, as the flamingo dad's. A `QUEUES` line of one (tools/population.py `haz_guest_10`, `guest`); his
// pictures: assets/source/people/guest10230-raw/ (setup.py, README.md).

import { Queue } from './hazards.js';
import { GUEST as C, CRY } from '../config.js';
import { sfx } from '../sfx.js';

const here = (s, d) => s.route === (d.route ?? 'inside') && s.mode === 'play' && Math.abs(s.player.y - d.y) < 100;
// (Where he is in her way: walking his stretch, at its ends.)
const PACING = ['walk', 'watch', 'wait'];

export class Guest extends Queue {
    constructor(world, def) {
        super(world, def);
        const p = this.people[0];
        this.stage = 'walk';         // 'walk', 'watch' (at an end), 'wait' (turned round), 'glance' (her dash), 'back' (a load,
                                     // her cry), 'todoor', 'atdoor', 'take', 'in' (gone in)
        this.t0 = world.scene.time.now;
        p.x = def.x0 + 40;
        p.dir = 1;
        this.show(p.meta.stand);
    }

    // His door's middle: the delivery's door (the corridor's drawn door there opens for him).
    door() {
        return this.def.doorAt;
    }

    drawnDoor() {
        const s = this.scene, d = this.def;
        return (s.cabinDoorsDrawn ?? []).find(c => c.y === d.y && Math.abs(c.x - this.door()) < 6);
    }

    // His door open on him (its picture's ajar twin, as a hand at a delivery opens it) or shut.
    opened(on) {
        const drawn = this.drawnDoor();
        if (!drawn?.img) return;
        const ajar = drawn.frame.replace(/-bg$/, '-ajar-bg');
        if (!this.scene.textures.get('shipart').has(ajar)) return;
        drawn.img.setFrame(on ? ajar : drawn.frame);
        sfx.at(this.door(), this.def.y)[on ? 'door' : 'doorShut']();
    }

    // A frame of his, never mirrored (each way has its own pictures).
    show(frame) {
        const p = this.people[0];
        this.world.people.place(p);
        p.sprite.setFlipX(false);
        p.sprite.anims.stop();
        p.sprite.setFrame(frame);
    }

    clip(name) {
        const p = this.people[0], A = p.meta.anims;
        return A[p.dir < 0 ? `${name}-l` : name];
    }

    stand() {
        const p = this.people[0];
        return p.dir < 0 ? p.meta.anims['stand-l'][0] : p.meta.stand;
    }

    go(stage, time) {
        this.stage = stage;
        this.t0 = time;
    }

    tea() {
        const s = this.scene, d = this.def;
        return this.world.carryBox?.kind === 'tea' && s.route === (d.route ?? 'inside') && Math.abs(s.player.y - d.y) < 60;
    }

    // One step of his walk toward `x` (or on his way, `x` null); true once there.
    walk(dt, time, x) {
        const p = this.people[0], step = C.step * C.walkFps * dt;
        if (x !== null) p.dir = x >= p.x ? 1 : -1;
        const to = p.x + p.dir * step;
        const there = x !== null && (to - x) * p.dir >= 0;
        p.x = there ? x : to;
        p.moving = there ? 0 : p.dir * C.step * C.walkFps;
        const frames = this.clip('walk');
        this.show(frames[Math.floor((time - this.t0) * C.walkFps / 1000) % frames.length]);
        return there;
    }

    // Once the tea is hers and he is out of the picture, he is at his door already, waiting (the user, 2026-12-12). (Queue's
    // update runs his clock only while she is near: this is asked every frame.)
    update(dt, time) {
        const s = this.scene, p = this.people[0];
        if (p && !this.gone && PACING.concat(['back', 'glance']).includes(this.stage) && this.world.carryBox?.kind === 'tea'
            && s.route === (this.def.route ?? 'inside')) {
            const view = s.cameras.main.worldView;
            if (p.x < view.x - 40 || p.x > view.right + 40 || Math.abs(this.def.y - s.player.y) > 100) {
                p.x = this.door();
                p.dir = 1;
                this.opened(true);
                this.go('atdoor', time);
                this.show(this.stand());
                p.blocking = false;
            }
        }
        return super.update(dt, time);
    }

    browse(dt, time) {
        const s = this.scene, p = this.people[0], d = this.def, her = s.player;
        if (this.stage === 'in') return;
        // (Far off he stands still: on from where he was.)
        if (this.last && time - this.last > 400) this.t0 += time - this.last;
        this.last = time;
        p.moving = 0;
        // (Eating a tangerine: Queue's way, out of her way meanwhile.)
        if (this.busy(p, time)) return;
        const t = time - this.t0, tea = this.tea();
        // The tea near: ahead to his door.
        if (tea && PACING.concat(['glance', 'back']).includes(this.stage) && Math.abs(her.x - p.x) < C.notice) this.go('todoor', time);
        // It went cold (or was spilt) before it was his: the door shut, back to his pacing.
        if (!tea && (this.stage === 'todoor' || this.stage === 'atdoor') && !this.taking) {
            if (this.stage === 'atdoor') this.opened(false);
            this.go('walk', time);
        }
        // Any other load near him, or her "Excuse me!" with one: his back to her a while.
        const loaded = !!this.world.carry && !tea && here(s, d) && Math.abs(her.y - d.y) < 60 && Math.abs(her.x - p.x) < C.load;
        if ((loaded || time < (this.criedUntil ?? 0)) && PACING.includes(this.stage)) this.go('back', time);
        p.sprite.setDepth(this.stage === 'take' ? her.depth + 0.01 : p.depth0);
        if (this.stage === 'back') {
            this.show(p.meta.back);
            if (!loaded && time >= (this.criedUntil ?? 0) && t > C.turnedMs) this.go('walk', time);
        } else if (this.stage === 'glance') {
            const frames = this.clip('glance'), j = Math.floor(t * C.glanceFps / 1000);
            if (j < frames.length) this.show(frames[j]);
            else this.go('walk', time);
        } else if (this.stage === 'watch') {
            // (At an end: his watch, then turned round.)
            const frames = this.clip('watch'), j = Math.floor(t * C.watchFps / 1000);
            if (j < frames.length) this.show(frames[j]);
            else {
                p.dir = -p.dir;
                this.waitMs = null;
                this.go('wait', time);
                this.show(this.stand());
            }
        } else if (this.stage === 'wait') {
            this.show(this.stand());
            if (t > (this.waitMs ?? C.turnMs)) this.go('walk', time);
        } else if (this.stage === 'todoor') {
            if (this.walk(dt, time, this.door())) {
                // (On his threshold, turned to her.)
                p.dir = her.x < p.x ? -1 : 1;
                this.opened(true);
                this.go('atdoor', time);
                this.show(this.stand());
            }
        } else if (this.stage === 'atdoor') {
            // (Waiting, turned to her as she comes with the tea (the user, 2026-12-12: "make him look in my direction, while he
            // waits"): his watch now and then, between its looks his stand.)
            if (!this.taking?.ready && Math.abs(her.x - p.x) > 2) p.dir = her.x < p.x ? -1 : 1;
            const frames = this.clip('watch'), j = Math.floor((t % C.waitEvery) * C.watchFps / 1000);
            this.show(t > C.waitEvery * 0.5 && t % C.waitEvery < frames.length * 1000 / C.watchFps ? frames[j] : this.stand());
            if (this.taking?.ready) this.go('take', time);
        } else if (this.stage === 'take') {
            p.dir = this.taking.side;
            this.taken(time, t);
        } else {
            // Pacing: back into his stretch if he is out of it (back from his door), else to and fro.
            if (p.x > d.x1 + 1 || p.x < d.x0 - 1) this.walk(dt, time, Phaser.Math.Clamp(p.x, d.x0, d.x1));
            else {
                // (He never walks into her standing in his way: 40 px short he stops and turns back, people-rules E.19.)
                const ahead = (her.x - p.x) * p.dir;
                if (here(s, d) && Math.abs(her.y - d.y) < 60 && ahead > 0 && ahead < 40 && Math.abs(her.body.velocity.x) < 20) {
                    p.dir = -p.dir;
                    p.moving = 0;
                    this.waitMs = Phaser.Math.Between(700, 1300);
                    this.go('wait', time);
                    this.show(this.stand());
                    p.blocking = true;
                    this.hold(p, time);
                    return;
                }
                this.walk(dt, time, null);
                if (p.x <= d.x0 || p.x >= d.x1) {
                    p.x = Phaser.Math.Clamp(p.x, d.x0, d.x1);
                    p.moving = 0;
                    this.go('watch', time);
                    this.show(this.clip('watch')[0]);
                }
            }
        }
        // (In her way pacing; at his door, turned away, eating, taking the tea: not, and washed as the place's props, but at
        // his door: there he is in full colour, as the tea he takes from her hands is (washed, it changed colour as it passed
        // to him).)
        p.blocking = PACING.includes(this.stage) && time >= (this.passedUntil ?? 0);
        p.washBy = this.stage === 'atdoor' || this.stage === 'take' ? 0 : undefined;
        if (p.blocking) this.hold(p, time);
    }

    // Her dash past his front: his look back after her. From behind: no turn (the user, 2026-12-12: "I didn't ask to make him
    // turn. He turns in a wrong direction if I dash from behind him"), only out of her way, washed, as long as his look back
    // would be, walking on ("at least give him the same dash when I pass from behind").
    dashed(p, time) {
        if (!PACING.includes(this.stage)) return;
        if (this.scene.player.body.velocity.x * p.dir < 0) this.go('glance', time);
        else this.passedUntil = time + this.clip('glance').length * 1000 / C.glanceFps;
    }

    // Her cry: only "Excuse me!" with a load turns his back; her D with her hands free is her dash, and his answer to it is
    // `dashed` (the cry and the dash are one action), as the flamingo dad's.
    heard() {
        if (!this.world.carry || !this.world.hears(this.people[0].x, this.def.y)) return;
        this.criedUntil = this.scene.time.now + CRY.startleMs;
    }

    // A tangerine: eaten while he paces; not on his way to his door or at it.
    offered(t) {
        if (!PACING.includes(this.stage)) return false;
        return super.offered(t);
    }

    // The delivery at his door is his (src/world/world.js's `delivery`): whether he takes this one.
    takes(e) {
        return e.id === this.def.tea && !this.gone && this.stage !== 'in';
    }

    // The reach of E at his door while he waits there for the tea: from where she hands it over (`stand`, a pace from his door),
    // and a little past it.
    reachFor(e) {
        return this.takes(e) && ['todoor', 'atdoor'].includes(this.stage) ? C.reach : null;
    }

    // E at his door with the tea: she hands it over from the side she is on (the user, 2026-12-12: "She is coming from the left.
    // So if I press E at the door, while standing to the left of him, let him grab the tea. If I pass him ..., go back and
    // press E when standing to the right of him, make her pass the tea from the right"): a pace from his door on that side,
    // facing him, holding it out; he comes if he is not there yet.
    take(e) {
        const s = this.scene, w = this.world, her = s.player;
        s.mode = 'scripted';
        s.script = null;
        her.body.setVelocity(0, 0);
        const side = her.x < this.door() ? -1 : 1;
        this.taking = { e, side };
        if (!['todoor', 'atdoor'].includes(this.stage)) this.go('todoor', s.time.now);
        w.story.stepTo(this.door() + side * C.stand, side > 0).then(() => {
            s.pose('stand');
            w.carryBox.update();
            this.taking.ready = true;
        });
    }

    // His take, on his clock: the tray hers until his first frame, which has it on the same px; her hands down at his grip
    // and half a pace back; held a moment; then the delivery's book is hers, and once its cover is closed the door shuts
    // on him (the user, 2026-12-12: "let him give her the book first, and then go inside. No need for the heart").
    taken(time, t) {
        const s = this.scene, w = this.world, her = s.player, k = this.taking, e = k.e, p = this.people[0];
        const frames = this.clip('take'), j = Math.floor(t * C.takeFps / 1000);
        if (!k.given) {
            k.given = true;
            w.carryBox.give();
            sfx.at(this.door(), this.def.y).take();
        }
        if (j >= C.grip && !k.let) {
            k.let = true;
            s.pose('stand');
            w.tween({ targets: her, x: her.x + k.side * C.back, duration: C.backMs });
        }
        if (j < frames.length) return this.show(frames[j]);
        this.show(frames[frames.length - 1]);
        if (t < frames.length * 1000 / C.takeFps + C.holdMs) return;
        // (The book hers, its cover, as a delivery's book always came (a book crossing from him over the teapot was turned down:
        // "I don't like the way the book appears on top of the teapot. Let's revert to how it was"). The delivery's flag only
        // once he is in: it is what retires him, `until`.)
        if (!k.book) {
            k.book = true;
            if (e.book) w.giveBook(e.book);
            k.read = time;
            return;
        }
        if (k.read === undefined || s.viewing || time < k.read + C.inMs) return;
        // (In, the door shut on him.)
        this.opened(false);
        p.sprite.setVisible(false);
        p.blocking = false;
        p.on = false;
        p.gone = true;             // (kept so by the people's `refresh`)
        this.go('in', time);
        this.taking = null;
        w.progress.setFlag(e.flag);
        w.delivering = false;
        if (s.mode === 'scripted') { s.mode = 'play'; s.pose('stand'); }
        w.refresh();
    }

    // (For the tests.)
    state() {
        const p = this.people[0];
        return { x: p.x, dir: p.dir, stage: this.stage, blocking: !!p.blocking, door: this.door(), frame: p.sprite.frame.name,
                 visible: p.sprite.visible, eating: !!p.eating };
    }
}
