// The party's walk into the chapel (region 9; GAME_DESIGN.md §6.1.3, docs/population.md `scn_wedding`), mixed into the Story: the cake handed to the planner, the couple's cheer, the party
// through the lobbies and in at the chapel's door. Gone through and made again with the user, 2026-12-17 (docs/part-11-round-3-log.md, "The party into the chapel"): **the camera's path is the
// old scene's, kept** ("let's not remake the camera thing, I like that"); everyone walks by their own feet, the planner has both hands under the tray, the couple go arm in arm, and nobody fades: each
// turns in at the door and goes on inside, behind its frame. Their clips: tools/build_wedding.py (assets/ship/wedding.png).

import { PLAYER, WEDDING } from '../config.js';
import { sfx } from '../sfx.js';

const HALF = PLAYER.height / 2;
const PARTY = ['amb_wed_d', 'amb_wed_c', 'amb_wed_b', 'amb_wed_a', 'amb_wed_groom', 'amb_wed_bride', 'npc_planner'];
const ease = k => k * k * (3 - 2 * k);

export const wedding = {
    // The planner stands in her way, all the way up, till the party goes in: she is stopped a tray's reach short of her, no bounce (the user, 2026-12-17: "make her unpassable (no bounce)").
    plannerStands() {
        const s = this.scene, w = this.world, p = this.who('npc_planner');
        if (!p) return;
        const zone = s.add.zone(p.x, p.y, WEDDING.stands, s.deckPitch - 20).setOrigin(0.5, 1);
        s.physics.add.existing(zone, true);
        const thing = { id: 'blk_planner', x: p.x, y: p.y, route: 'inside', items: [], zone, until: 'flag:wedding', hers: true };
        w.solids.push(thing);
        w.things.push(thing);
    },

    // E at the planner with the cake (bow.js `plannerCake`).
    weddingWalk(pl) {
        const w = this.world, s = this.scene, P = this.P, C = WEDDING, meta = s.cache.json.get('wedding-meta');
        this.handing = true;
        w.cut(async () => {
            const her = s.player, D = s.DEPTH, W = this.B.wedding, cam = s.cameras.main, y = pl.y;
            // (In front of whatever they walk past: the lift's own frame, `props` + 0.1, cut through the couple.)
            const depth = D.props + 0.15;
            const py = y + 1;           // (the planner's floor: she stands 1 px down)
            const pan = (x, top, ms) => new Promise(resolve => cam.pan(x, top, ms, 'Sine.easeInOut', true, (_, k) => { if (k === 1) resolve(); }));
            her.setFlipX(pl.x < her.x);
            const side = her.x < pl.x ? -1 : 1;
            // A figure of the party's own sheet: `show(clip, frame, x, dir)`, its feet on the floor's line.
            const figure = (natural, low = 0) => {
                const img = s.add.image(0, y, 'wedding', 0).setDepth(depth);
                w.add([img]);
                const show = (clip, k, x, dir = natural) => {
                    const c = meta.clips[clip], flip = dir !== natural;
                    img.setFrame(c.frames[Math.max(0, Math.min(c.frames.length - 1, k))]).setFlipX(flip).setPosition(x, y + low)
                        .setOrigin((flip ? meta.cell[0] - c.mid : c.mid) / meta.cell[0], meta.line / meta.cell[1]);
                    return c.tray?.[k];
                };
                return { img, show };
            };
            // Someone of the people's sheet who is in this: out of their own round; gone at the end.
            const take = id => {
                const p = this.who(id);
                if (!p?.on) return null;
                p.state = 'acting';
                return p;
            };
            const leave = p => { p.gone = true; p.items.forEach(i => i.setVisible(false)); p.bubbleItems?.forEach(i => i.setVisible(false)); };
            const back = p => { p.gone = false; p.items.forEach(i => i.setVisible(true)); };

            // (All of them in full colour from here on, their wash easing off as the tray goes across: `restPeople` in src/highlight.js; the couple went from pale to bright at the cheer.)
            for (const id of PARTY) {
                const p = this.who(id);
                if (!p) continue;
                p.washBy = 0;
                p.sprite.setDepth(depth);
            }

            // --- The hand-over: the planner puts her clipboard under her arm and holds out her hands, the tray goes across, Bumbusik's hands come down.
            const planner = figure(1, 1);          // (1 px down, as she stands)
            leave(pl);
            planner.show('take', 0, pl.x, side);
            const [trayAt, cakeAt] = w.carryBox.items.map(i => ({ x: i.x, y: i.y }));
            w.carryBox.give();
            const tray = s.add.image(trayAt.x, trayAt.y, 'tray-cake').setOrigin(0.5, 1).setDepth(D.player + 0.049).setFlipX(her.flipX);
            const cake = s.add.image(cakeAt.x, cakeAt.y, 'things', 'wedding-cake').setOrigin(0.5, 1).setDepth(D.player + 0.05).setFlipX(her.flipX);
            w.add([tray, cake]);
            const load = (x, foot) => { tray.setPosition(Math.round(x), Math.round(foot)); cake.setPosition(Math.round(x), Math.round(foot) - 5); };
            const held = s.cache.json.get('her-meta').anims['carry-stand'][0];
            her.anims.stop();
            her.setTexture('her', held);
            await w.clock(C.takeMs * meta.clips.take.frames.length, t => planner.show('take', Math.floor(t / C.takeMs), pl.x, side));
            sfx.give();
            const [tx, up] = meta.clips.carry.tray[0], x0 = trayAt.x, y0 = trayAt.y;
            let down = false;
            await w.clock(C.giveMs, t => {
                const k = ease(Math.min(1, t / C.giveMs));
                planner.show('carry', 0, pl.x, side);
                load(x0 + (pl.x + side * tx - x0) * k, y0 + (py - up - y0) * k);
                if (k > 0.5 && !down) { down = true; s.pose('stand'); }
            });
            load(pl.x + side * tx, py - up);
            s.pose('stand');
            sfx.at(pl.x, pl.y).aah();
            sfx.done();
            w.sparkle(cake.x, cake.y - 20);

            // --- The couple: the cheer, he turns, she takes his arm; off they go.
            const groom = take('amb_wed_groom'), bride = take('amb_wed_bride'), going = [];
            const chapel = this.chapelDoor(W.chapelX, y);
            if (groom && bride) going.push((async () => {
                const pair = figure(-1), x = Math.round((groom.x + bride.x) / 2);
                leave(groom);
                leave(bride);
                const n = meta.clips.cheer.frames.length;
                sfx.at(x, y).cheer(1.2);
                await w.clock(n * C.cheerMs, t => pair.show('cheer', Math.floor(t / C.cheerMs), x));
                // (They stop with her at the door; he lets her in first.)
                const stop = chapel.x - C.brideAt;
                await w.walked(x, stop, C.speed, (at, px) => pair.show('pair', Math.floor(px / C.pairStep) % 8, at));
                pair.img.destroy();
                back(groom);
                back(bride);
                groom.x = stop + C.groomAt;
                groom.dir = 1;
                groom.sprite.anims.stop();
                groom.sprite.setFrame(groom.meta.stand);
                this.people.place(groom);
                const in_ = chapel.goIn(bride);
                await w.wait(C.afterHerMs);
                await chapel.walk(groom, chapel.x);
                await chapel.goIn(groom);
                await in_;
            })());

            await w.wait(C.beatMs);
            // --- The doors: the near one swings into Champs and shoves the PRIVATE EVENT stand along the wall; the far one opens as the first guest comes to it.
            const [near, far] = W.doors.map(id => s.bulkheads.find(b => b.id === id));
            let stand = [];
            if (near) {
                near.ajar = true;
                s.setBulkheadOpen(near, true);
                sfx.doorHeavy();
                stand = this.signAside(near.x);
            }
            // (The wedding's other stands, at the stairs in the lobby: out of the picture now, gone before the camera comes by them, as before.)
            const others = P.blockDrawings.filter(d => d.id === 'wedding').flatMap(d => d.items).filter(i => !stand.includes(i));
            others.forEach(i => i.setAlpha(0));
            cam.stopFollow();
            s.viewOverride = 12;
            s.dimHeld = true;
            for (const [i, id] of ['amb_wed_d', 'amb_wed_c', 'amb_wed_b', 'amb_wed_a'].entries()) {
                const p = take(id);
                if (!p) continue;
                going.push((async () => {
                    await w.wait(C.guestMs * (i + 0.5));
                    await chapel.walk(p, chapel.x, i === 0 && far ? at => {
                        if (far.open || at > far.x + C.doorAhead) return;
                        far.ajar = true;
                        s.setBulkheadOpen(far, true);
                        sfx.at(far.x, y).doorHeavy();
                    } : null);
                    await chapel.goIn(p);
                })());
            }
            // --- The planner last, the cake before her: turned round by way of facing us, the tray before her.
            going.push((async () => {
                await w.wait(C.plannerMs);
                if (side > 0) {
                    planner.show('front', 0, pl.x, 1);
                    load(pl.x, py - up);
                    await w.wait(C.turnMs);
                }
                tray.setFlipX(true);
                cake.setFlipX(true);
                await w.walked(pl.x, chapel.x, C.speed, (at, px) => {
                    const t = planner.show('carry', Math.floor(px / C.carryStep) % 8, at, -1);
                    load(Math.round(at) - t[0], py - t[1]);
                });
                await chapel.goIn(pl, { tray, cake, load, up, img: planner.img, show: planner.show });
                planner.img.destroy();
            })());

            // --- The camera, as it was: to the guests, on to the chapel's door, there till the last is in, and back to her.
            sfx.bells();
            await pan(W.lookX, W.y - HALF - 20, 1300);
            await pan(W.chapelX + 150, W.y - HALF - 20, 2600);
            stand.forEach(i => i.setAlpha(0));          // (taken away while the camera was at the chapel)
            await Promise.all(going);
            tray.destroy();
            cake.destroy();
            await pan(her.x, her.y - HALF, 1500);
            s.viewOverride = null;
            s.dimHeld = false;
            cam.startFollow(her, true, 0.15, 0.15);
            cam.setFollowOffset(0, HALF);
            for (const d of [near, far]) if (d) d.ajar = false;
            this.handing = false;
            P.setFlag('wedding');
            [...others, ...stand].forEach(i => i.setAlpha(1));
        });
    },

    // The chapel's door, held open: its opening (`WEDDING.opening`, px either side of where they turn in), and how someone goes through it.
    chapelDoor(doorX, y) {
        const w = this.world, people = this.people, C = WEDDING, x = doorX + C.turnAt, [a, b] = C.opening.map(d => doorX + d);
        // A picture (theirs, or the cake's) cut to [l, r), world px.
        const cut = (img, l, r) => {
            const fw = img.frame.width, left = img.x - fw * img.originX, p = Math.max(0, Math.min(fw, Math.round(l - left))), q = Math.max(0, Math.min(fw, Math.round(r - left)));
            img.setCrop(img.flipX ? fw - q : p, 0, Math.max(0, q - p), img.frame.height);
        };
        const still = (p, frame) => { p.sprite.anims.stop(); p.sprite.setFrame(frame); };
        return {
            x,
            // Along the floor to `to`, by their own step.
            walk: async (p, to, at = null) => {
                p.dir = to < p.x ? -1 : 1;
                people.place(p);
                people.anim(p, 'walk', { speed: C.speed / C.guestStep / C.walkFps });
                await w.walked(p.x, to, C.speed, x => { p.x = x; people.place(p); at?.(x); });
                still(p, p.meta.stand);
            },
            // In: their back to us at the door, a step through it (the frame's edges close over them), then off to the side inside, out of sight behind the wall.
            goIn: async (p, cake = null) => {
                // (With her back to us the tray is 3 px lower than from the side, on her forearms: her elbows end 30 px up.)
                const foot = cake ? y - cake.up + 3 : 0;
                // (The planner with the cake is a figure of the party's own sheet, both hands on the tray all the way in.)
                const sp = cake ? cake.img : p.sprite;
                if (!cake) {
                    p.x = x;
                    p.dir = 1;
                    people.place(p);
                    still(p, p.meta.back);
                } else cake.show('back', 0, x, 1);
                const y0 = sp.y;
                if (cake) {
                    // (Before her, her back to us: behind her.)
                    cake.load(x, foot);
                    cake.tray.setDepth(sp.depth - 0.002);
                    cake.cake.setDepth(sp.depth - 0.001);
                }
                const all = cake ? [sp, cake.tray, cake.cake] : [sp];
                await w.wait(C.backMs);
                await w.clock(C.inMs, t => {
                    const k = Math.min(1, t / C.inMs), wide = 24 * (1 - k);
                    sp.y = y0 - Math.round(k * C.inUp);
                    if (cake) cake.load(x, foot - Math.round(k * C.inUp));
                    all.forEach(i => cut(i, a - wide, b + wide));
                });
                if (!cake) people.anim(p, 'walk', { speed: C.speed / C.guestStep / C.walkFps });
                await w.walked(x, x + C.inside, C.speed, (at, px) => {
                    if (cake) cake.show('carry', Math.floor(px / C.carryStep) % 8, at, 1);
                    else {
                        p.x = at;
                        people.place(p);
                    }
                    sp.y = y0 - C.inUp;
                    if (cake) {
                        cake.load(at + 16, y - cake.up - C.inUp);
                        cake.tray.setDepth(sp.depth + 0.001);
                        cake.cake.setDepth(sp.depth + 0.002);
                    }
                    all.forEach(i => cut(i, a, b));
                });
                p.gone = true;
                p.items.forEach(i => i.setVisible(false));
                if (cake) { cake.tray.setVisible(false); cake.cake.setVisible(false); }
                sp.setCrop();
                sp.y = y0;
            },
        };
    },

    // The PRIVATE EVENT stand at Champs' door, shoved aside by the door's leaf. Gone by the time the camera is back (the user, 2026-12-17: "Only the sign still stays"): its block is lifted then.
    // Its pictures.
    signAside(doorX) {
        const d = this.P.blockDrawings.find(q => q.id === 'wedding' && Math.abs(q.items[0].x - doorX) < 40);
        for (const img of d?.items ?? []) this.scene.tweens.add({ targets: img, x: img.x + WEDDING.aside, duration: WEDDING.asideMs, ease: 'Quad.easeOut' });
        return d?.items ?? [];
    },
};
