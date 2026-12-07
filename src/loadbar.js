// How much is left of what she carries, where it runs out: an ice cream melting, a coffee or a pot of tea cooling, the wedding
// cake's balance (`Carry.left()`). A bar under her, in the dark of the deck below (the user, 2026-12-07), in a holder made of
// what she carries (assets/ship/bars/, tools/build_bars.py). What fills it goes from hot to cold as a drink cools, from cold
// to hot as an ice cream melts (the user), along `BARS.heat`; the cake's is green while it stands steady, yellow, then red.
import { BARS, VIEW } from './config.js';

const KIND = { cone: 'icecream', stub: 'icecream', coffee: 'coffee', 'coffee-short': 'coffee', tea: 'tea', cake: 'cake' };
const mix = (a, b, k) => [16, 8, 0].reduce((c, s) => c | Math.round(((a >> s) & 255) + (((b >> s) & 255) - ((a >> s) & 255)) * k) << s, 0);

// The colour at k along a row of colours, 0 the first to 1 the last.
function along(colours, k) {
    const at = Math.min(1, Math.max(0, k)) * (colours.length - 1), i = Math.min(colours.length - 2, Math.floor(at));
    return mix(colours[i], colours[i + 1], at - i);
}

export class LoadBar {
    constructor(scene, layer) {
        this.scene = scene;
        this.fill = scene.add.graphics().setVisible(false);
        this.holder = scene.add.image(0, 0, 'bar-icecream').setOrigin(0).setScale(2).setVisible(false);
        // (Under everything else on the screen's own layer: its fades, what is seen close.)
        layer.addAt(this.holder, 0);
        layer.addAt(this.fill, 0);
    }

    // `kind` what she carries, `left` how much of it, 1 to 0 (null: nothing that runs out).
    update(kind, left) {
        const name = left === null ? null : KIND[kind];
        this.shown = name ? { name, left } : null;
        this.fill.clear().setVisible(!!name);
        this.holder.setVisible(!!name);
        if (!name) return;
        const { box: [x, y, w, h], colour } = this.scene.cache.json.get('bars')[name];
        this.holder.setTexture(`bar-${name}`);
        const x0 = Math.round((VIEW.width / 2 - this.holder.width) / 2) * 2, y0 = Math.round((BARS.y - this.holder.height) / 2) * 2;
        this.holder.setPosition(x0, y0);
        const tone = name === 'cake' ? along(BARS.cake, left) : along(BARS.heat, name === 'icecream' ? 1 - left : left);
        const px = (c, dx, dy, pw, ph) => this.fill.fillStyle(c, 1).fillRect(x0 + (x + dx) * 2, y0 + (y + dy) * 2, pw * 2, ph * 2);
        px(colour, 0, 0, w, h);
        const n = left > 0 ? Math.max(1, Math.round((w - 2) * left)) : 0;
        if (!n) return;
        this.shown.tone = tone;
        px(tone, 1, 1, n, h - 2);
        px(mix(tone, 0xffffff, 0.6), 1, 2, n, 1);
        px(mix(tone, 0x2e222f, 0.35), 1, h - 3, n, 2);
    }
}
