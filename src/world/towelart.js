// The linen cart at deck 10's aft end (the plan's row S; the user, 2026-12-13, 10T to 10W): E at it, and she folds a towel
// animal with her back to us (her `towel-fold`, made from her `carry-back`: what she does cannot be seen), turns round with it
// in her hands and gives it in at the last cabin's door: a knock, the door a little open, a hand pulls it in
// (`world.handPulls`, the deliveries' own), a heart, and a tangerine tossed back out of the gap to her, counted as found
// (`save.given`). Once until her next respawn (or a reload), the cart at rest meanwhile (the user, 2026-12-13); each time the
// next of seven, in order (`TOWELS.animals`). A secret, `sec_towelart` (the user, 2026-12-13, "Chime on the first use"): its chime with the first
// animal's heart, recorded and counted. The cart rests washed as the corridor's props are and pulses up to its full colours
// (`rest`, src/highlight.js).
import { HANDOVER, TOWELS } from '../config.js';
import { sfx } from '../sfx.js';

export const towelart = {
    towelCart(cart) {
        const s = this.scene, w = this.world, her = s.player, C = TOWELS;
        if (w.carry || s.holding || this.folding || !s.anims.exists('her-towel-fold')) return false;
        const names = Object.keys(C.animals);
        const q = this.folding = { animal: names[(this.towelAt ?? 0) % names.length], stage: 'step', img: null };
        this.towelAt = (this.towelAt ?? 0) + 1;
        cart.used = true;                       // (until `respawned`: the world's)
        // (The door as the corridor draws it.)
        const door = (s.cabinDoorsDrawn ?? []).find(d => d.y === cart.y && Math.abs(d.x - cart.door) < 10)?.x ?? cart.door;
        w.cut(async () => {
            // (Where she stands if that is by the clear part of its top; else a few steps to it.)
            const at = Phaser.Math.Clamp(her.x, cart.x + C.stand[0], cart.x + C.stand[1]);
            await this.stepTo(Math.abs(at - her.x) < 1 ? her.x : at, false);
            // Her back to us, folding.
            q.stage = 'fold';
            s.herClip('her-towel-fold');
            const cloth = (anim, frame) => { if (C.cloth.includes(frame.index - 1)) sfx.cloth(); };
            her.on('animationupdate', cloth);
            await new Promise(resolve => her.once('animationcomplete', resolve));
            her.off('animationupdate', cloth);
            // Round with it in her hands, on her forearms, its near end as far out as `TOWELS.animals` says.
            q.stage = 'show';
            const img = q.img = w.image(her.x, her.y, `thing:towelart-${q.animal}`).setOrigin(0.5, 1).setDepth(her.depth + 0.001).setFlipX(true);
            w.add([img]);
            const out = Math.round(img.width / 2) + C.animals[q.animal];
            const hold = () => img.setPosition(Math.round(her.x) - out, her.y - C.up);
            her.setFlipX(true);
            her.anims.stop();
            her.setTexture('her', s.herFrames['carry-stand']);
            hold();
            sfx.cloth();
            await w.wait(C.showMs);
            // To the door: the animal's far end at the door's frame, where the hand comes out.
            const to = Math.round(door - HANDOVER.frame + img.width / 2 + out);
            if (Math.abs(her.x - to) > 1) {
                q.stage = 'walk';
                her.setFlipX(true);
                her.anims.play('her-carry-run', true);
                her.anims.timeScale = 0.6;
                await w.tween({ targets: her, x: to, duration: Math.abs(to - her.x) * C.pxMs, onUpdate: hold });
                her.x = to;
            }
            her.anims.stop();
            her.setTexture('her', s.herFrames['carry-stand']);
            hold();
            q.stage = 'give';
            sfx.at(door, cart.y).knock();
            await w.wait(C.knockMs);
            // (Hers again once the hand has it; the heart, and the cart's next E, once the door is shut.)
            await new Promise(took => w.handPulls(door, cart.y, [img], () => {
                this.heart(door, cart.y - 80);
                w.secretFound('sec_towelart');
                this.folding = null;
            }, took));
            q.img = null;
            s.pose('stand');
            await this.towelThanks(door, cart.y);
        });
        return true;
    },

    // The tangerine out of the door's gap (column by column past the frame's inner edge, as what the hand takes goes in), in a
    // lob into her hands; then it is hers and flies to its count. (`id`: one of the ship's own, found once, as deck 9's pillows'
    // delivery pays; without it one more than those, `save.given`.)
    towelThanks(door, y, id = null) {
        const s = this.scene, w = this.world, her = s.player, T = TOWELS.thanks;
        const img = s.add.image(0, 0, 'tangerine').setOrigin(0.5, 0.5).setDepth(her.depth + 0.002);
        w.add([img]);
        const cut = door - HANDOVER.frame, x0 = cut - img.width / 2, x1 = her.x - 6, y0 = y - T.up, y1 = y - T.to;
        const rise = Math.min(y0, y1) - T.top;
        sfx.at(door, y).give();
        return new Promise(done => {
            let t = 0;
            const fly = (time, delta) => {
                t = Math.min(T.ms, t + delta);
                const k = t / T.ms, c = 2 * rise - (y0 + y1) / 2;       // (the curve through its ends and its top)
                img.setPosition(Math.round(x0 + (x1 - x0) * k), Math.round((1 - k) ** 2 * y0 + 2 * k * (1 - k) * c + k * k * y1));
                const hidden = Phaser.Math.Clamp(cut - (img.x - Math.floor(img.width / 2)), 0, img.width);
                img.setVisible(hidden < img.width).setCrop(hidden, 0, img.width - hidden, img.height);
                if (t < T.ms) return;
                s.events.off('update', fly);
                if (id) s.save.collected.push(id);
                else s.save.given = (s.save.given ?? 0) + 1;
                s.gainTangerine(img.x, img.y);
                img.destroy();
                done();
            };
            s.events.on('update', fly);
            fly(0, 0);
        });
    },
};
