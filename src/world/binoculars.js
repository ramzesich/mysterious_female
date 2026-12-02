// The view through deck 6's binoculars on the promenade's sill (part 11's third round, deck 6's 13; the user's D5,
// 2026-12-02): "The entire screen should be black, and the binocular view in the middle ... larger", and then their
// idea: "The binoculars show the Gdanski Klub Morsow. Although it is not winter, they are still taking a chill plunge
// in the Baltic Sea" (the Gdańsk winter swimmers, in the club's blue knitted caps with a white pompom). A Baltic beach,
// sand, dunes and pines, a pier off to the right, two swimmers waist-deep waving their hands over their heads, two
// dunking and one splashing, 2x close (built art: `tools/build_binoculars.py`, `assets/ship/binoculars/`).
//
// The screen black but for two overlapping circles; the picture sways a little with her hands and the ship (the user's
// "slow sway": the shore always in the view), its clouds and the far sea's ripples drifting on; the arrows, the d-pad
// or either stick turn it, eased, at most 60 px either way and 25 up or down ("not much", "a little bit up and down");
// E, Space or Esc (A or B) put them down.
import { VIEW } from '../config.js';

const S = 2;                                // screen px a picture px
const R = 118, APART = 96;                  // the circles: their radius, their middles either side of the screen's (picture px)
const LOOK = { speed: 55, ease: 4 };        // px a second at full tilt; how fast the view catches up (1/s)
const SWAY = [2, 5, 1, 3.7];                // px and period (s) across, then up and down
const DRIFT = { clouds: 1.2, ripples: 3 };  // px a second
const DEAD = 0.25;                          // the right stick's dead zone

export function binocularView(scene) {
    const s = scene, m = s.cache.json.get('binoc-meta');
    return new Promise(resolve => {
        s.viewing = true;
        const black = s.add.rectangle(0, 0, VIEW.width, VIEW.height, 0x000000, 1).setOrigin(0);
        const view = s.add.image(0, 0, 'binoc-view').setOrigin(0);
        const clouds = s.add.tileSprite(0, m.cloudsY, m.w, 120, 'binoc-clouds').setOrigin(0);
        const ripples = s.add.tileSprite(0, m.ripplesY, m.w, m.h - m.ripplesY, 'binoc-ripples').setOrigin(0);
        const swimmers = Object.values(m.swimmers).map(w => ({ w, spr: s.add.sprite(w.x, w.y, 'binoc-swimmers', w.frames[0]).setOrigin(0) }));
        const box = s.add.container(0, 0, [view, clouds, ripples, ...swimmers.map(o => o.spr)]).setScale(S);
        // The two circles, stepped on the picture's own pixels (screen space: the HUD's camera neither scrolls nor zooms).
        const mask = s.make.graphics({ add: false }).fillStyle(0xffffff, 1);
        const mx = VIEW.width / 2 / S, my = VIEW.height / 2 / S;
        for (const c of [mx - APART, mx + APART]) {
            for (let y = -R; y < R; y++) {
                const hw = Math.floor(Math.sqrt(R * R - (y + 0.5) * (y + 0.5)));
                mask.fillRect((c - hw) * S, (my + y) * S, hw * 2 * S, S);
            }
        }
        box.enableFilters();
        box.filters.internal.addMask(mask);
        s.uiLayer.add([black, box]);
        const all = [black, box];
        s.tweens.add({ targets: all, alpha: { from: 0, to: 1 }, duration: 200 });

        const t0 = s.time.now;
        let last = t0, want = { x: 0, y: 0 }, at = { x: 0, y: 0 }, closing = false;
        const tick = () => {
            const now = s.time.now, dt = Math.min(0.1, (now - last) / 1000), t = (now - t0) / 1000;
            last = now;
            const c = s.controls.state, st = c.stick2 ?? { x: 0, y: 0 };
            const lx = Math.max(-1, Math.min(1, (c.right ? 1 : 0) - (c.left ? 1 : 0) + (Math.abs(st.x) > DEAD ? st.x : 0)));
            const ly = Math.max(-1, Math.min(1, (c.down ? 1 : 0) - (c.up ? 1 : 0) + (Math.abs(st.y) > DEAD ? st.y : 0)));
            want.x = Math.max(-m.look[0], Math.min(m.look[0], want.x + lx * LOOK.speed * dt));
            want.y = Math.max(-m.look[1], Math.min(m.look[1], want.y + ly * LOOK.speed * dt));
            const k = 1 - Math.exp(-LOOK.ease * dt);
            at.x += (want.x - at.x) * k;
            at.y += (want.y - at.y) * k;
            const sx = SWAY[0] * Math.sin(t * 2 * Math.PI / SWAY[1]), sy = SWAY[2] * Math.sin(t * 2 * Math.PI / SWAY[3]);
            // (The picture's middle on the screen's, less where she looks; whole px, so nothing shimmers.)
            box.setPosition(Math.round(mx - m.w / 2 - at.x - sx) * S, Math.round(my - m.h / 2 - at.y - sy) * S);
            clouds.tilePositionX = Math.round(t * DRIFT.clouds);
            ripples.tilePositionX = Math.round(t * DRIFT.ripples);
            for (const { w, spr } of swimmers) {
                const per = w.frames.length / w.fps + w.hold, u = ((t + w.offset) % per) * w.fps;
                spr.setFrame(w.frames[u < w.frames.length ? Math.floor(u) : 0]);
            }
            // Put down by E, Space or Esc (A, B), after a moment (so the E that raised them does not).
            if (!closing && now - t0 > 450 && (c.activatePressed || c.jumpPressed || c.escapePressed)) {
                closing = true;
                s.tweens.add({ targets: all, alpha: 0, duration: 160, onComplete: () => {
                    s.events.off('postupdate', tick);
                    all.forEach(o => o.destroy());
                    s.viewing = false;
                    resolve();
                } });
            }
        };
        tick();
        s.events.on('postupdate', tick);
    });
}

