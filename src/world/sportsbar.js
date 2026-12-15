// The Sports Bar on deck 11 (the user, 2026-12-15, 11BY and 11CD): the whole room one picture in two states, closed until she has been on deck
// 12 (its screens and lights off, the shutter down, the stools and chairs up; the fans wait for it outside, and on the stairs) and open after (the
// match on, the fans in). It changes while she is a deck above. The pictures: tools/build_sportsbar.py.

export class SportsBar {
    constructor(world, def) {
        const s = world.scene;
        this.world = world;
        this.def = def;                 // { x, y: its forward end on its floor; opens }
        // (Behind everyone and the doors, on the wall: the stage's depth.)
        this.pics = Object.fromEntries(['closed', 'open'].map(k => [k, s.add.image(def.x, def.y, `sportsbar-${k}`).setOrigin(0, 1).setDepth(s.DEPTH.decor + 0.005)]));
        world.add(Object.values(this.pics));
        this.update();
    }

    get open() { return this.world.cond(this.def.opens); }

    update() {
        const open = this.open;
        this.pics.open.setVisible(open);
        this.pics.closed.setVisible(!open);
    }

    state() { return { open: this.open, shown: Object.keys(this.pics).filter(k => this.pics[k].visible) }; }
}
