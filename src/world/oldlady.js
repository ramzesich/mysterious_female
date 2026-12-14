// Deck 12's old lady on her lounger across the walk (population: `npc_oldlady`; made again from scratch with everything she does, the user,
// 2026-12-14: docs/part-11-round-3-log.md, "1b, the cocktail"; her sheet tools/build_oldlady.py). She reads, turning a page now and then;
// glares at whoever comes near; has her mojito off Bumbusik's tray, gives her her book for it and falls asleep (E, `mojito`); at Bumbot's leap
// in the horn's scene she is up off the lounger and away, barefoot, and leaves her things (`leaves`, its clock the horn's, src/world/horn.js).
//
// **Nobody passes her until then:** an invisible wall the lounger's length, to the sky (the user: "We cannot jump over, dash through, or pass in
// any other way"; what it shuts and the ways round it: the log). It lets Bumbusik in for the mojito alone. A thrown tangerine goes by the
// wall and bounces off the old lady, back to the side it came from, so that it is never left behind it (`offered`).

import { OLDLADY as C } from '../config.js';
import { sfx } from '../sfx.js';

const M = 48;

export class OldLady {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;
        this.meta = s.cache.json.get('oldlady-meta');
        // The ship's standard lounger, as the two forward of it (the user); her things by it, hers until she runs and left there for good:
        // her canvas bag and her handbag at its head, her teal duffel past her parasol at its foot (tools/build_horn.py).
        const put = (dx, key, dz) => s.add.image(def.x + dx, def.y, key).setOrigin(0.5, 1).setDepth(D.props + dz);
        const bed = s.add.image(def.x, def.y, 'shipart', 'sunlounger-long-w20').setOrigin(0.5, 1).setDepth(D.props + 0.03);
        const items = [bed, put(-54, 'lady-bag', 0.06), put(-79, 'lady-handbag', 0.06), put(74, 'lady-duffel', 0.02)];
        world.add(items);
        world.things.push({ id: 'prop_sunbed', x: def.x, y: def.y, route: 'inside', items });
        // Her book where it falls as she runs, if it was not given yet; the world's own lies there once the horn's scene is over (`book_8`,
        // tools/population.py).
        this.book = put(C.lies[0], 'oldlady-book-lying', 0.04).setY(def.y - C.lies[1]).setVisible(false);
        this.pic = s.add.sprite(def.x, def.y + this.meta.h - this.meta.floor, 'oldlady', 0).setOrigin(0.5, 1).setDepth(D.props + 0.05);
        world.add([this.book, this.pic]);
        const zone = s.add.zone(def.x, def.y, def.half * 2, def.tall).setOrigin(0.5, 1);
        s.physics.add.existing(zone, true);
        // (`hers`: a wall for Bumbusik alone, not for a tangerine: src/world/tangerine.js.)
        this.block = { id: 'blk_oldlady', x: def.x, y: def.y, route: 'inside', items: [], zone, until: 'flag:horn', hers: true };
        world.things.push(this.block);
        world.solids.push(this.block);
        this.show('read', 0);
        this.page = s.time.now + 2500;
        this.zAt = 0;
        this.glaring = false;
        this.busy = false;          // in a scene of her own (the mojito, the horn's)
    }

    get lady() { return this.world.people.byId.npc_oldlady; }
    get P() { return this.world.progress; }

    show(clip, i) {
        const a = this.meta.anims[clip];
        this.clip = clip;
        this.at = Math.max(0, Math.min(a.length - 1, i));
        this.pic.setFrame(a[this.at]);
    }

    // A clip from its start, `ms` a frame (`back`: the same frames from where it is back to its first; `each(i)` as each shows): a promise.
    play(clip, ms, { back = false, each = null } = {}) {
        this.run?.done();
        const i = back ? this.at : 0, r = this.run = { clip, ms, way: back ? -1 : 1, i, t: 0, each };
        r.over = new Promise(done => { r.done = done; });
        this.show(clip, i);
        each?.(i);
        return r.over;
    }

    step(dt) {
        const r = this.run;
        if (!r) return;
        r.t += dt * 1000;
        while (this.run === r && r.t >= r.ms) {
            r.t -= r.ms;
            r.i += r.way;
            if (r.i < 0 || r.i >= this.meta.anims[r.clip].length) {
                this.run = null;
                r.done();
                return;
            }
            this.show(r.clip, r.i);
            r.each?.(r.i);
        }
    }

    update(dt, time) {
        const s = this.scene, p = s.player, d = this.def, L = this.lady;
        // (The people's own picture of her is the old one: its place, her wish and what is asked of her are all that is kept of it.)
        L?.sprite.setAlpha(0);
        this.pic.setVisible(!!L?.on || this.busy);
        if (this.P.has('horn')) this.book.setVisible(false);
        if (!L?.on) return;
        this.step(dt);
        if (this.busy || this.run || Math.abs(p.x - d.x) > 900 || Math.abs(p.y - d.y) > 320) return;
        if (this.P.has('lady')) {
            // Asleep: a breath, and another; a "z" off her hat.
            this.play('doze', C.dozeMs);
            if (time > this.zAt) {
                this.zAt = time + 1500;
                if (this.snored = !this.snored) sfx.at(L.x, d.y).snore();       // (every other "z")
                const z = s.add.text(d.x + C.z[0], d.y - C.z[1], 'z', { fontFamily: 'Verdana, sans-serif', fontSize: '8px', fontStyle: 'bold', color: '#4d65b4', resolution: 4 })
                    .setOrigin(0.5).setDepth(s.DEPTH.fx);
                this.world.add([z]);
                s.tweens.add({ targets: z, x: z.x + 10, y: z.y - 18, alpha: 0, scale: 1.6, duration: 1400, onComplete: () => z.destroy() });
            }
            return;
        }
        const close = s.route === 'inside' && Math.abs(p.y - d.y) < 60 && Math.abs(p.x - d.x) < C.near * M;
        if (close !== this.glaring) {
            this.glaring = close;
            if (close) sfx.at(L.x, L.y).grumble();
            this.play('look', C.lookMs, { back: !close });
            this.page = time + 2500;
        } else if (!close && time > this.page) {
            this.page = time + Phaser.Math.Between(...C.pageEvery);
            this.play('read', C.readMs, { each: i => { if (i === 3) sfx.at(L.x, L.y).page(); } });
        } else if (!close && this.clip !== 'read') this.show('read', 0);
    }

    // E at her with her mojito (from Topsiders' bar, deck 11): she gets up to her for it, the wall open to her alone, and is back on her own
    // side of it at the end, whichever that was.
    mojito() {
        const s = this.scene, w = this.world, p = s.player, d = this.def, L = this.lady, story = w.story;
        const side = p.x < d.x ? -1 : 1, glass = w.carryBox.items.at(-1);
        this.busy = true;
        L.state = 'acting';
        this.wall(false);
        w.cut(async () => {
            // (Her book up again, then down in her lap; Bumbusik by her knees meanwhile, the tray where her hand reaches.)
            const back = this.glaring ? this.play('look', C.lookMs * 0.8, { back: true }) : this.run?.over;
            this.glaring = false;
            await Promise.all([back, story.stepTo(d.x + C.stand, true)]);
            // (The glass in her hand is her clip's from the frame her fingers are at it: the tray's own put out of sight.)
            await this.play('take', C.takeMs, { each: i => { if (i === C.taken) { glass.setScale(0); sfx.give(); } } });
            for (const sip of ['sip', 'sip2']) {
                await this.play(sip, C.sipMs, { each: i => { if (i === 4) sfx.at(L.x, L.y).sip(); } });
                await w.wait(C.sighMs);
            }
            const heart = s.add.text(d.x + C.z[0], d.y - C.z[1] - 4, '♥', { fontFamily: 'Verdana, sans-serif', fontSize: '9px', color: '#e83b3b', resolution: 4 }).setOrigin(0.5).setDepth(s.DEPTH.fx);
            w.add([heart]);
            sfx.at(L.x, L.y).aah();
            s.tweens.add({ targets: heart, y: heart.y - 16, alpha: 0, duration: 1000, onComplete: () => heart.destroy() });
            // The empty glass back on the tray; a step back, clear of the book.
            await this.play('back', C.takeMs);
            glass.setTexture('mojito-empty').setScale(1);
            sfx.at(p.x, p.y).clink();
            this.show('give', 0);
            await this.stepBack(d.x + C.clear);
            await this.play('give', C.takeMs);
            await w.wait(C.offerMs);
            // Her book, the eighth (the user, 2026-12-14): her tray away, both hands for it.
            w.carryBox.give();
            s.pose('stand');
            this.show('nod', 0);
            const book = s.add.image(d.x + C.book[0], d.y - C.book[1], 'oldlady-book').setOrigin(0.5, 1).setDepth(s.DEPTH.player + 0.05);
            w.add([book]);
            sfx.at(L.x, L.y).give();
            await w.tween({ targets: book, x: p.x, y: p.y - 40, duration: 420, ease: 'Sine.easeInOut' });
            await w.received(book, '@book-8');
            await new Promise(done => w.giveBook(8, done));
            // (Round her head end, if that was the side she came from.)
            if (side < 0) await story.stepTo(d.x - d.half - C.out, false);
            else p.x = Math.max(p.x, d.x + d.half + C.out);
            p.body.reset(p.x, p.y);
            this.wall(true);
            sfx.done();
            this.P.setFlag('lady');
            L.state = 'idle';
            // She falls asleep in her own time, Bumbusik free.
            this.play('nod', C.nodMs, { each: i => { if (i === 6) sfx.at(L.x, L.y).yawn(); } }).then(() => { this.busy = false; });
        });
        return true;
    }

    // A step back, her face to the old lady: her carrying walk the other way round.
    async stepBack(x) {
        const s = this.scene, p = s.player;
        p.anims.playReverse('her-carry-run');
        p.anims.timeScale = 0.5;
        await this.world.tween({ targets: p, x, duration: Math.abs(x - p.x) * 14 });
        s.pose('stand');
    }

    wall(up) {
        this.block.zone.aside = !up;
        this.block.zone.body.enable = up;
    }

    // The horn's scene, `T` ms from her start (src/world/horn.js): up off the lounger with a fright, out of her sleep or with her book in the
    // air, onto her feet, and away forward; her book left lying where she lay.
    leaves(T) {
        const d = this.def, clip = this.P.has('lady') ? 'updoze' : 'upread', n = this.meta.anims[clip].length, i = Math.floor(T / C.upMs);
        this.run = null;
        this.busy = true;
        if (i < n) {
            this.show(clip, i);
            this.pic.setX(d.x);
        } else {
            const u = T - n * C.upMs;
            this.show('hurry', Math.floor(u / C.hurryMs) % this.meta.anims.hurry.length);
            this.pic.setX(Math.round(d.x + C.off - u / 1000 * C.hurry));
        }
        this.book.setVisible(i >= C.leftAt && clip === 'upread');
    }

    // Out of the picture for good.
    gone() {
        this.run = null;
        this.busy = false;
        this.pic.setVisible(false);
    }

    // A tangerine thrown at her (the user, 2026-12-14: "A tangerine bounces off (if it would roll past we wouldn't be able to collect it)"): off the
    // lounger's end along the floor, off her in the air, down again on the side it came from, clear of the wall.
    offered(tn) {
        const s = this.scene, d = this.def, img = tn.img, b = img.body;
        if (!this.lady?.on || tn.route !== 'inside' || tn.resting || !b?.enable || Math.abs(img.y - d.y) > 160) return false;
        const dx = img.x - d.x;
        if (Math.abs(dx) > d.half + 4) { tn.ladySide = Math.sign(dx); tn.ladyIn = false; return false; }
        const side = tn.ladySide ??= Math.sign(s.player.x - d.x) || 1, up = d.y - img.y, g = s.physics.world.gravity.y;
        // (A lob that would go over her, to the far side of the wall, comes down on her: its rise shortened as it comes to her.)
        if (!tn.ladyIn) {
            tn.ladyIn = true;
            const [to, at] = side > 0 ? C.body.lobAft : C.body.lobFore, t = (d.x + to - img.x) / b.velocity.x;
            if (up > 16 && t > 0 && up - b.velocity.y * t - g * t * t / 2 > at + 4) b.velocity.y = (up - at - g * t * t / 2) / t;
        }
        const tall = dx < C.body.chest ? C.body.head : dx < C.body.knees ? C.body.lap : C.body.legs;
        if (Math.abs(dx) > C.body.reach || up > tall || (b.velocity.x * side > 0 && b.velocity.y < 0)) return false;
        const v = up < 12 ? 70 : 150;
        const air = (v + Math.sqrt(v * v + 2 * g * Math.max(0, up - 4))) / g;
        b.setVelocity((d.x + side * (d.half + C.fruitOut) - img.x) / air, -v);
        sfx.at(img.x, d.y).thump();
        return false;
    }

    // (For the tests.)
    state() {
        return { clip: this.clip, at: this.at, busy: this.busy, glaring: this.glaring, visible: this.pic.visible, x: this.pic.x,
                 book: this.book.visible, wall: this.block.zone.body.enable };
    }
}
