// The Photo Studio's Viking (deck 6, the atrium walk; part 11's third round, row 81; the user, 2026-12-02): a crewman
// in costume over his crew uniform ("Costume over crew uniform"), a round shield on his right arm and a foam axe in his
// left ("Swap his shield and axe between hands"). He marches between the PHOTO SESSION sign and the pillar aft of it,
// and at each end stops, turns to us and gives his battle cry ("At both ends", "Battle cry"), out of her way, then turns
// and marches back. Marching he bounces her (10f, a crewman on a round: docs/people-rules.md D), and run into from the
// front he raises his shield ("as if defending himself"). A tangerine: one rolling or lying on the floor ahead of him he
// chops ("the tangerine gets cut halfway through, stuck on the axe; the Viking examines the tangerine, while we may
// pass"); one thrown at him in the air he catches on the blade mid-step ("maybe he doesn't hack at it mid flight, but
// just suddenly catches it with the axe's blade"). Each way he faces has its own clips, never mirrored ("His walk cannot
// be simply mirrored ... all his animations"): `-w` facing forward (west). Every frame of his is set from one clock
// here; his clips are assets/source/people/viking/ (assets/source/people/viking-raw/README.md), the blade's place in
// each frame assets/sprites/viking-blades.json.
//
// A `QUEUES` line of one with `viking: true` (tools/population.py): x0 his forward end, x1 his aft end, v his pace.
// Its bump, the hold at his side and the grace after a door are the Queue's (src/world/hazards.js).

import { Queue } from './hazards.js';
import { CRY, VIKING as V } from '../config.js';
import { sfx } from '../sfx.js';

const M = 48;
const here = (s, d) => s.route === (d.route ?? 'inside') && s.mode === 'play' && Math.abs(s.player.y - d.y) < 100;
const nearby = (s, d) => Math.abs(s.player.x - d.x) < 900 && Math.abs(s.player.y - d.y) < 300;
// (Which shield raise and which catch start from which of his walk's frames: each was made from the stride its walk
// shows at frame 0 (`-a`) or 4 (`-b`).)
const half = k => (k >= 3 && k <= 6 ? 'b' : 'a');

export class VikingRound extends Queue {
    constructor(world, def) {
        super(world, def);
        const p = this.people[0];
        this.blades = world.scene.cache.json.get('viking-blades') ?? {};
        if (!p) return;
        Object.assign(p, { state: 'walk', dir: 1, t0: world.scene.time.now, walked: 0, x: def.x0 + (def.x1 - def.x0) * 0.4 });
        this.fruit = null;           // { img, from: [x, y], clip } while a tangerine is his
    }

    // His clip's frame `k` (clamped), never mirrored.
    show(p, clip, k) {
        const fs = p.meta.anims[clip];
        p.sprite.anims.stop();
        p.sprite.setFrame(fs[Math.max(0, Math.min(fs.length - 1, k))]);
        p.clip = clip;
        p.k = Math.max(0, Math.min(fs.length - 1, k));
    }

    count(p, clip) {
        return p.meta.anims[clip].length;
    }

    to(p, state, time, extra = {}) {
        Object.assign(p, { state, t0: time }, extra);
    }

    // The walk's frame by how far he has walked (its planted foot stays put: `slide` px a frame).
    walkFrame(p) {
        return Math.floor(p.walked / (p.dir > 0 ? V.slide : V.slideW)) % 8;
    }

    // Whether a tangerine is his: one in the air coming at his front, about to reach his blade, he catches; one on the
    // floor ahead of him he goes to chop (taken once he has stopped by it).
    offered(t) {
        const s = this.scene, d = this.def, p = this.people[0], time = s.time.now;
        if (!p || this.gone || this.fruit || !nearby(s, d) || t.route !== (d.route ?? 'inside')) return false;
        if (!['walk', 'start', 'stop'].includes(p.state)) return false;
        const img = t.img, b = img.body, ahead = (img.x - p.x) * p.dir;
        if (!t.resting && b && b.velocity.x * p.dir < -20) {
            // In the air at his front: it would reach the blade's place (the catch's end) within the catch's time.
            const clip = (p.dir > 0 ? 'catch-' : 'catch-w') + half(this.walkFrame(p));
            const end = (this.blades[clip] ?? [])[this.count(p, clip) - 1];
            if (!end) return false;
            const bx = p.x + end[0], by = d.y - (p.dy ?? 0) + end[1];
            const dt = ((img.x - bx) * p.dir) / Math.abs(b.velocity.x);
            const up = d.y - img.y;
            if (dt >= 0 && dt * 1000 <= V.catchMs && up > 18 && up < 90) {
                const own = s.loose.claim(t);
                this.fruit = { img: own, from: [own.x, own.y], clip, at: time };
                own.setDepth(p.sprite.depth + 0.01);
                this.to(p, 'catch', time, { catchClip: clip });
                sfx.at(p.x, d.y).swish();
                return true;
            }
            return false;
        }
        // On the floor ahead of him (rolling or lying): he stops by it and chops.
        // (Near enough that, stopping at his walk's next first frame, the blade comes down by it: the blade's reach plus a
        // loop of his walk and his stop's step; it rolls the rest of the way as he lifts the axe.)
        const land = (this.blades['chop' + (p.dir > 0 ? '' : '-w')] ?? []).at(-1)?.[0] ?? 0;
        const reach = Math.abs(land) + 8 * (p.dir > 0 ? V.slide : V.slideW) + 4 * V.stepPx + V.chopAhead;
        if (Math.abs(img.y + 3 - d.y) < 8 && ahead > 0 && ahead < reach && !p.chopFor) p.chopFor = t;
        return false;
    }

    // At her cry he raises his shield, startled, and lets her by meanwhile (`CRY.startleMs`).
    heard() {
        const p = this.people[0], time = this.scene.time.now;
        if (!p || !this.world.hears(p.x, this.def.y)) return;
        if (['walk', 'start', 'stop'].includes(p.state)) this.guard(p, time, CRY.startleMs, false);
    }

    // Dashed through (the user, 2026-12-09: "The player should pass him on a dash"): his shield up, startled, where his walk
    // allows it; turning, he only lets her by.
    dashed(p, time) {
        if (['walk', 'start', 'stop'].includes(p.state)) this.guard(p, time, CRY.startleMs, false);
    }

    // Run into from his front: the shield up as she bounces (the Queue's hold calls this once her gag is on).
    showsMap(p) {
        const her = this.scene.player;
        if ((her.x - p.x) * p.dir > 0) this.guard(p, this.scene.time.now, V.guardHold, true);
    }

    guard(p, time, ms, block) {
        const k = p.state === 'walk' ? this.walkFrame(p) : 0;
        const clip = (p.dir > 0 ? 'guard-' : 'guard-w') + half(k);
        this.to(p, 'guard', time, { guardClip: clip, guardMs: ms, guardBlocks: block, guardFrom: half(k) });
    }

    update(dt, time) {
        const s = this.scene, her = s.player, d = this.def, P = this.world.people, p = this.people[0];
        if (!p) return;
        if (!nearby(s, d)) return;
        if (s.mode !== 'play' || s.route !== (d.route ?? 'inside') || s.viewing) this.graceUntil = time + 1000;
        const fps = V.fps, el = (time - p.t0) / 1000;
        let blocking = false;
        const W = p.dir > 0 ? '' : '-w';
        switch (p.state) {
            case 'walk': {
                const step = d.v * M * dt, goal = p.dir > 0 ? d.x1 : d.x0;
                // (Her bump's gag playing: he stands until she is gone, as everyone does.)
                if (time < (this.bouncedAt ?? 0) && (s.mode !== 'play' || s.respawning || s.scareFrom)) {
                    blocking = true;
                    break;
                }
                // (He stops only at his walk's first frame, the stride his stop starts from, a loop at the most after
                // he means to: so he means to that much early. Where he means to stop: his end of the walk, never past
                // it; a loop short of her standing in his way (he turns back: an E inside his round is no trap); by a
                // tangerine on the floor ahead (`chopFor`, from `offered`).)
                const loop = 8 * (p.dir > 0 ? V.slide : V.slideW), travel = 4 * V.stepPx;
                const ahead = (her.x - p.x) * p.dir;
                const blockedBy = d.bounce && here(s, d) && Math.abs(her.y - d.y) < 60 && ahead > 0 && ahead < 40 + loop + travel
                    && Math.abs(her.body.velocity.x) < 20;
                const chop = p.chopFor && s.loose.all.includes(p.chopFor);
                if (!chop) p.chopFor = null;
                const k = this.walkFrame(p);
                const rem = (goal - p.x) * p.dir - travel;
                const why = blockedBy ? 'back' : chop ? 'chop' : rem < loop ? 'end' : null;
                // (At the first frame of a new loop: the frame before was the loop's last.)
                const wrapped = k === 0 && (p.prevK ?? 0) !== 0;
                p.prevK = k;
                if (why && (wrapped || rem <= 0)) {
                    this.to(p, 'stop', time, { then: why, lastK: 0 });
                    this.show(p, 'stop' + W, 0);
                    blocking = true;
                    break;
                }
                p.x += p.dir * step;
                p.walked += step;
                this.show(p, 'walk' + W, this.walkFrame(p));
                blocking = true;
                break;
            }
            case 'stop': {
                const n = this.count(p, 'stop' + W), k = Math.floor(el * fps.stop);
                if (k >= n) {
                    if (p.then === 'chop' && p.chopFor && s.loose.all.includes(p.chopFor)) {
                        const clip = 'chop' + W, land = (this.blades[clip] ?? [])[this.count(p, clip) - 1];
                        const own = s.loose.claim(p.chopFor);
                        this.fruit = { img: own, clip, land, chop: true };
                        own.setDepth(p.sprite.depth + 0.01).setAngle(0);
                        p.chopFor = null;
                        this.to(p, 'chop', time);
                    } else {
                        p.chopFor = null;
                        this.to(p, 'turnIn', time, { cry: p.then === 'end' });
                    }
                    break;
                }
                if (k > (p.lastK ?? -1)) p.x += p.dir * V.stepPx * (k - (p.lastK ?? 0));
                p.lastK = k;
                this.show(p, 'stop' + W, k);
                blocking = true;
                break;
            }
            case 'turnIn': {
                const clip = p.dir > 0 ? 'turn-e' : 'turn-w', n = this.count(p, clip), k = Math.floor(el * fps.turn);
                if (k >= n) {
                    this.to(p, p.cry ? 'cry' : 'turnOut', time, { lastK: -1 });
                    break;
                }
                this.show(p, clip, k);
                // (Turning back from her in his way he stays in her way; turning to his battle cry he is out of it.)
                blocking = !p.cry;
                break;
            }
            case 'cry': {
                const n = this.count(p, 'cry'), up = n / fps.cry, hold = V.cryHold / 1000, down = n / fps.cryDown;
                if (el < up) this.show(p, 'cry', Math.floor(el * fps.cry));
                else if (el < up + hold) {
                    if (!p.cried) {
                        p.cried = true;
                        sfx.at(p.x, d.y).hey();
                    }
                    this.show(p, 'cry', n - 1);
                } else if (el < up + hold + down) this.show(p, 'cry', n - 1 - Math.floor((el - up - hold) * fps.cryDown));
                else this.to(p, 'turnOut', time, { cried: false });
                break;
            }
            case 'turnOut': {
                // (To the other way, through facing us: the new way's turn played backwards.)
                const nd = -p.dir, clip = nd > 0 ? 'turn-e' : 'turn-w', n = this.count(p, clip), k = Math.floor(el * fps.turn);
                if (k >= n) {
                    p.dir = nd;
                    this.to(p, 'start', time, { lastK: -1 });
                    this.show(p, 'start' + (nd > 0 ? '' : '-w'), 0);
                    break;
                }
                this.show(p, clip, n - 1 - k);
                blocking = !p.cry;
                break;
            }
            case 'start': {
                const n = this.count(p, 'start' + W), k = Math.floor(el * fps.start);
                if (k >= n) {
                    this.to(p, 'walk', time, { walked: 0, lastK: -1 });
                    this.show(p, 'walk' + W, 0);
                    blocking = true;
                    break;
                }
                if (k > (p.lastK ?? -1)) p.x += p.dir * V.stepPx * (k - Math.max(0, p.lastK ?? 0));
                p.lastK = k;
                this.show(p, 'start' + W, k);
                blocking = true;
                break;
            }
            case 'guard': {
                const clip = p.guardClip, n = this.count(p, clip), up = n / fps.guard;
                // (Held while her bump's gag plays and she goes back, and at least `guardMs`.)
                const busy = p.guardBlocks && (s.mode !== 'play' || s.respawning || s.scareFrom);
                if (el < up) this.show(p, clip, Math.floor(el * fps.guard));
                else if (busy || el < up + p.guardMs / 1000) {
                    this.show(p, clip, n - 1);
                    if (busy) p.t0 = time - (up + p.guardMs / 1000) * 1000;
                } else {
                    const k = Math.floor((el - up - p.guardMs / 1000) * fps.guardDown);
                    if (k >= n) {
                        // (Down to the stride he was in, and on.)
                        const back = p.guardFrom === 'b' ? 4 : 0;
                        this.to(p, 'walk', time, { walked: back * (p.dir > 0 ? V.slide : V.slideW) + 0.01 });
                        this.show(p, 'walk' + W, back);
                    } else this.show(p, clip, n - 1 - k);
                }
                blocking = p.guardBlocks;
                break;
            }
            case 'catch': {
                const clip = p.catchClip, n = this.count(p, clip), k = Math.floor(el * fps.catch);
                const end = this.blades[clip][n - 1], f = this.fruit;
                const bx = p.x + end[0], by = d.y - (p.dy ?? 0) + end[1];
                const u = Math.min(1, el / (n / fps.catch));
                f.img.setTexture('tangerine').setOrigin(0.5, 0.6).setPosition(f.from[0] + (bx - f.from[0]) * u, f.from[1] + (by - f.from[1]) * u);
                if (k >= n) {
                    this.stuck(p, clip, n - 1);
                    this.to(p, 'look', time, { lookClip: clip });
                    break;
                }
                this.show(p, clip, k);
                break;
            }
            case 'chop': {
                const clip = 'chop' + W, n = this.count(p, clip), k = Math.floor(el * fps.chop), f = this.fruit;
                const land = V.land[clip];
                if (k >= n) {
                    this.to(p, 'lift', time);
                    break;
                }
                this.show(p, clip, k);
                if (k < land) {
                    // (It lies where the blade will meet the floor: rolled there as he lifts the axe.)
                    const tx = p.x + f.land[0], u = Math.min(1, el / (land / fps.chop));
                    f.from ??= [f.img.x, f.img.y];
                    f.img.setTexture('tangerine').setOrigin(0.5, 0.6).setPosition(f.from[0] + (tx - f.from[0]) * u, d.y - 3);
                } else {
                    if (!f.struck) {
                        f.struck = true;
                        sfx.at(p.x, d.y).knock();
                    }
                    this.stuck(p, clip, n - 1);
                }
                break;
            }
            case 'lift': {
                const clip = 'lift' + W, n = this.count(p, clip), k = Math.floor(el * fps.lift);
                if (k >= n) {
                    this.to(p, 'look', time, { lookClip: clip });
                    break;
                }
                this.show(p, clip, k);
                this.stuck(p, clip, k);
                break;
            }
            case 'look': {
                const clip = p.lookClip, n = this.count(p, clip), f = this.fruit;
                this.show(p, clip, n - 1);
                if (f) {
                    this.stuck(p, clip, n - 1);
                    const fade = (el * 1000 - V.look) / V.fade;
                    f.img.setAlpha(Math.max(0, Math.min(1, 1 - fade)));
                    if (fade >= 1) {
                        f.img.destroy();
                        this.fruit = null;
                    }
                }
                if (!this.fruit) this.to(p, 'lower', time);
                break;
            }
            case 'lower': {
                const clip = 'lower' + W, n = this.count(p, clip), k = Math.floor(el * fps.lower);
                if (k >= n) {
                    this.to(p, 'start', time, { lastK: -1 });
                    this.show(p, 'start' + W, 0);
                    break;
                }
                this.show(p, clip, k);
                break;
            }
        }
        p.sprite.setFlipX(false);
        p.moving = p.state === 'walk' ? p.dir * d.v * M : 0;
        p.sprite.x = p.x;
        p.blocking = blocking;
        if (blocking) this.hold(p, time);
    }

    // The fruit on his blade at his clip's frame `k` (the cut picture, turned with him).
    stuck(p, clip, k) {
        const f = this.fruit, b = this.blades[clip]?.[k];
        if (!f || !b) return;
        f.img.setTexture('tangerine-cut').setOrigin(0.5, 0.5).setFlipX(p.dir < 0)
            .setPosition(p.x + b[0], this.def.y - (p.dy ?? 0) + b[1]);
    }
}
