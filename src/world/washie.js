// "Washie, washie, happy, happy!" (plan-the-rest §7g; the user's and the player's own joke from the real ship: a crewman at the dining area's door by the
// lifts, offering to wash everyone's hands and singing it): Washie on deck 11, just inside the Garden Café's door from the pool
// deck, beside his sanitizer's stand (by the aft lifts, as he really was, until the room was mirrored the same day: she had met him going out). Nobody gets past
// him with dry hands. He is no obstacle: he never hits her and has no gag; she passes in front of him.
// - **Alone** he sways and sings into his spray bottle, facing us, his two lines over and over while she is within `near`.
// - **The first meeting** cannot be missed: the first time she comes to him with free hands, on her feet (from either side: she is always taken at the same
//   spot, forward of him), she holds her hands out, two squirts, she rubs them, both turn to us and wiggle, each with the whole line over the head, and her
//   hands sparkle as she goes: 4.4 s (`WASHIE.scene`), the GIF the user approved (docs/part-11-round-3/deck11/washie_scene.py). The flag `washie`.
// - **After that he never holds her**: standing still beside him with free hands, or E, is the duet again, ended at once by any key.
// - **Her dash** (or "Excuse me!"): he sings it louder, the whole line and his wiggle as she flies by (the user, 2026-12-14).
// - **A tangerine** that reaches him comes back washed: caught, two squirts, polished on his shirt, tossed back to her, glinting, the count as before; if she
//   has gone on meanwhile it is thrown after her and lies there, hers.
// - **The song stays in her head:** after the meeting, about one of her idles in four comes with "♪ washie, washie…" (the ship scene's `standStill`).
// - **Aloud** (the user, 2026-12-14: "some audio cue to the washie-washie singing"; 11BT, from their own recording of how he sang it, its voice made a younger man's:
//   assets/source/sound/washie/): once each time she comes near, from where she can hear it (not behind the shut door to the pool deck: as it opens), his bubbles
//   as long as he sings them; the two together in the duet; louder and quicker at her dash; its first half hummed over her idles. The rest of his rounds are the
//   bubbles alone. A key in the duet or a tangerine cuts his voice short.
// His pictures: tools/build_cafe.py, assets/source/people/washie-raw/; hers, `wash-hands` and `washie-wiggle`, are in her sheet.

import { WASHIE as C, PLAYER } from '../config.js';
import { sfx, WASHIE_TAKES } from '../sfx.js';
import { t } from '../lang.js';

// The frame of a schedule [[frame, ms], ...] at `T` ms, or null once it is over.
const at = (steps, T) => {
    for (const [f, ms] of steps) {
        if (T < ms) return f;
        T -= ms;
    }
    return null;
};
const BLUES = [0x8fd3ff, 0x4d9be6, 0xffffff];
const draw = i => [Math.abs(Math.sin(i * 12.9898) * 43758.5453) % 1, Math.abs(Math.sin(i * 78.233) * 12543.123) % 1];

export class Washie {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        world.washie = this;
        this.scene = s;
        this.def = def;                 // { x, y }
        const m = s.cache.json.get('cafe-meta');
        this.meta = m.washie;
        this.palm = m.palm;
        this.stand = s.add.image(def.x + C.stand, def.y, 'shipart', 'sanitizer-w20').setOrigin(0.5, 1).setDepth(D.props + 0.02);
        // (His cells have his feet on row 89 of 96.)
        this.img = s.add.image(def.x, def.y + 6, 'washie', this.meta.sing[0]).setOrigin(0.5, 1).setDepth(D.props + 0.03);
        this.fx = s.add.graphics().setDepth(D.player + 0.2);
        world.add([this.stand, this.img, this.fx]);
        this.pop = s.popups.make('speech', () => ({ x: def.x, y: def.y - 50, top: def.y - 60 }), 1);
        this.state = 'sing';            // sing, scene (the first meeting), duet, loud, wash
        this.k = 0;                     // ms in the state
        this.rounds = 0;                // how often he has sung his two lines since she came near
        this.aloud = false;             // whether he has sung them aloud since she came near
        this.voice = null;              // (his song while it sounds, to be cut short)
        // E beside him: the duet again. (Not at the pool deck's door forward of him, whose E opens it: `duet`, from and to, px from his middle.)
        const [from, to] = C.duet;
        world.things.push({ id: def.id, kind: 'washie', x: def.x + (from + to) / 2, y: def.y, route: 'inside', reach: (to - from) / 2, items: [], interact: () => this.duet() });
    }

    // Whether his song is heard beside her now (she does not hum it then: the ship scene's idles).
    get near() { return this.lines !== undefined || this.state !== 'sing'; }

    get met() { return this.world.progress.has('washie'); }

    show(clip, i, flip = false) {
        this.img.setFrame(this.meta[clip][i]).setFlipX(flip);
    }

    say(text, side = 0, quiet = false) {
        if (!text) this.pop.setVisible(false);
        else if (this.pop.text !== text || !this.pop.visible) {
            this.pop.setText(text, { side }).setVisible(true);
            if (!quiet) sfx.at(this.def.x, this.def.y).bubble();
        }
    }

    // His song aloud, whichever of the three; what sounded before it is cut short (`null`: only that).
    sing(name) {
        this.voice?.stop(0.08);
        this.voice = name ? sfx.at(this.def.x, this.def.y).hold('washie', name) : null;
    }

    // Whether nothing stands between his voice and her (the pool deck's door, shut), and the meeting, which has its own, is not about to begin.
    get heardNow() {
        const s = this.scene, d = this.def;
        return !s.soundscape.between({ x: d.x, y: d.y, route: 'inside' }) && (this.met || !this.herFree || Math.abs(s.player.x - d.x) > C.alone);
    }

    // Something else begins: his lines after it from the start, a pause first, quietly.
    rest() {
        this.slow = false;
        this.lines = 2 * C.line;
        this.rounds = Math.max(1, this.rounds);
        this.aloud = true;
    }

    // Her hands free, on her feet on his floor, hers to move.
    get herFree() {
        const s = this.scene, p = s.player;
        return s.mode === 'play' && s.route === 'inside' && !s.viewing && !s.holding && !this.world.carry && Math.abs(p.y - this.def.y) <= 1
            && (p.body.blocked.down || p.body.touching.down) && !s.crawling && !s.lungeSafe() && s.time.now > s.safeUntil;
    }

    update(dt, time) {
        const s = this.scene, p = s.player, d = this.def, ms = dt * 1000;
        this.fx.clear();
        if (Math.abs(p.x - d.x) > 900 || Math.abs(p.y - d.y) > 300) {
            if (this.pop.visible) this.say(null);
            return;
        }
        for (const url of Object.values(WASHIE_TAKES)) sfx.preload(url);
        this.k += ms;
        const dx = p.x - d.x, level = s.route === 'inside' && Math.abs(p.y - d.y) < 80;
        if (this.sparkAt !== undefined) this.sparkle();
        if (this.state === 'scene' || this.state === 'duet') return;            // (set by their own clock)
        if (!this.met && this.state === 'sing' && this.herFree && dx > -C.from && dx < C.to) {
            this.meeting();
            return;
        }
        if (this.state === 'loud') return void this.loud();
        if (this.state === 'wash') return void this.washing();
        // His song alone, his two lines over and over while she is near (the first round of a pass with the bubble's sound).
        this.show('sing', Math.floor(time / C.singMs) % 16);
        if (!level || Math.abs(dx) > C.again) {
            this.rounds = 0;
            this.aloud = false;
        }
        if (level && Math.abs(dx) < C.near) {
            // (Aloud, his lines are as long as he sings them.)
            const line = this.slow ? C.sung : C.line;
            // (Aloud once, his lines begun again with it: she has come within hearing.)
            if (!this.aloud && this.heardNow) {
                this.aloud = true;
                this.lines = 0;
                this.slow = true;
                this.sing('alone');
            } else if (this.lines === undefined) this.lines = 0;
            else if ((this.lines += ms) >= 2 * line + C.pause) {
                this.slow = false;
                this.lines = 0;
                this.rounds++;
            }
            this.say(this.lines < line ? t('washie.a') : this.lines < 2 * line ? t('washie.b') : null, 0, this.rounds > 0 || this.aloud);
        } else if (this.lines !== undefined) {
            this.lines = undefined;
            this.say(null);
        }
        // Standing still beside him: the duet again, once a stop.
        const vx = Math.abs(p.body.velocity.x), beside = dx > C.duet[0] && dx < C.duet[1], i = s.controls.state;
        if (vx > 20 || !beside) this.danced = false;
        if (this.met && this.herFree && beside && vx < 1 && !i.left && !i.right) {
            this.stillFor += ms;
            if (!this.danced && this.stillFor > C.still) this.duet();
        } else this.stillFor = 0;
    }

    // --- The first meeting: one clock, as in the approved GIF ---------------------------------------------------------------------

    meeting() {
        const s = this.scene, p = s.player, d = this.def, S = C.scene, spot = d.x - C.spot;
        const A = s.cache.json.get('her-meta').anims, pace = p.anims.timeScale, faced = p.flipX;
        this.state = 'scene';
        this.rest();
        this.say(null);
        s.mode = 'scripted';
        p.body.setVelocity(0, 0);
        p.body.enable = false;
        p.y = d.y;
        const mine = (clip, i) => {
            p.anims.stop();
            p.setTexture('her', A[clip][i]);
        };
        let T = 0, walked = Math.abs(p.x - spot) <= 2;
        const did = {};
        const once = (key, t0, fn) => { if (!did[key] && T >= t0) { did[key] = true; fn(); } };
        const end = () => {
            s.script = null;
            p.body.enable = true;
            p.body.reset(p.x, p.y);
            p.anims.timeScale = pace;
            p.setFlipX(faced);
            s.alert.setVisible(false);
            this.say(null);
            this.state = 'sing';
            this.danced = true;                 // (not the duet again until she has moved)
            this.sparkAt = s.time.now;
            s.mode = 'play';
            s.pose('stand');
            this.world.progress.setFlag('washie');
        };
        s.script = (dt) => {
            if (!walked) {
                // To her spot, forward of him (she may have come from aft, or over him in a jump).
                this.show('sing', Math.floor(s.time.now / C.singMs) % 16);
                const to = Math.sign(spot - p.x), step = C.walk * dt;
                p.setFlipX(to < 0);
                s.pose('run', C.walk / PLAYER.runSpeed);
                if (Math.abs(spot - p.x) > step) {
                    p.x += to * step;
                    return;
                }
                walked = true;
            }
            T += dt * 1000;
            p.x = spot;
            p.setFlipX(false);
            // She: her hands out, rubbed; then the wiggle.
            if (T < S.duet) mine('wash-hands', at(S.hands, T) ?? 20);
            else mine('washie-wiggle', at(S.wiggle, T - S.duet) ?? 16);
            // He: turned to her, the two squirts, his song, the wiggle.
            const sq = at(S.squirt, T - S.turn);
            if (T >= S.duet) this.show('wiggle', at(S.his, T - S.duet) ?? 1);
            else if (T >= S.turn && sq !== null) this.show('squirt', sq, true);
            else this.show('sing', Math.floor(T / C.singMs) % 16);
            S.puffs.forEach(([t0, len], i) => {
                once(`puff${i}`, t0, () => sfx.at(d.x, d.y).spritz());
                if (T >= t0 && T < t0 + len) this.mist(d.x - 24, d.y - 41, (T - t0) / len, -1);
            });
            once('line', S.duet, () => {
                s.alert.setText(t('washie.all'), { side: -1 }).setVisible(true);
                this.say(t('washie.all'), 1, true);
                this.sing('duet');
            });
            if (T >= S.end) end();
        };
    }

    // A squirt's fine mist from the nozzle at (x, y), `k` 0 to 1, going `dir`.
    mist(x, y, k, dir) {
        for (let i = 0; i < 26; i++) {
            const [a, c] = draw(i);
            if (c > 1.25 - k) continue;
            const r = Math.min(1, k * 2.2) * (2 + 13 * Math.sqrt(a)), off = (c - 0.5) * 0.95 * r;
            this.fx.fillStyle(BLUES[i % 3], 1).fillRect(Math.round(x + dir * r), Math.round(y + off + r * 0.35 + k * k * 4), 1, 1);
        }
    }

    // Her clean hands sparkle a moment as she goes.
    sparkle() {
        const s = this.scene, p = s.player, q = (s.time.now - this.sparkAt) / C.sparkMs;
        if (q >= 1.4) {
            this.sparkAt = undefined;
            return;
        }
        for (const [dx, up, d] of [[0, 30, 0], [9, 36, 0.25], [-8, 38, 0.45]]) {
            const u = (q - d) / 0.5;
            if (u < 0 || u > 1) continue;
            const z = u < 0.3 || u > 0.7 ? 1 : 2, x = Math.round(p.x) + (p.flipX ? -1 : 1) * (6 + dx), y = Math.round(p.y) - up;
            this.fx.fillStyle(0xffffff, 1).fillRect(x - z, y, 2 * z + 1, 1).fillRect(x, y - z, 1, 2 * z + 1);
        }
    }

    // --- The duet again: until any key, or its end ----------------------------------------------------------------------------------

    duet() {
        const s = this.scene, p = s.player, d = this.def, S = C.scene;
        if (!this.met || this.state !== 'sing' || !this.herFree) return false;
        const A = s.cache.json.get('her-meta').anims, pace = p.anims.timeScale, faced = p.flipX, side = p.x < d.x ? -1 : 1;
        this.state = 'duet';
        this.danced = true;
        this.rest();
        s.mode = 'scripted';
        p.body.setVelocity(0, 0);
        p.setFlipX(false);
        s.alert.setText(t('washie.all'), { side }).setVisible(true);
        this.say(t('washie.all'), -side, true);
        this.sing('duet');
        let T = 0;
        s.script = (dt) => {
            T += dt * 1000;
            const i = s.controls.state, f = at(S.wiggle, T);
            p.anims.stop();
            p.setTexture('her', A['washie-wiggle'][f ?? 16]);
            this.show('wiggle', at(S.his, T) ?? 1);
            const key = T > 120 && Object.entries(i).some(([k, v]) => v === true && /^(left|right|up|down)$|Pressed$/.test(k));
            if (f !== null && !key) return;
            if (key) this.sing(null);
            s.script = null;
            p.anims.timeScale = pace;
            p.setFlipX(faced);
            s.alert.setVisible(false);
            this.say(null);
            this.state = 'sing';
            s.mode = 'play';
            s.pose('stand');
        };
        return true;
    }

    // --- Her dash, her "Excuse me!" -------------------------------------------------------------------------------------------------

    heard() {
        if (this.state !== 'sing' || !this.world.hears(this.def.x, this.def.y)) return;
        this.state = 'loud';
        this.k = 0;
        this.rest();
        this.say(t('washie.all'), 0, true);
        this.sing('loud');
    }

    loud() {
        const f = at(C.loud, this.k);
        if (f === null) {
            this.say(null);
            this.state = 'sing';
        } else this.show('wiggle', f);
    }

    // --- A tangerine: washed, and tossed back ---------------------------------------------------------------------------------------

    offered(q) {
        const s = this.scene, d = this.def;
        if (this.state !== 'sing' || !s.loose.near(q, d.x, d.y - 29, 12, 34)) return false;
        this.found = q.found;
        this.fruit = s.loose.claim(q).setAngle(0).setDepth(this.img.depth + 0.002);
        this.from = { x: this.fruit.x, y: this.fruit.y };
        this.state = 'wash';
        this.k = 0;
        this.squirted = 0;
        this.rest();
        this.sing(null);
        this.left = s.player.x < d.x;               // (turned to her, whichever side she threw it from)
        sfx.at(d.x, d.y).take();
        return true;
    }

    washing() {
        const d = this.def, f = at(C.wash, this.k), side = this.left ? -1 : 1;
        if (f === null) {
            this.state = 'sing';
            this.say(null);
            return;
        }
        this.show('wash', f, this.left);
        if (!this.fruit) return;
        const hand = this.palm[f] ?? this.palm[3], x = d.x + side * (hand[0] - 48), y = d.y - (90 - hand[1]);
        // (From where it reached him to his palm in his first moment.)
        const u = Math.min(1, this.k / C.catchMs);
        this.fruit.setPosition(Math.round(this.from.x + (x - this.from.x) * u), Math.round(this.from.y + (y - this.from.y) * u));
        C.squirts.forEach((t0, i) => {
            if (this.k < t0) return;
            if (this.squirted === i) {
                this.squirted = i + 1;
                sfx.at(d.x, d.y).spritz();
            }
            const k = (this.k - t0) / C.squirtMs;
            if (k < 1) for (let j = 0; j < 12; j++) {
                const [a, c] = draw(j);
                if (c > 1.3 - k) continue;
                this.fx.fillStyle(BLUES[j % 3], 1).fillRect(d.x + side * (10 + Math.round(a * 8)), d.y - 43 + Math.round(c * 7 * Math.min(1, k * 2) + k * 2), 1, 1);
            }
        });
        this.say(this.k < 250 ? null : this.k < C.release - 500 ? t('washie.a') : t('washie.b'));
        if (this.k >= C.release) this.toss(side);
    }

    // Out of his hand: to her in a lob that comes down on her where she is by then; or, she gone from his floor or too far, thrown after her, loose.
    toss(side) {
        const s = this.scene, p = s.player, d = this.def, img = this.fruit, x0 = d.x + side * 18, y0 = d.y - 36, found = this.found;
        this.fruit = null;
        sfx.at(d.x, d.y).give();
        if (s.mode !== 'play' || s.route !== 'inside' || Math.abs(p.y - d.y) > 60 || Math.abs(p.x - d.x) > C.tossPx) {
            img.destroy();
            const way = Math.sign(p.x - d.x) || side;
            s.loose.throw(d.x + way * 18, y0, way * 90, -150, true, found);
            return;
        }
        const g = 400, ty = p.y - 34, tx0 = p.x, top = Math.max(14, Math.abs(p.x - x0) * 0.2), vy = -Math.sqrt(2 * g * (y0 - Math.min(y0, ty) + top));
        const T = (-vy + Math.sqrt(Math.max(0, vy * vy - 2 * g * (y0 - ty)))) / g;
        const glint = s.add.graphics().setDepth(p.depth + 0.06);
        this.world.add([glint]);
        img.setDepth(p.depth + 0.05);
        let u = 0;
        const fly = (time, delta) => {
            u = Math.min(T, u + delta / 1000);
            const tx = tx0 + (p.x - tx0) * u / T, x = Math.round(x0 + (tx - x0) * u / T), y = Math.round(y0 + vy * u + g * u * u / 2), z = Math.floor(u * 22) % 3;
            img.setPosition(x, y);
            glint.clear().fillStyle(0xffffff, 1).fillRect(x + 4 - z, y - 5, 2 * z + 1, 1).fillRect(x + 4, y - 5 - z, 1, 2 * z + 1);
            if (u < T) return;
            s.events.off('update', fly);
            if (found) s.save.spilled = s.save.spilled.filter(id => id !== found);
            s.gainTangerine(x, y);
            img.destroy();
            glint.destroy();
        };
        s.events.on('update', fly);
    }

    // (For the playtests.)
    now() {
        return { state: this.state, k: Math.round(this.k), says: this.pop.visible ? this.pop.text : null, met: this.met, fruit: !!this.fruit,
                 frame: this.img.frame.name, flip: this.img.flipX };
    }
}
