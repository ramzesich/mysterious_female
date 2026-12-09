// Deck 8 forward's choir door (the user, 2026-12-09): the plain cabin door at 35.3 m, the first aft of the sunset picture.
// Notes come out of it while she is near, the party door's look (src/world/story.js `party`), slower. E at it and she
// steps to its edge on her side, faces it and leans in, her hands cupped at her face (her `listen`: the last frame the
// user's own, assets/source/her/listen/), and a Chinese choir sings (assets/sound/choir.mp3, from the user's video, its
// second half), looped. Any key of play and she is hers again: the key acts as it would, the singing stops at once.
// `CHOIR` in src/config.js; population `CHOIRS`.
import { CHOIR } from '../config.js';
import { sfx } from '../sfx.js';

const COLOURS = ['#e83b3b', '#4d9be6', '#905ea9'];
const KEYS = ['left', 'right', 'up', 'down', 'jump', 'dash', 'throw', 'activate'];

export class Choir {
    constructor(world, def) {
        this.world = world;
        this.scene = world.scene;
        this.def = def;
        this.listening = false;
        this.sound = null;
        this.noteAt = 0;
        this.n = 0;
        // (What E acts on: the door's middle, once the corridor's own door is found; the pulse is the door's picture,
        // `PIECES` in src/highlight.js.)
        this.thing = { ...def, items: [], reach: CHOIR.reach, interact: () => this.listen() };
        this.door();
    }

    // The corridor's own picture of the door (the ship scene's `drawCabinDoors`): the nearest cabin door to the data's metre.
    door() {
        if (this.doorX != null) return this.doorX;
        const d = (this.scene.cabinDoorsDrawn ?? []).filter(c => c.y === this.def.y && Math.abs(c.x - this.def.x) < 40)
            .sort((a, b) => Math.abs(a.x - this.def.x) - Math.abs(b.x - this.def.x))[0];
        if (!d) return null;
        this.doorX = d.x;
        this.thing.x = d.x;
        return d.x;
    }

    update(dt, time) {
        const s = this.scene, p = s.player, x = this.door();
        if (x == null || !p) return;
        // (Taken out of her listening by anything else, a scene or a scare: the singing goes with it.)
        if (this.listening && s.mode !== 'scripted') this.stop();
        if (s.route !== 'inside' || Math.abs(p.y - this.def.y) > 8 || Math.abs(p.x - x) > CHOIR.near) return;
        sfx.preload(CHOIR.src);
        if (time < this.noteAt) return;
        this.noteAt = time + CHOIR.every;
        const i = this.n++ % 3;
        const note = s.add.text(x + Phaser.Math.Between(-8, 12), this.def.y - 50, ['♪', '♫', '♪'][i], {
            fontFamily: 'Verdana, sans-serif', fontSize: '9px', color: COLOURS[i], resolution: 4,
        }).setOrigin(0.5).setDepth(s.DEPTH.fx);
        this.world.add([note]);
        s.tweens.add({ targets: note, y: note.y - 34, x: note.x + Phaser.Math.Between(-14, 14), alpha: 0, duration: 1700,
            ease: 'Sine.easeOut', onComplete: () => note.destroy() });
    }

    // E at the door.
    listen() {
        const s = this.scene, w = this.world, p = s.player, x = this.door();
        const frames = s.cache.json.get('her-meta')?.anims?.listen;
        if (x == null || !frames || w.carry || s.holding || this.listening) return false;
        // (On the side she pressed E from, facing the door: as she stood at it in the user's picture.)
        const side = p.x < x ? -1 : 1, spot = x + side * CHOIR.spot;
        w.cut(async () => {
            if (Math.abs(p.x - spot) > 1) {
                s.pose('run');
                p.setFlipX(spot < p.x);
                await w.tween({ targets: p, x: spot, duration: Math.abs(spot - p.x) * 7 + 40 });
            }
            p.body.reset(spot, p.y);
            p.setFlipX(side > 0);
            p.anims.stop();
            this.listening = true;
            this.sound = sfx.loop(CHOIR.src, CHOIR.gain, CHOIR.fadeIn);
            for (const f of frames) {
                if (!this.listening) return;
                p.setTexture('her', f);
                await w.wait(1000 / CHOIR.fps);
            }
            // (Held on her last frame until a key gives her back: `held`, from the world's update.)
            while (this.listening) await w.wait(50);
        });
        return true;
    }

    // Each frame, from the world's update with the keys: while she listens, any key of play ends it, and play takes the
    // key in this same frame (the ship scene's own update runs after the world's).
    held(input) {
        if (!this.listening || !input) return;
        if (!KEYS.some(k => input[k + 'Pressed'] || (input[k] && (k === 'left' || k === 'right')))) return;
        this.stop();
        const s = this.scene;
        s.mode = 'play';
        s.pose('stand');
    }

    stop() {
        this.listening = false;
        this.sound?.stop();
        this.sound = null;
    }
}
