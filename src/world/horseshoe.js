// The atrium's double staircase, decks 5 to 6 (the user's stairs overhaul, 2026-12-11: "I just want it to look more like on
// the ship"; "make the stairs go around" the two glass lifts; "only decks 5-6, as on the ship"). One foot in the atrium's
// middle, in front of the lifts: two base steps between two brass newels up to a landing; from the landing an arm to
// either side, across its glass tube's front and then away from us round the tube's side, to deck 6 beside the tubes.
//
// Worked out as a plan and shown from the front (`HORSESHOE` in src/config.js, the same numbers as the pictures',
// tools/build_atrium.py): an arm is an arc round a point `c` px from the middle, its walking line `rMid` px out, `sweep`
// degrees in `steps` steps of `rise` px. So across the view its treads are a step apart at the landing and close up as
// the arm turns away, and from step `turn` on she climbs with her back to us (the user's "Ok" to the climb in three
// parts: the base steps her back to us, the sweep side on, the upper half her back to us; down, the reverse, facing us).
//
// She is on it in the ship scene's `stairs` mode, in one of three places (`at.seg`): `base`, the two base steps (`b`
// steps up, `q` px from the middle); `land`, the landing (`q` px across it); `arm`, an arm (`d` -1 forward, 1 aft; `u`
// steps up it). **Her climb is her own clips** (assets/source/her/stairs/, its README): eight frames are two steps, her
// floor row rides the line through the treads' nosings and a new foot lands at every whole step, so the frame is set
// from how far along a step she is, never by a clock; let go between two steps she finishes the step and stands with a
// foot on each tread. With a load in her hands, the same four with her forearms level at her waist (`carry-stairs-...`).
import { HORSESHOE as H, PLAYER, IDLE } from '../config.js';

const rad = d => (d * Math.PI) / 180;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

export class Horseshoe {
    constructor(scene, flight) {
        this.s = scene;
        this.f = flight;
        this.cx = flight.bottom.x;
        this.y5 = flight.bottom.y;
        this.y6 = flight.top.y;
        this.land = this.y5 - H.base * H.rise;
        const dx = H.c + H.rMid * Math.sin(rad(H.sweep));
        this.tops = { [-1]: { x: Math.round(this.cx - dx), y: this.y6 }, 1: { x: Math.round(this.cx + dx), y: this.y6 } };
        flight.top = this.tops[1];
        // (A block's rope stands at the foot and at each arm's top: src/progression.js.)
        flight.ends = [flight.bottom, this.tops[-1], this.tops[1]];
        this.at = null;
        this.build();
    }

    // The lifts' pier behind everything, the glass tubes on deck 5 over the lifts' own things, then the steps behind her and
    // the balustrade in front of her.
    build() {
        const s = this.s, D = s.DEPTH, f = this.f;
        const tall = this.y5 - f.pierTop;
        const pier = s.add.tileSprite(this.cx, this.y5, 160, tall, 'atrium-pier').setOrigin(0.5, 1).setDepth(D.glassShaft);
        // (Its picture is a deck tall, its top row on a deck's floor line.)
        pier.tilePositionY = (s.deckPitch - (tall % s.deckPitch)) % s.deckPitch;
        const tubes = s.add.image(this.cx, this.y5, 'atrium-tubes').setOrigin(0.5, 1).setDepth(D.glassDoors + 0.05);
        const back = s.add.image(this.cx, this.y5, 'atrium-stairs-back').setOrigin(0.5, 1).setDepth(D.frontStairs);
        const front = s.add.image(this.cx, this.y5, 'atrium-stairs-front').setOrigin(0.5, 1).setDepth(D.frontBalustrade);
        s.worldLayer.add([pier, tubes, back, front]);
        this.pics = { pier, tubes, back, front };
    }

    // Where she is, in the world.
    point(a = this.at) {
        if (a.seg === 'base') return { x: this.cx + a.q, y: this.y5 - H.rise * a.b };
        if (a.seg === 'land') return { x: this.cx + a.q, y: this.land };
        const th = rad((H.sweep * a.u) / H.steps);
        return { x: this.cx + a.d * (H.c + H.rMid * Math.sin(th)), y: this.land - H.rise * a.u };
    }

    place() {
        const q = this.point(), p = this.s.player;
        p.x = q.x;
        p.y = q.y;
    }

    // ↑ at the foot (between the newels), ↓ at an arm's top. null: neither; else what the ship scene's `tryStairs` gives back.
    tryEnter(input) {
        const s = this.s, p = s.player, f = this.f;
        if (input.up && Math.abs(p.y - this.y5) < 4 && Math.abs(p.x - this.cx) <= H.entry) {
            const res = s.progress.flightPasses(f, true);
            if (!res.ok && f.lockSpec?.kind === 'block') s.world.story.onBlocked(f.lockSpec.id);
            if (!res.ok) return s.showLock(res);
            return this.enter({ seg: 'base', b: 0, q: clamp(p.x - this.cx, -H.baseHalf, H.baseHalf), way: 1, prefer: p.flipX ? -1 : 1 });
        }
        if (input.down && Math.abs(p.y - this.y6) < 4) {
            for (const d of [-1, 1]) {
                if (Math.abs(p.x - this.tops[d].x) >= PLAYER.stairsBoardReach) continue;
                const res = s.progress.flightPasses(f, false);
                return res.ok ? this.enter({ seg: 'arm', d, u: H.steps, way: -1, prefer: d }) : s.showLock(res);
            }
        }
        return null;
    }

    enter(at) {
        const s = this.s, p = s.player;
        s.mode = 'stairs';
        s.flight = this.f;
        p.body.enable = false;
        p.setDepth(s.DEPTH.onFrontStairs);
        this.at = at;
        this.place();
        this.show(0);
        return true;
    }

    // Off it: onto deck 5's floor at the foot, or onto deck 6's walk at an arm's top.
    leave(x, y) {
        const s = this.s, p = s.player;
        this.at = null;
        p.x = x;
        p.y = y;
        s.leaveLadderOrStairs();
    }

    // A step counter moved one way: held, at her pace; let go, on to the next whole step and no further.
    stepped(val, v, held, dt, max) {
        const next = val + v * H.stepsPerS * dt;
        if (held) return clamp(next, 0, max);
        const whole = v > 0 ? Math.ceil(val - 1e-6) : Math.floor(val + 1e-6);
        return v > 0 ? Math.min(next, whole) : Math.max(next, whole);
    }

    update(input, dt, time) {
        const s = this.s, a = this.at;
        // (A hit's reaction: she stays where she is while it plays, as on every staircase.)
        if (time < s.flinchUntil) return;
        let moving = 0;
        if (a.seg === 'base') {
            let v = input.up ? 1 : input.down ? -1 : 0;
            const held = !!v;
            if (!v && Math.abs(a.b - Math.round(a.b)) > 1e-3) v = a.way;
            if (v) {
                a.way = v;
                a.b = this.stepped(a.b, v, held, dt, H.base);
                moving = v;
                if (v < 0 && a.b <= 0) return this.leave(this.cx + a.q, this.y5);
                if (v > 0 && a.b >= H.base) Object.assign(a, { seg: 'land', b: 0 });
            }
        } else if (a.seg === 'land') {
            // ← and → across it and on up an arm; ↑ on up the arm on the side she faced; ↓ down the base steps (from
            // beside them, back to them first).
            let v = input.right ? 1 : input.left ? -1 : 0;
            if (!v && input.up) v = a.prefer;
            if (!v && input.down) {
                if (Math.abs(a.q) <= H.baseHalf) {
                    Object.assign(a, { seg: 'base', b: H.base, way: -1 });
                    return this.update(input, dt, time);
                }
                v = -Math.sign(a.q);
            }
            if (v) {
                a.prefer = v;
                a.q += v * H.walk * dt;
                moving = v;
                if (Math.abs(a.q) >= H.c) Object.assign(a, { seg: 'arm', d: Math.sign(a.q), u: 0, way: 1 });
            }
        } else {
            let v = input.up || (a.d > 0 ? input.right : input.left) ? 1 : input.down || (a.d > 0 ? input.left : input.right) ? -1 : 0;
            const held = !!v;
            if (!v && Math.abs(a.u - Math.round(a.u)) > 1e-3) v = a.way;
            if (v) {
                a.way = v;
                a.u = this.stepped(a.u, v, held, dt, H.steps);
                moving = v;
                if (v > 0 && a.u >= H.steps) return this.leave(this.tops[a.d].x, this.y6);
                if (v < 0 && a.u <= 0) Object.assign(a, { seg: 'land', q: a.d * (H.c - 0.01), prefer: -a.d });
            }
        }
        this.place();
        this.show(moving);
    }

    // Her picture: on the landing her run or her stand; on the steps her climb's frame by how far along a step she is.
    show(moving) {
        const s = this.s, p = s.player, a = this.at;
        if (a.seg === 'land') {
            if (moving) {
                p.setFlipX(moving < 0);
                s.pose('run', 0.6);
            } else s.pose('stand');
            return;
        }
        const up = a.way > 0, n = a.seg === 'base' ? a.b : a.u;
        const side = a.seg === 'arm' && a.u < H.turn;
        // (With a load in her hands, the same four climbs with her forearms level at her waist: `carry-stairs-...`; the load
        // at her fists, src/world/carry.js. A sheet without the clips: as on every staircase.)
        const pre = s.world?.carry ? 'carry-' : '';
        if (!s.herAnims?.[`${pre}stairs-up`]) {
            if (side) {
                p.setFlipX(up ? a.d < 0 : a.d > 0);
                if (moving) s.pose('run', 0.8); else s.pose('stand');
            } else s.pose(up ? 'back' : 'front');
            return;
        }
        const clip = pre + (side ? (up ? 'stairs-up' : 'stairs-down') : up ? 'stairs-up-away' : 'stairs-down-to');
        const along = up ? n : -n;
        const k = Math.floor((((along % 2) + 2) % 2) * 4 + 1e-6) % 8;
        s.idle = null;
        s.idleAt = s.time.now + IDLE.firstMs;
        p.anims.stop();
        p.setTexture('her', s.herAnims[clip][k]);
        p.setFlipX(side ? (up ? a.d < 0 : a.d > 0) : false);
    }

    state() {
        const a = this.at;
        return a ? { seg: a.seg, b: a.b ?? 0, q: a.q ?? 0, d: a.d ?? 0, u: a.u ?? 0, way: a.way } : null;
    }
}
