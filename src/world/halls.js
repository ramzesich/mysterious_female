// The stair and lift halls (the user's, 2026-12-17; tools/build_halls.py): the same back in all twenty-seven, over the wall's
// tiles and behind everything else in the hall, and on its five panels pictures of their own, another set on each deck. A
// panel is left bare where the directory board hangs, where a door swings into the hall over it, or where a sign is
// (`def.halls`: tools/build_world.py's `stair_halls`). The flights and the lifts are the ship scene's (`hallFlight`, `buildLift`).

export function stairHalls(world, def) {
    const s = world.scene, L = s.cache.json.get('halls'), depth = s.DEPTH.decor - 0.04;
    world.hallArt = {};         // (by its frame's name: the carpenter on deck 11 has one down while he works)
    for (const { core, deck, x, y, bare } of def.halls) {
        s.worldLayer.add(s.add.image(x, y - L.height, 'halls-room').setOrigin(0).setDepth(depth));
        L.halls[`${core}-${deck}`].forEach(([frame, px, top], k) => {
            if (bare.includes(k)) return;
            const pic = world.hallArt[frame] = s.add.image(x + px, y - L.height + top, 'halls-art', frame).setOrigin(0).setDepth(depth + 0.01);
            s.worldLayer.add(pic);
        });
    }
}
