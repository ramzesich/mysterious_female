// The ship's carpenter on the midship stairs, deck 11 up to deck 12 (the user, 2026-12-14: "another guy who will stand on the stairs and
// block them ... he would need to fix something on the wall there", 11AI; a painter stood by the lift's doors until then): a panel of
// the wall that will not stay in. He admires it, it slips, he catches it, heaves it back and is pleased again, all of it one round of
// pictures (`steps`, tools/build_carpenter.py). Behind the rope and its WALL REPAIR (`BLOCKS` in tools/ship_layout.py, `panel`), gone at the
// horn with the hole behind the panel: the wall is whole again. He is up on the stairs, in the background: no hit, no dash, and a
// tangerine flies as if he were not there (the user). Drawn where she is on a flight (`playerBehind`), the glass railing in front of him.

export class Carpenter {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;                 // { x, y: the stairs' foot on its floor; block }
        const m = this.meta = s.cache.json.get('carpenter-meta');
        this.hole = s.add.image(m.hole[0], m.hole[1], 'carpenter-opening').setOrigin(0).setDepth(D.decor + 0.06);
        this.pic = s.add.image(m.at[0], m.at[1], 'carpenter', 0).setOrigin(0).setDepth(D.playerBehind + 0.02);
        this.items = [this.hole, this.pic];
        world.add(this.items);
        this.round = m.steps.reduce((sum, [, ms]) => sum + ms, 0);
    }

    get on() { return !this.scene.progress.blockLifted(this.def.block); }

    update(dt, time) {
        const on = this.on;
        if (on !== this.pic.visible) for (const i of this.items) i.setVisible(on);
        if (!on) return;
        let t = time % this.round, i = 0;
        while (t >= this.meta.steps[i][1]) t -= this.meta.steps[i++][1];
        this.step = i;
        this.pic.setFrame(this.meta.steps[i][0]);
    }

    // (For the playtests.)
    state() { return { on: this.pic.visible, hole: this.hole.visible, step: this.step, frame: this.pic.frame.name }; }
}
