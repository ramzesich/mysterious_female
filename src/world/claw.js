// The Arcade's claw machine (deck 7; the user's play-test, 7, 2026-12-09): a mini game on a close-up of the machine
// (IG, IS), its toy car the prize (in the feather toy's old place on Entourage's air hockey table: the user). E at the
// machine opens the screen (no plate: the user, "The controls are quite intuitive");
// ← → steer the trolley along its rail, the claw hanging under it rocking as a pendulum (the user: "it should rock left and
// right a little bit, according to physics"); E or Space drops it (IJ): down until its prongs meet what is under them,
// shut, up. Aim plus the claw's luck (IO): squarely over the car it is caught, and she steers it to the drop box herself and
// opens the claw there with E (the user, 2026-12-09: "I don't want it to go to the drop box automatically. I want the player to
// have to move the claw to the drop box. The toy car can fall on way sometimes"): the weak claw lets go of it on the way now and
// then, never more than twice running (IP: free goes, as many as she likes); E anywhere else drops it there; a little off,
// it grips the car and the car slips out on the way up; a plush is lifted and always slips back onto its spot (the user:
// "Only the toy car could be dropped in the drop box"). The car falls behind the box's front pane and down through its
// bottom band; the screen closes and the car's own close-up shows, as any find (IV). The machine stays playable, the car gone.
// The screen is one canvas drawn each frame (tools/build_claw.py's pieces, `claw` json), at 2 of the game's px to one of its own.
// In the world the machine is its own picture, washed as the Arcade's machines, pulsing by its full twin where E would play
// it (the highlight's own target, `thing:<id>`; src/highlight.js itself is not touched).
import { CLAW, VIEW } from '../config.js';
import { sfx } from '../sfx.js';

const KEEP = 'keep:cat:car';
const DT = 1 / 60;

export class ClawMachine {
    constructor(world, def) {
        const s = world.scene;
        this.world = world;
        this.scene = s;
        this.def = def;
        this.L = s.cache.json.get('claw');
        this.ok = !!this.L && s.textures.exists('claw-world') && s.textures.exists('claw-cabinet');
        if (!this.ok) return;
        const d = s.DEPTH.decor + 0.1;
        this.pic = s.add.image(def.x, def.y, 'claw-world').setOrigin(0.5, 1).setDepth(d);
        this.full = s.add.image(def.x, def.y, 'claw-world-full').setOrigin(0.5, 1).setDepth(d + 0.001).setAlpha(0);
        world.add([this.pic, this.full]);
        this.thing = { id: def.id, x: def.x, y: def.y, route: 'inside', reach: CLAW.reach, items: [], interact: () => this.open() };
        world.things.push(this.thing);
        this.p = 0;
        this.since = 0;
        this.screen = null;
        this.slips = 0;                 // aimed catches the claw let go of, running
    }

    get won() { return this.world.save.keeps.includes(KEEP); }

    // --- In the world: its pulse where E would play it --------------------------------------------------------------
    update(dt, time) {
        if (!this.ok) return;
        const s = this.scene, at = !this.screen && s.highlight?.last === `thing:${this.def.id}`;
        if (at) {
            if (!this.pulsing) { this.pulsing = true; this.since = time - (Math.acos(1 - 2 * Math.min(this.p, 1)) / (2 * Math.PI)) * CLAW.pulse; }
            this.p = (1 - Math.cos(2 * Math.PI * (time - this.since) / CLAW.pulse)) / 2;
        } else {
            this.pulsing = false;
            this.p = this.screen ? 0 : Math.max(0, this.p - dt / CLAW.settle);
        }
        this.full.setAlpha(this.p).setVisible(this.pic.visible);
    }

    // --- The screen --------------------------------------------------------------------------------------------------
    open() {
        const s = this.scene, w = this.world;
        if (!this.ok || s.viewing || w.carry || s.holding || this.screen) return false;
        // (No plate: "remove the hint. The controls are quite intuitive", the user, 2026-12-09.)
        w.cut(async () => {
            if (await this.play() === 'won') await this.collect();
        });
        return true;
    }

    // The screen until she leaves it (Esc or B, between goes) or the car is won.
    play() {
        const s = this.scene, L = this.L, sc = CLAW.scale;
        return new Promise(resolve => {
            s.viewing = true;
            const [W, H] = L.size;
            if (s.textures.exists('claw-screen')) s.textures.remove('claw-screen');
            const tex = s.textures.createCanvas('claw-screen', W, H);
            const dim = s.add.rectangle(0, 0, VIEW.width, VIEW.height, 0x0d0b14, CLAW.dim).setOrigin(0);
            const img = s.add.image(Math.round(VIEW.width / 2), Math.round(VIEW.height / 2), 'claw-screen').setScale(sc);
            s.uiLayer.add([dim, img]);
            s.tweens.add({ targets: [dim, img], alpha: { from: 0, to: 1 }, duration: 220 });
            const car = s.textures.get('claw-car').getSourceImage();
            this.screen = {
                tex, dim, img, resolve, opened: s.time.now, acc: 0,
                // the trolley's middle and speed; the cable's length; the claw's angle and its turning speed
                x: L.chute, v: 0, len: CLAW.rest, th: 0, w: 0,
                phase: 'idle', t: 0, state: 'open', button: 0,
                car: this.won ? null : { x: L.car - car.width / 2, y: L.floor - car.height + 1, w: car.width, h: car.height, held: false, vy: 0 },
                plush: null,             // { name, x, y, home: [x, y], held, vy } the plush lifted or falling back
                grab: null,              // what the claw has hold of: 'car', 'plush' or null
                dx: 0, dy: 0,            // where it is held from the claw's hub
                letGo: null,             // px of the trolley's travel with an aimed car before the weak claw lets go of it
                goal: 0, chuteIn: false, done: null,
            };
            this.motor = null;
            this.listen = () => this.tick();
            s.events.on('postupdate', this.listen);
            this.draw();
        });
    }

    close() {
        const s = this.scene, S = this.screen;
        if (!S) return;
        s.events.off('postupdate', this.listen);
        this.motor?.stop(0.05);
        this.motor = null;
        this.screen = null;
        s.tweens.add({ targets: [S.dim, S.img], alpha: 0, duration: 180, onComplete: () => {
            S.dim.destroy();
            S.img.destroy();
            s.viewing = false;
            S.resolve(S.state);
        } });
    }

    // Out of the screen with the car won: she steps to the machine's prize door, faces it and leans to it (her `reach`), and
    // the car is hers: its close-up and its count, as any find (world.take's way for a keep). (The user, 2026-12-09: "Then, in
    // the game world, she leans to it, and then the popup shows".)
    async collect() {
        const s = this.scene, w = this.world, her = s.player, door = this.def.x + this.L.worldDoor;
        const at = door + CLAW.leanFrom;
        if (Math.abs(at - her.x) > 1) {
            her.setFlipX(at < her.x);
            s.pose('run', 0.6);
            await w.tween({ targets: her, x: at, duration: Math.abs(at - her.x) / 0.08 });
        }
        her.body.reset(at, this.def.y);
        her.setFlipX(true);
        s.herClip('her-reach');
        await new Promise(resolve => her.once('animationcomplete', resolve));
        await w.wait(CLAW.leanHold);
        if (!this.won) {
            s.hud?.expect('cat');
            w.save.keeps.push(KEEP);
            w.sparkle?.(door, this.def.y - 8, 0xf9c22b);
            sfx.take();
            await new Promise(resolve => w.closeup('car', () => { s.hud?.release('cat'); resolve(); }));
        }
        s.pose('stand');
    }

    // Each frame while the screen shows: her keys, the machine stepped at 60 a second, the picture.
    tick() {
        const s = this.scene, S = this.screen, i = s.controls.state;
        if (!S) return;
        const free = S.phase === 'idle', ready = s.time.now - S.opened > CLAW.escapeAfter;
        if (free && !S.grab && i.escapePressed && ready) return this.close();
        if (free && (i.activatePressed || i.jumpPressed) && ready) {
            // with the car in it, E opens the claw where it is: over the box, down the chute; elsewhere, onto the floor
            if (S.grab === 'car') this.slip();
            else this.drop();
        }
        S.steer = free ? (i.left ? -1 : 0) + (i.right ? 1 : 0) : 0;
        S.acc += Math.min(0.1, s.game.loop.delta / 1000);
        while (S.acc >= DT) {
            S.acc -= DT;
            this.step();
            if (!this.screen) return;
        }
        this.draw();
    }

    drop() {
        const S = this.screen, L = this.L;
        S.phase = 'down';
        S.t = 0;
        S.button = 0.25;
        this.motorOff();
        sfx.tick();
        // How far down: the prongs on what is under the hub, the first thing they meet.
        const hx = this.hubX(), what = this.under(hx);
        S.target = what;
        S.goal = Math.max(CLAW.rest, what.surface - L.claw[1] - 16 - (L.rail + 3));
    }

    // What the claw meets going down at x: the car, a plush, the box's rim, or the floor; and where its prongs stop.
    under(hx) {
        const S = this.screen, L = this.L;
        const top = (key, x0, y0) => {
            const im = this.scene.textures.get(key).getSourceImage();
            let best = null;
            for (const cx of [hx - 2, hx, hx + 2]) {
                const c = Math.round(cx - x0);
                if (c < 0 || c >= im.width) continue;
                for (let y = 0; y < im.height; y++) if (this.alpha(key, c, y)) { best = Math.min(best ?? 1e9, y0 + y); break; }
            }
            return best;
        };
        // (The car lies in front of the heap, on the floor's front line: within reach of the prongs it is what they meet.)
        if (S.car && !S.car.held && S.car.vy === 0 && Math.abs(hx - (S.car.x + S.car.w / 2)) <= CLAW.near) {
            const t = top('claw-car', S.car.x, S.car.y) ?? S.car.y;
            return { kind: 'car', top: t, surface: t + CLAW.carInto };
        }
        const hits = [];
        for (const [name, x, foot] of L.heap) {
            if (S.plush && S.plush.name === name) continue;
            const im = this.scene.textures.get(`claw-plush-${name}`).getSourceImage();
            const t = top(`claw-plush-${name}`, x, foot - im.height + 1);
            if (t != null) hits.push({ kind: 'plush', name, top: t });
        }
        hits.sort((a, b) => a.top - b.top);
        const h = hits[0];
        const [bx0, by0, bx1] = L.box;
        if (hx >= bx0 && hx < bx1 && (!h || by0 < h.top)) return { kind: 'box', surface: by0 };
        if (!h) return { kind: 'floor', surface: L.floor - 1 };
        return { ...h, surface: h.top + (h.kind === 'car' ? CLAW.carInto : CLAW.plushInto) };
    }

    // One step of the machine (1/60 s).
    step() {
        const S = this.screen, L = this.L, C = CLAW;
        S.t += DT;
        S.button = Math.max(0, S.button - DT);
        if (S.door != null) S.door = Math.min(1, S.door + DT / C.doorOpen);
        let tv = 0, dl = 0;
        const phase = S.phase;
        if (phase === 'idle') tv = S.steer * C.speed;
        else if (phase === 'down') {
            dl = C.drop;
            if (S.len >= S.goal) { S.len = S.goal; this.shut(); }
        } else if (phase === 'grip') {
            if (S.t >= C.grip) this.lift();
        } else if (phase === 'up') {
            dl = -C.lift;
            if (S.grab === 'plush' && S.t >= C.plushLift) this.slip();
            else if (S.grab === 'car' && S.slip && S.t >= C.carSlip) this.slip();
            else if (S.len <= C.rest) {
                S.len = C.rest;
                if (S.grab === 'car' || (!S.plush && !(S.car && S.car.vy))) S.phase = 'idle';
            }
        }
        // the trolley: toward the speed asked for, within its acceleration; along its rail
        const a = Math.max(-C.acc * DT, Math.min(C.acc * DT, tv - S.v)) / DT;
        S.v += a * DT;
        S.x += S.v * DT;
        if (S.x < L.left || S.x > L.right) { S.x = Math.max(L.left, Math.min(L.right, S.x)); S.v = 0; }
        if (phase === 'idle' && S.grab === 'car' && S.letGo != null) {
            S.letGo -= Math.abs(S.v) * DT;
            if (S.letGo <= 0) { S.letGo = null; this.slip(); }
        }
        if (phase === 'idle') {
            if (Math.abs(S.v) > 1 && !this.motor) this.motorOn();
            if (Math.abs(S.v) <= 1 && this.motor && !S.steer) this.motorOff();
        }
        S.len = Math.max(C.rest, S.len + dl * DT);
        // the claw: a pendulum under the trolley, pushed by its starts and stops, damped; it rocks, it never swings up
        S.w += (-(C.g / S.len) * Math.sin(S.th) - (a / S.len) * Math.cos(S.th) - C.damp * S.w) * DT;
        S.th += S.w * DT;
        if (Math.abs(S.th) > C.swing) { S.th = Math.sign(S.th) * C.swing; S.w *= -0.3; }
        // what it holds swings in under it
        if (S.grab) S.dx += (-this.heldPic().width / 2 - S.dx) * 0.12;
        this.falls();
    }

    hubX() { const S = this.screen; return S.x + S.len * Math.sin(S.th); }
    hubY() { const S = this.screen; return this.L.rail + 3 + S.len * Math.cos(S.th); }
    heldPic() {
        const S = this.screen, key = S.grab === 'car' ? 'claw-car' : `claw-plush-${S.plush.name}`;
        return this.scene.textures.get(key).getSourceImage();
    }

    shut() {
        const S = this.screen, L = this.L, C = CLAW, tg = S.target, hx = this.hubX(), hy = this.hubY();
        S.state = 'shut';
        S.phase = 'grip';
        S.t = 0;
        sfx.clink();
        S.grab = null;
        S.slip = false;
        if (tg.kind === 'car') {
            const off = Math.abs(hx - (S.car.x + S.car.w / 2));
            if (off <= C.near) {
                S.grab = 'car';
                S.car.held = true;
                S.dx = S.car.x - hx;
                S.dy = S.car.y - hy;
                if (off > C.aim) S.slip = true;                 // a little off: it slips out on the way up
                else if (this.slips < C.maxSlips && Math.random() < (window.__clawLuck ?? C.luck)) {
                    // aimed, and the weak claw lets go of it on the way, after a part of the way to the box (px of travel)
                    this.slips++;
                    S.letGo = Math.max(C.letGoMin, Math.abs(L.chute - S.x) * (0.3 + 0.5 * Math.random()));
                } else this.slips = 0;
            }
        } else if (tg.kind === 'plush') {
            const [name, x, foot] = L.heap.find(h => h[0] === tg.name);
            const im = this.scene.textures.get(`claw-plush-${name}`).getSourceImage();
            const home = [x, foot - im.height + 1];
            S.grab = 'plush';
            S.plush = { name, x: home[0], y: home[1], home, held: true, vy: 0 };
            S.dx = home[0] - hx;
            S.dy = home[1] - hy;
        }
    }

    lift() {
        const S = this.screen;
        S.phase = 'up';
        S.t = 0;
    }

    // What the claw holds slips out (or is let go of over the box) and falls.
    slip() {
        const S = this.screen;
        const hx = this.hubX(), hy = this.hubY();
        S.state = 'open';
        sfx.whirrDown?.();
        if (S.grab === 'car') {
            S.car.held = false;
            S.car.x = hx + S.dx;
            S.car.y = hy + S.dy;
            S.car.vy = 1;
        } else if (S.grab === 'plush') {
            S.plush.held = false;
            S.plush.x = hx + S.dx;
            S.plush.y = hy + S.dy;
            S.plush.vy = 1;
        }
        S.grab = null;
        S.slip = false;
    }

    // Toys in the air: the car to the floor, or into the box and down its chute; a plush back onto its own spot.
    falls() {
        const S = this.screen, L = this.L, C = CLAW;
        const c = S.car;
        if (c && !c.held && c.vy) {
            c.vy += C.fall * DT;
            c.y += c.vy * DT;
            const mid = c.x + c.w / 2, [bx0, , bx1] = L.box;
            if (mid >= bx0 && mid < bx1) {
                S.chuteIn = true;
                c.x += ((bx0 + bx1) / 2 - c.w / 2 - c.x) * 0.2;       // (inside the box's walls)
                if (c.y > L.band + 1) {
                    S.car = null;
                    S.state = 'open';
                    S.done = 'won';
                    S.door = 0;                 // the prize door swings open on it (the user: "the delivery tray opens somewhat")
                    sfx.thump();
                    this.scene.time.delayedCall(C.closeAfter, () => { if (this.screen === S) { S.state = 'won'; this.close(); } });
                }
            } else if (c.y + c.h - 1 >= L.floor) {
                // on the floor, clear of the walls and the box
                c.y = L.floor - c.h + 1;
                c.vy = 0;
                c.x = Math.max(L.glass[0] + 1, Math.min(bx0 - c.w - 1, c.x));
                sfx.plop();
                if (S.phase === 'up' && S.len <= C.rest) S.phase = 'idle';
            }
        }
        const p = S.plush;
        if (p && !p.held) {
            p.vy += C.fall * DT;
            p.y = Math.min(p.home[1], p.y + p.vy * DT);
            p.x += (p.home[0] - p.x) * 0.15;
            if (p.y >= p.home[1]) {
                S.plush = null;
                sfx.plop();
            }
        }
        if (S.phase === 'up' && !S.grab && S.len <= C.rest && !S.plush && !(S.car && S.car.vy)) S.phase = 'idle';
    }

    motorOn() { if (!this.motor) this.motor = sfx.hold?.('whirr') ?? null; }
    motorOff() { if (this.motor) { this.motor.stop(0.08); this.motor = null; sfx.whirrDown(); } }

    // A pixel of a piece, opaque? (read once per piece from its picture)
    alpha(key, x, y) {
        const cache = (this.alphas ??= {});
        if (!cache[key]) {
            const im = this.scene.textures.get(key).getSourceImage();
            const c = document.createElement('canvas');
            c.width = im.width;
            c.height = im.height;
            const ctx = c.getContext('2d');
            ctx.drawImage(im, 0, 0);
            cache[key] = { w: im.width, d: ctx.getImageData(0, 0, im.width, im.height).data };
        }
        const A = cache[key];
        return A.d[(y * A.w + x) * 4 + 3] > 127;
    }

    // --- The picture ---------------------------------------------------------------------------------------------------
    draw() {
        const s = this.scene, S = this.screen, L = this.L;
        if (!S) return;
        const ctx = S.tex.getContext(), src = key => s.textures.get(key).getSourceImage();
        const put = (key, x, y) => ctx.drawImage(src(key), Math.round(x), Math.round(y));
        ctx.imageSmoothingEnabled = false;
        ctx.clearRect(0, 0, L.size[0], L.size[1]);
        put('claw-cabinet', 0, 0);
        const [gx0, gy0, gx1, gy1] = L.glass;
        ctx.save();
        ctx.beginPath();
        ctx.rect(gx0, gy0, gx1 - gx0, gy1 - gy0);
        ctx.clip();
        for (const [name, x, foot] of L.heap) {
            if (S.plush && S.plush.name === name) continue;
            put(`claw-plush-${name}`, x, foot - src(`claw-plush-${name}`).height + 1);
        }
        const c = S.car, inBox = c && !c.held && c.vy && S.chuteIn;
        if (c && !c.held && !inBox) put('claw-car', c.x, c.y);
        if (S.plush && !S.plush.held) put(`claw-plush-${S.plush.name}`, S.plush.x, S.plush.y);
        // the trolley, the cable (two columns of the crane's own greys), what is held, the claw
        const hx = this.hubX(), hy = this.hubY();
        put('claw-trolley', S.x - L.trolley[0], L.rail - L.trolley[1]);
        const x0 = Math.round(S.x), y0 = L.rail + 3, n = Math.max(1, Math.ceil(Math.max(Math.abs(hx - x0), Math.abs(hy - y0))));
        for (let k = 0; k <= n; k++) {
            const x = Math.round(x0 + (hx - x0) * k / n), y = Math.round(y0 + (hy - y0) * k / n);
            ctx.fillStyle = CLAW.cable[0];
            ctx.fillRect(x - 1, y, 1, 1);
            ctx.fillStyle = CLAW.cable[1];
            ctx.fillRect(x, y, 1, 1);
        }
        if (S.grab === 'car') put('claw-car', hx + S.dx, hy + S.dy);
        if (S.grab === 'plush') put(`claw-plush-${S.plush.name}`, hx + S.dx, hy + S.dy);
        put(S.state === 'shut' ? 'claw-shut' : 'claw-open', Math.round(hx) - L.claw[0], Math.round(hy) - L.claw[1]);
        // the car falling into the box: behind its front pane, gone below its bottom band
        if (inBox) {
            const cut = Math.max(0, Math.min(c.h, L.band + 1 - Math.round(c.y)));
            if (cut > 0) ctx.drawImage(src('claw-car'), 0, 0, c.w, cut, Math.round(c.x), Math.round(c.y), c.w, cut);
            put('claw-pane', L.box[0], L.box[1]);
        }
        ctx.restore();
        // The prize door, swung in at its foot on its top hinge (its flap's rows squeezed to `doorOpen` of them, as a flap seen
        // turning away from us), the dark inside under it, the car's top showing there on the tray (the user: "the delivery tray
        // opens somewhat, and part of car is visible there").
        if (S.door != null) {
            const [dx0, dy0, dx1, dy1] = L.door, h = dy1 - dy0, k = 1 - Math.sin(S.door * Math.PI / 2) * (1 - CLAW.doorShown);
            const rows = Math.max(1, Math.round(h * k)), cab = src('claw-cabinet');
            ctx.fillStyle = CLAW.doorDark;
            ctx.fillRect(dx0, dy0, dx1 - dx0, h);
            const car = src('claw-car'), cx = Math.round((dx0 + dx1) / 2 - car.width / 2), cy = dy1 - car.height;
            ctx.save();
            ctx.beginPath();
            ctx.rect(dx0 + 1, dy0, dx1 - dx0 - 2, h);
            ctx.clip();
            ctx.drawImage(car, cx, cy);
            ctx.restore();
            for (let r = 0; r < rows; r++) {
                const from = dy0 + Math.min(h - 1, Math.floor(r * h / rows));
                ctx.drawImage(cab, dx0, from, dx1 - dx0, 1, dx0, dy0 + r, dx1 - dx0, 1);
            }
            ctx.fillStyle = CLAW.doorShadow;
            if (rows < h) ctx.fillRect(dx0 + 1, dy0 + rows, dx1 - dx0 - 2, 1);
        }
        // the joystick, tilted as she steers (its rows sheared over its pivot), and the button, pressed as the claw drops
        const [jx, jy, pivot] = L.joystick, stick = src('claw-joystick'), tilt = Math.max(-2, Math.min(2, S.v / CLAW.speed * 2));
        for (let r = 0; r < stick.height; r++) {
            const off = Math.round(tilt * (pivot - (jy + r)) / (pivot - jy));
            ctx.drawImage(stick, 0, r, stick.width, 1, jx + off, jy + r, stick.width, 1);
        }
        if (S.button > 0) {
            const [bx0, by0, bx1, by1] = L.button;
            ctx.fillStyle = `rgb(${L.ledge.join(',')})`;
            ctx.fillRect(bx0 + 1, by0, bx1 - bx0 - 2, 1);
            ctx.drawImage(src('claw-button'), 0, 0, bx1 - bx0, by1 - by0 - 1, bx0, by0 + 1, bx1 - bx0, by1 - by0 - 1);
        }
        S.tex.refresh();
    }

    // For the tests.
    state() {
        const S = this.screen;
        return { open: !!S, won: this.won, pulse: this.p, slips: this.slips, x: S?.x, len: S?.len, th: S?.th, phase: S?.phase,
            grab: S?.grab ?? null, car: S?.car ? { x: S.car.x, y: S.car.y, held: S.car.held, vy: S.car.vy } : null,
            plush: S?.plush ? { name: S.plush.name, held: S.plush.held } : null, done: S?.done ?? null };
    }
}
