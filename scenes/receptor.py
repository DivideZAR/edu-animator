"""Scene: Insulin binds to receptor, signal cascade (36.27-57.44s)."""
import math
from core.scene_base import BaseScene
from core.drawer import (
    text_centered, insulin_molecule, insulin_receptor, arrow,
    cell_membrane, circle, lerp_color
)


class ReceptorScene(BaseScene):
    def __init__(self):
        super().__init__("receptor", 21.17)

    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        my = H * 0.52
        rx, ry = W // 2, int(my)

        # Membrane
        cell_membrane(draw, 0, W, my)
        text_centered(draw, (W // 2, my + 25), "Cell Membrane",
                      config.get("_font_small"), (100, 100, 130))

        # Receptor
        insulin_receptor(draw, rx, ry, 1.2,
                         config.get("color_secondary", (255, 217, 61)))
        text_centered(draw, (rx, ry - 95), "Insulin Receptor",
                      config.get("_font_label"),
                      config.get("color_secondary", (255, 217, 61)))

        # Insulin binding to receptor arms
        for bi in range(3):
            bt = self.clamp((local_t - bi * 0.08) * 1.5)
            if bt > 0:
                tgt = [(-30, -45), (30, -45), (0, -25)][bi]
                ix = int(self.lerp(rx + tgt[0] + 200, rx + tgt[0], bt))
                iy = int(self.lerp(ry + tgt[1] - 200, ry + tgt[1], bt))
                insulin_molecule(draw, ix, iy, 0.7, bt * 4)

        # Lock/key metaphor
        if 0.2 < local_t < 0.5:
            text_centered(draw, (rx, ry - 125), '\u201cKey in a lock\u201d',
                          config.get("_font_label"), (255, 255, 0))

        # Signal cascade
        if local_t > 0.5:
            ct = self.clamp((local_t - 0.5) * 1.5)
            for si in range(6):
                sy = ry + 50 + si * 30
                da = self.clamp((ct - si * 0.07) * 4)
                if da > 0:
                    r = max(1, int(8 * da))
                    dx = int(30 * math.sin(si * 1.5 + t * 2))
                    circle(draw, rx + dx, sy, r,
                           lerp_color((100, 180, 255), (200, 200, 255), da))
            if ct > 0.3:
                arrow(draw, (rx + 60, ry + 50), (rx + 60, ry + 50 + 5 * 30),
                      (255, 255, 0), width=3)
                text_centered(draw, (rx + 90, ry + 50 + 75), "Signal cascade",
                              config.get("_font_small"), (255, 255, 0))

        text_centered(draw, (W // 2, 50), "Insulin Binds to Receptor",
                      config.get("_font_body"),
                      config.get("color_secondary", (255, 217, 61)))
