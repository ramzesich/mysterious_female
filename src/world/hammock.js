// The boat walkway's hammock (part 11's third round, row H; the user, 2026-12-06: docs/part-11-round-3-log.md, the
// section "H: the hammock"). A striped canvas hammock at the walkway's forward end, where a deckhand would hide on his
// break: its forward end tied inside the walkway behind the hull's outer wall, its aft end on a strap from the ceiling.
// E at it: she gets in and reads her books there as at the Library's armchairs (`Library.read`, the seat's own clips:
// tools/build_hammock.py), and gets out.

import { PLAYER } from '../config.js';

export class Hammock {
    constructor(world, def) {
        const s = world.scene;
        const m = s.cache.json.get('hammock-meta');
        // def: { id, x (the recess's forward edge), y (the walkway's floor), ceiling, route }
        const pic = s.add.image(def.x + m.piece.x, def.y + m.piece.y, 'hammock').setOrigin(0).setDepth(world.depthFor(def.route) - 0.01);
        const strap = s.add.graphics().setDepth(world.depthFor(def.route) - 0.01);
        strap.fillStyle(0x4a5462, 1).fillRect(def.x + m.strap.x, def.ceiling, m.strap.w, def.y + m.strap.ring - def.ceiling + 1);
        world.add([pic, strap]);
        const seat = {
            kind: 'hammock', x: def.x + m.clip.her, left: def.x + m.clip.x, top: def.y + m.clip.y,
            clips: { key: 'hammock-clips', sit: m.sit, open: m.open, up: m.up }, hide: [pic],
        };
        world.things.push({ id: `${def.id}_strap`, x: def.x + m.strap.x, y: def.y, route: def.route, items: [strap] });
        // (E anywhere along it: she runs to her place at its middle first, as she runs to a balcony's partition, and gets in.)
        world.things.push({ id: def.id, x: def.x + Math.round(m.piece.w / 2), y: def.y, route: def.route, items: [pic],
            reach: Math.round(m.piece.w / 2), interact: () => this.getIn(seat) });
        this.world = world;
    }

    getIn(seat) {
        const w = this.world, s = w.scene, p = s.player;
        if (w.carry || w.library.reading) return false;
        if (Math.abs(seat.x - p.x) <= 3) return w.library.read(seat);
        s.mode = 'scripted';
        s.script = () => {
            const d = seat.x - p.x;
            if (Math.abs(d) > 3) {
                p.body.setVelocityX(Math.sign(d) * PLAYER.runSpeed);
                p.setFlipX(d < 0);
                s.pose('run', 1);
                return;
            }
            p.body.setVelocityX(0);
            s.script = null;
            s.mode = 'play';
            w.library.read(seat);
        };
        return true;
    }
}
