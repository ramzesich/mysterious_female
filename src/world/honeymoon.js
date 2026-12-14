// The honeymooners' picture (population: `npc_bride`, `npc_groom`, `scn_photo`; made again 2026-12-13, the user: "Bumbusik
// photographs them, they thank her, give her the book and go inside the room. Everything has to look and work well and
// smooth"; docs/part-11-round-3-log.md, deck 9), mixed into the Story. E by them, her hands free: she steps to her spot
// forward of them; the bride holds out their camera and she takes it from her hand; the bride goes back to him and he hugs
// her from behind (US); she raises the camera to her eye, its flash; he steps up and takes it back, puts it away behind him
// and holds out the book, the bride's hands together in thanks; the book is hers (its cover). From there she is free, and
// they go on by themselves: she jumps up into his arms (UU), their door swings open as he turns to it, she waves over his
// shoulder, and it shuts behind them.
//
// One clock (`T`, ms of the game's time) and every picture a function of it: the marks `HONEYMOON.at`, the approved
// preview's. The two of them are one sprite on a canvas that stands still (tools/build_honeymoon.py), she a sprite in her
// own one's place while her hands are in it; the book is the world's small one, behind the hand that has it.

import { HONEYMOON as C } from '../config.js';
import { sfx } from '../sfx.js';

const M = C.at, MS = C.ms;

// Her hand for a book held out to her, `T` on the clock's own marks (reach2, got, hers): her arm out to it; let go to her at `got`,
// it comes from `from` (its top left corner there) to her chest, behind her fingers till it is near her. Returns her frame.
// (`way`: 1 as she stands forward of who gives it, -1 aft of them, all of it mirrored.)
function bookToHer(T, K, herPic, her, book, from, way = 1) {
    const i = t0 => Math.min(4, Math.max(0, Math.floor((T - t0) / MS.reach)));
    if (T < M.got) return K.reach[i(M.reach2)];
    const k = Math.min(1, Math.max(0, (T - M.got - 300) / 360)), [x, y] = from, to = way > 0 ? her.x + 3 : her.x - 3 - book.width;
    book.setVisible(true).setPosition(Math.round(x + (to - x) * k), Math.round(y + 3 * k)).setDepth(herPic.depth + (k < 0.5 ? -0.001 : 0.001));
    return K.reach[4 - i(M.got + 300)];
}

export const honeymoon = {
    // The same for anyone else who holds a book out to her (the old lady's, the user, 2026-12-14: "in the exact same way"): she
    // stands by it, her hands free; `got()` as the giver lets go; done when the book is at her chest, she herself again.
    takesBook(book, from, way, got) {
        const s = this.scene, w = this.world, p = s.player, L = s.cache.json.get('honeymoon').her, q = { T: M.reach2 };
        const herPic = s.add.sprite(p.x + (way > 0 ? L.x : 1 - L.x - L.cell[0]), p.y - 76, 'honeymoon-her', 0).setOrigin(0).setFlipX(way < 0).setDepth(p.depth);
        w.add([herPic]);
        let held = true;
        const show = () => {
            if (held && q.T >= M.got) { held = false; got(); }
            herPic.setFrame(bookToHer(q.T, L.clips, herPic, p, book, from, way));
        };
        show();
        p.setVisible(false);
        return w.tween({ targets: q, T: M.hers, duration: M.hers - M.reach2, onUpdate: show }).then(() => {
            show();
            herPic.destroy();
            p.setVisible(true);
        });
    },

    photo() {
        const bride = this.who('npc_bride'), groom = this.who('npc_groom'), w = this.world, s = this.scene;
        if (this.wed || this.P.has('photo') || !bride?.on || !groom?.on) return false;
        if (!this.near('npc_bride', C.reach) && !this.near('npc_groom', C.reach)) return false;
        if (w.carry || !s.textures.exists('honeymoon-couple')) return false;
        w.cut(async () => {
            const x0 = groom.x + C.x0, floor = groom.y, her = s.player;
            await this.stepTo(x0 + C.mark, false);
            await new Promise(hers => this.wedBegins(x0, floor, hers));
            // (The book: its sparkle, her count, its cover; their going in waits for her to close it.)
            const { book } = this.wed;
            this.wed.book = null;
            await w.received(book, '@book-4', () => w.giveBook(4));
            this.P.setFlag('photo');
            this.wed.hold = 'cover';
        });
        return true;
    },

    wedBegins(x0, floor, hers) {
        const s = this.scene, w = this.world, D = s.DEPTH, L = s.cache.json.get('honeymoon');
        const bride = this.who('npc_bride'), groom = this.who('npc_groom');
        const depth = groom.sprite.depth;
        for (const p of [bride, groom]) {
            p.gone = true;
            [...p.items, ...(p.bubbleItems ?? [])].forEach(i => i.setVisible(false));
        }
        const couple = s.add.sprite(x0, floor - 76 + C.down, 'honeymoon-couple', 0).setOrigin(0).setDepth(depth);
        const herPic = s.add.sprite(s.player.x + L.her.x, floor - 76, 'honeymoon-her', 0).setOrigin(0).setDepth(D.player).setVisible(false);
        const book = s.add.image(0, 0, 'book-4').setOrigin(0).setVisible(false);
        // Their door, as the corridor drew it: the swing laid over it, and the leaf again over them as it shuts.
        const door = (s.cabinDoorsDrawn ?? []).filter(d => d.y === floor && Math.abs(d.x - groom.x) < 30)[0]?.img;
        const swing = door && s.add.image(door.x, door.y, 'honeymoon-door', 0).setOrigin(0, 1).setDepth(door.depth + 0.001).setVisible(false);
        const leaf = door && s.add.image(door.x, door.y, 'honeymoon-door', 0).setOrigin(0, 1).setDepth(depth + 0.001).setVisible(false);
        w.add([couple, herPic, book, swing, leaf].filter(Boolean));
        this.wed = { T: 0, L, x0, floor, couple, herPic, book, door, swing, leaf, hers, cues: this.wedCues(x0, floor) };
        this.wedShow();
    },

    // What is heard, by the clock.
    wedCues(x0, floor) {
        const at = (dx, name, ...a) => () => sfx.at(x0 + dx, floor)[name](...a);
        return [[M.take, at(24, 'take')], [M.pose + 1300, at(70, 'heart')], [M.shot, () => { this.wed.flash = this.flashOnce(x0 + 20, floor - 52, floor); }],
                [M.back, at(24, 'give')], [M.got, at(24, 'give')], [M.up + 700, at(50, 'kiss')],
                [M.carry + C.pushAt, at(77, 'door')], [M.shut + 3 * C.shutMs, at(77, 'door')]];
    },

    updateHoneymoon(dt) {
        const q = this.wed, s = this.scene;
        if (!q) return;
        // (Held while the book is being hers: till her count is in and its cover closed.)
        if (q.hold === 'cover' && !s.viewing && s.mode === 'play') {
            q.hold = null;
            q.T = M.up;
        }
        if (q.hold) return;
        const T = q.hers ? Math.min(q.T + dt * 1000, M.hers) : q.T + dt * 1000;
        for (const [t, play] of q.cues) if (t > q.T && t <= T) play();
        if (q.flash?.(T - M.shot)) q.flash = null;
        q.T = T;
        if (q.hers && T >= M.hers) {
            // Hers: she is herself again, the book at her chest.
            this.wedShow();
            q.herPic.destroy();
            q.herPic = null;
            s.player.setVisible(true);
            q.hold = 'book';
            q.hers();
            q.hers = null;
            return;
        }
        if (T >= M.over) {
            for (const o of [q.couple, q.swing, q.leaf]) o?.destroy();
            this.wed = null;
            sfx.done();
            return;
        }
        this.wedShow();
    },

    // Everything as it is at T.
    wedShow() {
        const q = this.wed, { T, L, couple } = q;
        const step = (name, t0, ms, n = L.clips[name].length) => L.clips[name][Math.min(n - 1, Math.max(0, Math.floor((T - t0) / ms)))];
        let f, crop = null, up = 0, at = null;
        if (T < M.take) f = step('offer', M.offer, MS.offer);
        else if (T < M.pose) f = L.clips.offered[0];
        else if (T < M.step) f = T < M.pose + 16 * MS.pose ? step('pose', M.pose, MS.pose) : L.clips.held[Math.floor((T - M.pose - 16 * MS.pose) / MS.held) % 8];
        else if (T < M.back) f = step('step', M.step, MS.step);
        else if (T < M.got) {
            f = step('book', M.book, MS.book);
            at = L.at[f - L.clips.book[0]];
        } else if (T < M.up) f = L.clips.given[0];
        else if (T < M.carry) f = step('up', M.up, MS.up);
        else if (T < M.wave) f = step('carry', M.carry, MS.carry);
        else if (T < M.walk) f = step('wave', M.wave, MS.wave);
        else {
            f = step('wave', M.walk, MS.walk);
            up = T > M.walk + 125 ? 1 : 0;
        }
        // The door: pushed open as he turns to it, shut behind them; inside, they are seen through its opening only, and the
        // leaf goes over them.
        if (q.door) {
            const opening = T >= M.carry + C.pushAt, n = T < M.shut ? 4 - Math.min(4, Math.max(0, Math.floor((T - M.carry - C.pushAt) / C.openMs)))
                : Math.min(4, Math.floor((T - M.shut) / C.shutMs));
            q.swing.setVisible(opening).setFrame(n);
            if (T >= M.walk) {
                const edge = q.door.x + L.edge[n] - q.x0, left = q.door.x + 4 - q.x0, top = q.floor - 70 - (couple.y - up);
                crop = [left, top, edge - left, L.cell[1] - top];
                q.leaf.setVisible(T >= M.shut).setFrame(n).setCrop(L.edge[n], 0, 36 - L.edge[n], 74);
            }
        }
        couple.setFrame(f).setY(q.floor - 76 + C.down - up);
        if (crop) couple.setCrop(...crop);
        if (q.book && T < M.got) {
            q.book.setVisible(!!at).setDepth(couple.depth - 0.0005);
            if (at) q.book.setPosition(q.x0 + at[0], couple.y + at[1]);
        }
        if (q.herPic) this.wedHer(q, T);
    },

    // Her hands: the camera taken, to her eye, given back; the book taken and brought to her chest.
    wedHer(q, T) {
        const { L, herPic, book } = q, K = L.her.clips, her = this.scene.player;
        const i = (t0, ms, n) => Math.min(n - 1, Math.max(0, Math.floor((T - t0) / ms)));
        let f = null;
        if (T >= M.reach && T < M.take) f = K.reach[i(M.reach, MS.reach, 5)];
        else if (T >= M.take && T < M.eye) f = T < M.take + 250 ? K.hold[0] : K.eye[i(M.take + 250, MS.eye, 3)];
        else if (T >= M.eye && T < M.lower) f = K.eye[2 + i(M.eye, MS.eye, 6)];
        else if (T >= M.lower && T < M.back) f = T < M.lower + MS.lower ? K.eye[7] : [...K.lower, K.hold[0]][i(M.lower + MS.lower, MS.lower, 4)];
        else if (T >= M.back && T < M.back + 700) f = K.reach[4 - i(M.back + 250, MS.reach, 5)];
        else if (T >= M.reach2) f = bookToHer(T, K, herPic, her, book, [q.x0 + L.at.at(-1)[0], q.floor - 76 + C.down + L.at.at(-1)[1]]);
        her.setVisible(f == null);
        herPic.setVisible(f != null);
        if (f != null) herPic.setFrame(f);
    },
};
