"""Scene: Pancreas releases insulin (21.89-36.27s)."""
import math
from core.scene_base import BaseScene
from core.drawer import text_centered, glucose_molecule, insulin_molecule


class PancreasScene(BaseScene):
    def __init__(self):
        super().__init__("pancreas", 14.38)

    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        ac = config.get("color_accent", (107, 203, 119))
        pc = config.get("color_primary", (255, 107, 107))

        # Background glucose
        for i in range(10):
            gx = (i * 200 + int(t * 40) % W) % W
            gy = 100 + i * 30 % 300
            glucose_molecule(draw, gx, gy, 0.7, ac)

        # Pancreas label
        py = H // 2 - 100
        draw.rounded_rectangle([70, py - 35, 190, py + 35], 25, fill=pc)
        text_centered(draw, (130, py - 60), "Pancreas",
                      config.get("_font_label"), pc)
        text_centered(draw, (130, py + 55), "\u03b2-cells release insulin",
                      config.get("_font_small"), (200, 200, 220))

        # Insulin molecules being released — they stream across the screen
        for i in range(12):
            rt = i * 0.04
            if local_t > rt:
                rlt = self.clamp((local_t - rt) / (1 - rt))
                ix = int(self.lerp(190, W, rlt))
                iy = py - 20 + (i - 5) * 12 + int(20 * math.sin(rlt * math.pi * 3 + i))
                insulin_molecule(draw, ix, iy, 0.6, rlt * 6)
                if i == 0:
                    text_centered(draw, (ix + 30, iy - 15), "Insulin",
                                  config.get("_font_small"), (255, 255, 255))

        text_centered(draw, (W // 2, 50), "Pancreas Releases Insulin",
                      config.get("_font_body"), pc)
