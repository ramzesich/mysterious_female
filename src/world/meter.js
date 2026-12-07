// The bar she fills by holding E (the soft serve machine, the coffee station): grey, green, red from the bottom up, and
// her mark at `k` of it. `METER` in the config.
import { METER } from '../config.js';

export function drawMeter(g, x, y, k) {
    const H = METER.grey + METER.green + METER.red;
    g.clear().setVisible(true);
    g.fillStyle(0x2e222f, 1).fillRect(x - 1, y - 1, 9, H + 2);
    g.fillStyle(0xe83b3b, 1).fillRect(x, y, 7, METER.red);
    g.fillStyle(0x1ebc73, 1).fillRect(x, y + METER.red, 7, METER.green);
    g.fillStyle(0x9babb2, 1).fillRect(x, y + METER.red + METER.green, 7, METER.grey);
    const at = y + H - Math.round(Math.min(1, k) * H);
    g.fillStyle(0xffffff, 1).fillRect(x - 3, at - 1, 13, 2);
    g.fillStyle(0x2e222f, 1).fillRect(x - 3, at + 1, 13, 1);
}
