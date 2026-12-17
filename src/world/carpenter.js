// The ship's carpenter on the midship stairs, deck 11 up to deck 12 (the user, 2026-12-14: "another guy who will stand on the stairs and
// block them ... he would need to fix something on the wall there", 11AI; a painter stood by the lift's doors until then): a panel of
// the wall that will not stay in. He admires it, it slips, he catches it, heaves it back and is pleased again, all of it one round of
// pictures (`steps`, tools/build_carpenter.py). Behind the rope and its WALL REPAIR (`BLOCKS` in tools/ship_layout.py, `panel`), gone at the
// horn with the hole behind the panel: the wall is whole again, and the picture that hangs there on every other deck is back on it
// (the hall redecorated, the panel its own cloth: the user's K1, 2026-12-17). He is up on the stairs, in the background: no hit, no dash, and a
// tangerine flies as if he were not there (the user). Drawn just behind where she is on a flight (`playerBehind`), the glass railing in front of him.

import { CARPENTER as C } from '../config.js';
import { sfx } from '../sfx.js';

export class Carpenter {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;                 // { x, y: the stairs' foot on its floor; block }
        const m = this.meta = s.cache.json.get('carpenter-meta');
        this.hole = s.add.image(m.hole[0], m.hole[1], 'carpenter-opening').setOrigin(0).setDepth(D.decor + 0.06);
        this.panel = s.add.image(m.at[0], m.at[1], 'carpenter', m.steps[0][1]).setOrigin(0).setDepth(D.playerBehind - 0.03);
        this.pic = s.add.image(m.at[0], m.at[1], 'carpenter', m.steps[0][0]).setOrigin(0).setDepth(D.playerBehind - 0.02);
        this.items = [this.hole, this.panel, this.pic];
        world.add(this.items);
        // (A slight wash on him, as the sofa's two men's: the user, 2026-12-14; the panel keeps the wall's colours.)
        this.pic.hlLevel = { x: def.x, y: def.y, route: 'inside', washOwn: C.wash };
        this.round = m.steps.reduce((sum, [, , ms]) => sum + ms, 0);
    }

    get on() { return !this.scene.progress.blockLifted(this.def.block); }

    update(dt, time) {
        const on = this.on, art = this.world.hallArt?.['midship-11-4'];
        if (art?.visible === on) art.setVisible(!on);
        if (on !== this.pic.visible) for (const i of this.items) i.setVisible(on);
        if (!on) return;
        let t = time % this.round, i = 0;
        while (t >= this.meta.steps[i][2]) t -= this.meta.steps[i++][2];
        const s = this.scene, was = this.step;
        s.highlight?.restPicture(this.pic, 1, this.def.x, this.def.y);
        this.step = i;
        this.pic.setFrame(this.meta.steps[i][0]);
        this.panel.setFrame(this.meta.steps[i][1]);
        // The panel's knock as it ends its drop.
        if (i === this.meta.knock && was !== i && Math.abs(s.player.x - this.def.x) < C.near) sfx.at(this.def.x - 30, this.def.y).panelKnock();
    }

    // (For the playtests.)
    state() { return { on: this.pic.visible, hole: this.hole.visible, step: this.step, frame: this.pic.frame.name }; }
}
