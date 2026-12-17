// A room whose whole back is one still picture (deck 5's Excursion Hall, Four Seasons and Seven Seas, the user, 2026-12-15;
// tools/build_excursion.py, tools/build_seasons.py, tools/build_sevenseas.py): the
// texture `<id>-room`, its layout the json `<id>`: just over the live sea and sky (the ship scene's `windowView`), which show
// through its empty panes. What stands in the room is the map's, in front of it. (Bliss and the Spinnaker, which have lights
// and people of their own, are src/world/bliss.js and src/world/spinnaker.js.)
// (`under` in the json: rows of the picture below the floor's line, the gym's own floor; its `height` is without them.)

export function roomPicture(world, def) {
    const s = world.scene, L = s.cache.json.get(def.id), top = def.y - L.height;
    s.worldLayer.add(s.add.image(def.x, top, `${def.id}-room`).setOrigin(0).setDepth(s.DEPTH.decor + 0.007));
    for (const [x, y, w, h] of L.panes) s.windowView.mask.fillRect(def.x + x, top + y, w, h);
}
