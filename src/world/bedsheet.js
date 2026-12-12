// Deck 10's bedmaker shaking out a fresh sheet in her doorway (part 11's fill, 10F; the Refinement session, 2026-12-12, the
// user's choice of three in place of rows 25 and 64: "something new and more unique"). The cabin being made up behind her
// is gone (10K: "The cabin serves no purpose anyway. Let's remove it"): its door stands open, nothing behind it.
//
// One picture of her and her sheet, `assets/ship/bedsheet/` (tools/build_bedsheet.py; the art and its jobs:
// assets/source/people/bedmaker-raw/sheet/README.md), every frame set from one clock on the scene's update:
//   - her loop (`shake`, 120 ms a frame): the bundle, the fling, the arch, the fall, the sheet flat, gathered back;
//   - the catch, only as the sheet starts to fall (the loop's frame 12) with her under it, between its tip and 1 m from the
//     doorway (nearer, she passes in front of the held end; the user, 2026-12-12, of a place 0.8 m out: "Look at it
//     carefully"): her picture eased to the nearest of three places, the sheet's drape over her (`drape<P>`) and the ghost
//     dragging it out of the bedmaker's hands (`gag<P>`), its last frame held, then her checkpoint (the user: "Make her
//     respawn at the end of the sheet-wearing phase"); a hit of its own, 43, played by the ship scene's `thingGag`;
//   - with a load near (the tea), and the moment she dashes, the sheet gathered back into its bundle (the user: "Both the
//     tea and the dash: the blanket should be folded in her hands"), mid-fling by the fling backwards, else on through the
//     loop's own gathering, at `gather` (or `dash`) times the pace; the bundle held while the load is near; in her dash her
//     startle with the bundle as Bumbusik passes (`startle`); with a load or in a dash nothing catches her;
//   - a tangerine landing in the sheet: she bundles it up and turns into the cabin to toss it in (her own back frame from
//     the people's sheet), then shakes again.
// The picture is behind her on every frame they are both shown (the user, 2026-12-12), her picture eased in front of the
// falling sheet too, until the drape (she under it, one picture) takes over; off her deck it is under the ship's side.

import { BEDSHEET as C } from '../config.js';
import { sfx } from '../sfx.js';

export class Bedsheet {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x: the doorway's middle, y: the floor }
        this.meta = s.cache.json.get('bedsheet-meta');
        const m = this.meta;
        this.sprite = s.add.sprite(def.x - m.door, def.y - m.floor, 'bedsheet', m.anims.shake[0]).setOrigin(0, 0).setDepth(D.props + 0.05);
        const who = s.cache.json.get('people-meta')?.people?.bedmaker;
        // (Her back, tossing a tangerine into the cabin: her own frame, stood as the people are, 2 px lower as her loop is.)
        this.back = s.add.sprite(def.x, def.y + 2, 'people', who?.back ?? who?.stand ?? 0).setOrigin(0.5, 1).setVisible(false);
        world.add([this.sprite, this.back]);
        // (Her wash while passable, a level of her own: the corridor's 35% "too strong"; 20% after trying 12, the user, 2026-12-12.)
        for (const o of [this.sprite, this.back]) o.hlLevel = { x: def.x, y: def.y, route: 'inside', washOwn: C.wash };
        this.state = 'loop';        // 'loop', 'gather', 'held', 'startle', 'toss', 'catch', 'down'
        this.f = 0;                 // the loop's frame, a float
        this.last = null;
    }

    // Back at her checkpoint after a scare (hers under the sheet too): shaking again from her bundle.
    respawned() {
        this.reset();
    }

    reset() {
        this.state = 'loop';
        this.f = 0;
        this.copy?.destroy();
        this.copy = null;
        this.back.setVisible(false);
        this.sprite.setVisible(true);
        this.show();
    }

    show(frame = this.meta.anims.shake[Math.floor(this.f) % 24]) {
        this.sprite.setFrame(frame);
    }

    // Her deck and route: the corridor she is in, this deck's.
    here() {
        const s = this.scene, p = s.player;
        return s.route === 'inside' && Math.abs(p.y - this.def.y) < 100;
    }

    update(dt, time) {
        const s = this.scene, p = s.player, d = this.def, D = s.DEPTH;
        const near = Math.abs(p.x - d.x) < 900 && Math.abs(p.y - d.y) < 300;
        if (!near && this.state !== 'catch') return;
        const step = dt * 1000 / C.frameMs, dx = p.x - d.x, here = this.here();   // (dt in seconds)
        const loaded = !!this.world.carry, dashing = s.isLunging();
        // (A load near, either way along the corridor; her dash coming at it: the sheet into its bundle.)
        const wantBundle = here && ((loaded && Math.abs(dx) < C.loadNear) || (dashing && Math.abs(dx) < C.dashNear));
        if (this.state === 'loop') {
            if (wantBundle) {
                // (Gathered for her dash, or for a load: only a dash ends in her startle.)
                this.dashing = dashing && !loaded;
                this.go('gather');
            }
            else {
                const was = Math.floor(this.f);
                this.f = (this.f + step) % 24;
                const now = Math.floor(this.f);
                if (now !== was && now === C.flingFrame) sfx.at(d.x, d.y).whoosh();
                // The catch: as the sheet starts to fall, she under it.
                if (now !== was && now === C.catchFrame && here && s.mode === 'play' && !loaded && !s.lungeSafe()
                    && dx >= C.catchFrom && dx <= C.catchTo && d.y - p.y < C.catchHigh) this.catch();
            }
        }
        if (this.state === 'gather') {
            const pace = (this.dashing ? C.dashPace : C.gatherPace) * step;
            // (Mid-fling or in the arch, back along the fling; from the fall on, forward through the loop's own gathering.)
            this.f = this.f > 2 && this.f < C.catchFrame ? this.f - pace : this.f + pace;
            if (this.f <= 2 || this.f >= 23) {
                this.f = 0;
                if (this.tossing) {
                    this.tossing = false;
                    this.go('toss');
                } else this.go('held');
            }
        }
        if (this.state === 'held') {
            this.f = 0;
            if (this.dashing && Math.abs(dx) < C.startleAt && here) {
                this.dashing = false;
                this.go('startle');
                sfx.at(d.x, d.y).oh();
            } else if (!wantBundle) {
                this.idle = (this.idle ?? 0) + dt * 1000;
                if (this.idle > C.releaseMs) {
                    this.dashing = false;
                    this.go('loop');
                }
            } else this.idle = 0;
        }
        if (this.state === 'startle') {
            const k = Math.floor((time - this.t0) / C.startleMs);
            if (k < this.meta.anims.startle.length) this.show(this.meta.anims.startle[k]);
            else this.go(wantBundle ? 'held' : 'loop');
        }
        if (this.state === 'toss') {
            this.sprite.setVisible(false);
            this.back.setVisible(true);
            if (time - this.t0 > C.tossMs) {
                this.back.setVisible(false);
                this.sprite.setVisible(true);
                this.go(wantBundle ? 'held' : 'loop');
            }
        }
        if (this.state === 'catch') this.playCatch(time);
        if (['loop', 'gather', 'held'].includes(this.state)) this.show();
        // (Behind her on every frame they are both shown, as the user asked, 2026-12-12: "The layering is weird. At some
        // frames she is behind the sheet, at some frames the sheet is behind. I think that the sheet should stay behind on
        // all of the frames of them together"; off her deck under the ship's side.)
        const depth = here || this.state === 'catch' ? D.player - 0.05 : D.props + 0.05;
        this.sprite.setDepth(depth);
        this.back.setDepth(depth);
        // (Washed as a figure out of her way while the sheet is folded in her hands, for a load, a dash or a tangerine; in
        // full colour while it is out: the user, 2026-12-12.)
        const folded = ['held', 'startle', 'toss'].includes(this.state) || (this.state === 'gather' && (this.dashing || loaded || this.tossing));
        this.washK = Math.max(0, Math.min(1, (this.washK ?? 0) + (folded ? 1 : -1) * dt * 1000 / C.washMs));
        for (const o of [this.sprite, this.back]) s.highlight?.restPicture(o, this.washK, d.x, d.y);
    }

    go(state) {
        this.state = state;
        this.t0 = this.scene.time.now;
        this.idle = 0;
    }

    // A tangerine in the sheet while it is out: caught up in it, she bundles it and tosses it into the cabin.
    offered(t) {
        const s = this.scene, d = this.def, f = Math.floor(this.f);
        if (this.state !== 'loop' || f < 3 || f > 21) return false;
        if (!s.loose.near(t, d.x - 70, d.y, 80, 30)) return false;
        s.loose.remove(t);
        this.tossing = true;
        this.go('gather');
        sfx.at(d.x, d.y).cloth();
        return true;
    }

    // Under it as it starts to fall: her gag (43), handed to the ship scene.
    catch() {
        const s = this.scene, d = this.def, p = s.player, m = this.meta;
        const dx = p.x - d.x;
        let best = null;
        for (const [P, pl] of Object.entries(m.places)) if (!best || Math.abs(pl.dx - dx) < Math.abs(best.dx - dx)) best = { P, ...pl };
        this.place = best;
        s.scareContact(d.x, 'bedsheet', { ride: {
            play: done => {
                this.done = done;
                // (Her picture as it was, eased to the place under the sheet's start of its fall, then the drape over her.)
                this.copy = s.add.sprite(p.x, p.y, p.texture.key, p.frame.name).setOrigin(p.originX, p.originY).setFlipX(p.flipX)
                    .setDepth(s.DEPTH.player + 0.05);
                this.world.add([this.copy]);
                this.from = p.x;
                this.go('catch');
                this.show(m.anims.shake[C.catchFrame]);
                sfx.at(d.x, d.y).cloth();
            },
            show: () => this.reset(),
        } });
    }

    playCatch(time) {
        const m = this.meta, P = this.place, t = time - this.t0, d = this.def;
        const drape = m.anims[`drape${P.P}`], gag = m.anims[`gag${P.P}`];
        if (t < C.easeMs) {
            this.copy?.setX(this.from + (d.x + P.dx - this.from) * (t / C.easeMs));
            this.show(m.anims.shake[C.catchFrame]);
            return;
        }
        this.copy?.destroy();
        this.copy = null;
        const k = Math.floor((t - C.easeMs) / C.drapeMs);
        if (k < drape.length) {
            this.scene.player.x = d.x + P.dx;
            return this.show(drape[k]);
        }
        const tg = t - C.easeMs - drape.length * C.drapeMs, g = Math.min(gag.length - 1, Math.floor(tg / C.gagMs));
        // (Her hidden sprite under the ghost's head, frame by frame: the word over her goes with it.)
        this.scene.player.x = d.x + P.ghost[g];
        this.show(gag[g]);
        // (Its last frame shown its full time, then held by the ship scene, `GAGS.bedsheet.holdMs`, until her checkpoint.)
        if (tg >= gag.length * C.gagMs && this.done) {
            const done = this.done;
            this.done = null;
            this.state = 'down';
            done();
        }
    }

    // (For the tests.)
    state_() {
        return { state: this.state, f: Math.floor(this.f), frame: this.sprite.frame.name, depth: this.sprite.depth, place: this.place?.P ?? null };
    }
}
