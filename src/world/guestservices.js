// Guest Services (deck 5's atrium; the user, 2026-12-14): the letter left for her at the desk. From the start, again at
// every E, with empty hands (until the first time, an envelope in the receptionist's cloud: the flag `letter`): the receptionist turns to her, ducks under the counter, comes up with a plain envelope and
// holds it out; Bumbusik takes it and it opens full screen; any key, and she hands it back, free as the receptionist puts it
// away. No chime and no count, and nothing says whom it is from (the user). The art: tools/build_guest_services.py.
import { GUEST_SERVICES } from '../config.js';
import { language } from '../lang.js';
import { sfx } from '../sfx.js';

export const guestServices = {
    letter(thing) {
        const s = this.scene, w = this.world, her = s.player, G = GUEST_SERVICES.letter;
        const desk = this.who('npc_reception'), meta = s.cache.json.get('guest-services');
        const frames = s.cache.json.get('her-meta').anims['bell-tap'];
        if (w.carry || s.holding || s.towel || !desk) return false;
        thing.used = true;          // (no E until the envelope is put away)
        const sp = desk.sprite, floor = thing.y;
        const counter = s.worldLayer.list.find(o => o.texture?.key === 'atrium-counter');
        // (Her own picture gives way to the clip's, laid over the counter, whose first frame is she turned to Bumbusik.)
        const give = s.add.image(counter.x - counter.width / 2 + meta.at[0], counter.y - counter.height + meta.at[1], 'guest-give', 0)
            .setOrigin(0).setDepth(counter.depth + 0.001);
        const env = s.add.image(0, 0, 'guest-envelope').setOrigin(0, 1).setDepth(s.DEPTH.player - 0.001).setVisible(false);
        w.add([give, env]);
        sp.setAlpha(0);             // (not its `visible`: the people set that themselves each time the world is looked over)
        const play = async steps => { for (const [f, ms] of steps) { give.setFrame(f); await w.wait(ms); } };
        // Her reach, by her bell's clip: the envelope in her fist (px ahead of her middle, px up to its foot).
        const reach = async (k, ms, held) => {
            her.anims.stop();
            her.setTexture('her', frames[k]);
            env.setVisible(!!held);
            if (held) env.setPosition(her.x - G.fist[k][0] - 2, floor - G.fist[k][1]);
            await w.wait(ms);
        };
        w.cut(async () => {
            await this.stepTo(G.at + counter.x, true);
            await play(G.give.map(([f, ms]) => [f, ms]));
            for (const [k, ms] of G.out) await reach(k, ms, false);
            sfx.at(thing.x, floor).give();
            give.setFrame(meta.empty);
            this.P.setFlag('letter');
            for (const [k, ms] of G.back) await reach(k, ms, true);
            give.setFrame(0);
            await w.library.panel(`guest-letter-${language()}`, { scale: 3 });
            // Handed back: the same the other way.
            await reach(G.back.at(-1)[0], 260, true);
            give.setFrame(meta.empty);
            for (const [k, ms] of [...G.back].reverse().slice(1)) await reach(k, ms, true);
            sfx.at(thing.x, floor).give();
            give.setFrame(meta.held);
            for (const [k, ms] of [...G.out].reverse()) await reach(k, ms, false);
            s.pose('stand');
            play([...G.give].reverse()).then(() => {
                give.destroy();
                env.destroy();
                sp.setAlpha(1);
                thing.used = false;
            });
        });
        return true;
    },
};
