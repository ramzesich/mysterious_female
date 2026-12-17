// A steel wire rope, as the drill's winch has wound on its drum (the user, 2026-11-21: "make it similar to the cable
// that's on the coil", then every boat's cables made the same): 3 px wide, its two edges dark, its middle a twist of
// light and dark every two rows, in the winch picture's own greys (tools/build_drill.py). Drawn into a Graphics from
// `y0` down to `y1` (both world px), centred on column `x`; the twist counts from `y0`, where the rope hangs from.
export const WIRE = { edge: 0x1a1f23, light: 0x6b6b68, dark: 0x41464b };

// (`wash`, 0 to 1, how far toward the figures' wash colour: the drill's cable up from its winch, washed with its man.)
export const WIRE_WASH = 0xe9dfcc;
const toward = (c, k) => [16, 8, 0].reduce((sum, b) => sum | Math.round(((c >> b) & 255) + (((WIRE_WASH >> b) & 255) - ((c >> b) & 255)) * k) << b, 0);

export function wire(g, x, y0, y1, wash = 0) {
    const h = Math.round(y1 - y0);
    if (h <= 0) return g;
    g.fillStyle(toward(WIRE.edge, wash), 1).fillRect(x - 1, y0, 1, h).fillRect(x + 1, y0, 1, h);
    g.fillStyle(toward(WIRE.dark, wash), 1).fillRect(x, y0, 1, h);
    g.fillStyle(toward(WIRE.light, wash), 1);
    for (let y = 0; y < h; y += 4) g.fillRect(x, y0 + y, 1, Math.min(2, h - y));
    return g;
}
