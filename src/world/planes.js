// Deck 9's cadets throwing paper planes (part 11's deck 9, item 8, P; the user, 2026-12-12: SA): two off-duty cadets in
// their doorways in the officers' corridor, he at about 44 m facing aft (his back cut at his door's left edge, as deck 6's
// kid), she at about 52 m facing forward, leaning out over her door's left jamb (the user: "The door cannot be mirrored"),
// each door ajar as the game draws it. They throw in turns (SW): from the hand at the pocket the plane out, the throw, the
// hand back to the pocket (the user: "stop their hand at their pocket. Make them take out the plane at the start of their
// next throw"); the plane (UI) glides from the hand down to the floor short of the other's door, on along its own curve
// until 2 px lower ("continue its path"), lies a second and is gone ("Be gone after a second"). They are out of her way;
// only a plane in flight is. At her head it tangles in her hair (SZ, scenario 44, her own clip); lower she just sits down
// (10f; the user: "Anything lower just sit her down"). In her dash a plane passes her; they duck back in and peek out after
// a few seconds, the throws waiting (TC). A tangerine near them: the nearer stops a moment to look at it (TF). Their pictures:
// the people's `cadet_m`, `cadet_f` (assets/source/people/cadets-raw/).

import { PLANES as C } from '../config.js';
import { sfx } from '../sfx.js';

const nearby = (s, d) => Math.abs(s.player.x - d.x) < 900 && Math.abs(s.player.y - d.y) < 300;
const here = (s, d) => s.route === 'inside' && s.mode === 'play' && Math.abs(s.player.y - d.y) < 100;
// Her gag's frame 9: the plane in her hand, its top-left from her picture's origin (her middle, her feet), facing aft.
const HELD = [12, -42];

export class PaperPlanes {
    constructor(world, def) {
        const s = world.scene;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x (the middle), y, doors: [px, px] (his, hers: near which cabin door each stands) }
        this.people = ['cadet_m', 'cadet_f'].map((who, i) => {
            const p = world.people.add({ id: `${def.id}_${i + 1}`, who, x: def.doors[i], y: def.y, route: 'inside', face: i ? -1 : 1,
                                         layer: 'back', owned: true, dy: -1 });
            // (Both washed 20%, in their doorways too: the user, 2026-12-13, UQ "Both washed 20%"; he was in full colour as a
            // figure cut to a doorway, she washed 35%. `washInDoor`: src/highlight.js `inHerWay`; `washOwn`, its level.)
            if (p) Object.assign(p, { touch: null, washInDoor: true, washOwn: C.wash });
            return p;
        });
        this.planes = [];
        this.turn = 0;              // whose throw: 0 his, 1 hers
        this.phase = 'wait';
        this.k = 0;
        this.waitMs = C.lullMs;
        this.doors = null;
    }

    // Their cabin doors as the corridor drew them, ajar for good; their places in them.
    find() {
        const s = this.scene, d = this.def;
        const drawn = (s.cabinDoorsDrawn ?? []).filter(o => Math.abs(o.y - d.y) < 4);
        if (!drawn.length) return false;
        this.doors = d.doors.map(x => drawn.slice().sort((a, b) => Math.abs(a.x - x) - Math.abs(b.x - x))[0]);
        this.doors.forEach(t => t.img.setFrame(t.frame.replace('-bg', '-ajar-bg')));
        const [hm, hf] = this.doors.map(t => t.img.x);
        const [m, f] = this.people;
        if (m) {
            m.x = this.homeM = hm + C.him;
            m.dir = 1;
            this.world.people.doorway(m, hm + C.edge, hm + 80, d.y - 90, d.y + 2);
            this.world.people.place(m);
        }
        if (f) {
            f.x = this.homeF = hf + C.her;
            f.dir = -1;
            this.world.people.place(f);
        }
        this.edgeM = hm + C.edge;
        this.edgeF = hf;
        return true;
    }

    // In her dash they duck back in (TC): the throws wait.
    dashed() {
        this.duck();
    }

    duck() {
        const time = this.scene.time.now;
        if (time < (this.duckUntil ?? 0)) return;
        this.duckUntil = time + C.duckMs;
        sfx.at(this.def.x, this.def.y).oh();
    }

    heard() {
        if (this.world.hears(this.def.x, this.def.y)) this.duck();
    }

    lunged() {
        this.duck();
    }

    // A tangerine come near one of them: the nearer stops a moment to look (TF); it stays where it is.
    offered(t) {
        const s = this.scene;
        if (!this.doors || t.route !== 'inside' || t.lookedAt) return false;
        const i = this.people.map(p => p ? Math.abs(t.img.x - p.x) : Infinity).reduce((a, b, j, all) => (b < all[a] ? j : a), 0);
        const p = this.people[i];
        if (!p || Math.abs(t.img.x - p.x) > 60 || Math.abs(t.img.y - this.def.y) > 70) return false;
        t.lookedAt = true;
        p.lookUntil = s.time.now + C.lookMs;
        return false;
    }

    update(dt, time) {
        const s = this.scene, d = this.def;
        if (!nearby(s, d)) return;
        if (!this.doors && !this.find()) return;
        const ms = dt * 1000;
        // (In her dash past their doors they duck back in, TC.)
        if (s.lungeSafe() && here(s, d) && this.people.some(p => p && Math.abs(s.player.x - p.x) < 90)) this.duck();
        this.flyPlanes(ms, time);
        // (A plane is drawn over her layer: only while she is on its deck, or it shows through the floors.)
        const onDeck = Math.abs(s.player.y - d.y) < 100;
        for (const pl of this.planes) pl.img.setVisible(onDeck);
        // Ducked in at her dash: slid back behind their doors' edges, peeking out again as it ends.
        const duck = time < (this.duckUntil ?? 0) ? Math.min(1, (this.duckUntil - time) / 300, (time - (this.duckUntil - C.duckMs)) / 200) : 0;
        const [m, f] = this.people;
        this.k += ms;
        let frames = [null, null];
        if (this.phase === 'wait') {
            const looking = this.people.some(p => p && time < (p.lookUntil ?? 0));
            if (this.k >= this.waitMs && !this.planes.length && duck === 0 && !looking) {
                this.phase = 'throw';
                this.k = 0;
                this.released = false;
            }
        }
        if (this.phase === 'throw') {
            const p = this.people[this.turn], A = p.meta.anims.throw, pocket = C.pocket[p.who];
            const seq = this.seq ??= {};
            const order = seq[p.who] ??= [...Array(A.length).keys()].slice(pocket + 1).concat([...Array(pocket + 1).keys()]);
            const n = Math.floor(this.k * C.fps / 1000);
            if (n >= order.length) {
                this.phase = 'wait';
                this.k = 0;
                this.waitMs = C.lullMs;
                this.turn = 1 - this.turn;
            } else {
                frames[this.turn] = A[order[n]];
                if (!this.released && order[n] === C.releaseFrame) {
                    this.released = true;
                    this.launch(p);
                }
            }
        }
        for (const [i, p] of [m, f].entries()) {
            if (!p) continue;
            const A = p.meta.anims.throw;
            p.sprite.anims.stop();
            p.sprite.setFrame(frames[i] ?? A[C.pocket[p.who]]);
            const home = i ? this.homeF : this.homeM;
            p.x = home + (i ? 1 : -1) * Math.round(C.duckPx * duck);
            this.world.people.place(p);
            // (Hers is cut at her door's leaf as she ducks in: only what is still in the gap or out over its jamb shows.)
            if (i === 1) {
                if (duck > 0) this.world.people.doorway(p, this.edgeF - 40, this.edgeF + 12, d.y - 90, d.y + 2);
                else if (p.door) {
                    p.door = null;
                    p.sprite.setCrop();
                }
            }
            p.blocking = false;
        }
    }

    // A plane let go: from the hand to the floor short of the other's door.
    launch(p) {
        const s = this.scene, d = this.def;
        const x0 = p.x + p.dir * C.release[0], y0 = d.y + 1 - C.release[1];
        const other = p.dir > 0 ? this.doors[1].img.x : this.doors[0].img.x + this.doors[0].img.width;
        const x1 = other - p.dir * C.land;
        const img = s.add.image(x0, y0, 'paper-plane').setOrigin(0.5).setFlipX(p.dir < 0).setDepth(s.DEPTH.player + 0.02);
        this.world.add([img]);
        this.planes.push({ img, x0, y0, x1, y1: d.y + 1 - img.height / 2, dir: p.dir, t: 0, lie: 0 });
        sfx.at(p.x, d.y).swish();
    }

    // Each plane along its curve (y by its share of the way to the power 1.3), on until 2 px lower than the floor's line it
    // was aimed at; lying a second; gone. In flight it meets her.
    flyPlanes(ms, time) {
        const s = this.scene, her = s.player, d = this.def;
        for (const pl of this.planes.slice()) {
            if (pl.lie) {
                pl.lie += ms;
                if (pl.lie > C.lieMs) this.drop(pl);
                continue;
            }
            pl.t += ms;
            const fe = ((pl.y1 + 2 - pl.y0) / (pl.y1 - pl.y0)) ** (1 / 1.3);
            const f = Math.min(pl.t / (pl.fall ? C.fallMs : C.flyMs), fe);
            pl.img.setPosition(pl.x0 + (pl.x1 - pl.x0) * f, pl.y0 + (pl.y1 - pl.y0) * f ** 1.3);
            if (f >= fe) {
                pl.lie = 1;
                sfx.at(pl.img.x, d.y).plop();
                continue;
            }
            if (!pl.fall && here(s, d) && this.meets(pl)) {
                if (s.lungeSafe()) continue;                 // in her dash it passes her
                const head = pl.img.y <= her.body.top + C.head;
                this.drop(pl);
                s.scareContact(pl.img.x, head ? 'planeHead' : 'plane', { vx: pl.dir * 160, dir: pl.dir, ride: head ? this.ride(pl.dir) : null });
            }
        }
    }

    meets(pl) {
        const b = this.scene.player.body, img = pl.img;
        return img.x + img.width / 2 > b.left && img.x - img.width / 2 < b.right && img.y + img.height / 2 > b.top && img.y - img.height / 2 < b.bottom;
    }

    drop(pl) {
        pl.img.destroy();
        this.planes.splice(this.planes.indexOf(pl), 1);
    }

    // Her gag (44): her own clip, facing where the plane came from; from its frame 10 the plane falls from her hand to the
    // floor, lies a second and is gone, as the others.
    ride(dir) {
        const s = this.scene, d = this.def;
        let pic = null;
        return {
            play: (done) => {
                const p = s.player, face = dir > 0 ? -1 : 1;
                pic = s.add.sprite(p.x, p.y, 'her').setOrigin(p.originX, p.originY).setFlipX(face < 0).setDepth(p.depth);
                s.worldLayer.add(pic);
                pic.play('her-plane-hair');
                pic.on('animationupdate', (anim, frame) => {
                    if (frame.index !== 13 || this.fell) return;
                    this.fell = true;
                    const x = pic.x + face * HELD[0] + (face > 0 ? 0 : -15), y = pic.y + HELD[1];
                    const img = s.add.image(x + 7, y + 6, 'paper-plane').setOrigin(0.5).setFlipX(face > 0).setDepth(s.DEPTH.player + 0.02);
                    this.world.add([img]);
                    this.planes.push({ img, x0: img.x, y0: img.y, x1: img.x + face * 6, y1: d.y + 1 - img.height / 2, dir: face, t: 0, lie: 0,
                                       fall: true });
                });
                pic.once('animationcomplete-her-plane-hair', () => {
                    this.fell = false;
                    done();
                });
            },
            show: () => {
                pic?.destroy();
                pic = null;
            },
        };
    }

    // (For the tests.)
    state() {
        return { phase: this.phase, turn: this.turn, planes: this.planes.map(pl => ({ x: pl.img.x, y: pl.img.y, lie: pl.lie })),
                 duck: this.scene.time.now < (this.duckUntil ?? 0), doors: this.doors?.map(t => t.img.x) ?? null,
                 people: this.people.map(p => p && { x: p.x, dir: p.dir, frame: p.sprite.frame.name }) };
    }
}
