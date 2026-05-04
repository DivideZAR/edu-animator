"""Scene: Mitochondria, ATP production (77.12-95.29s)."""
import math
from core.scene_base import BaseScene
from core.drawer import text_centered, glucose_molecule, mitochondrion, arrow, rounded_box, cell_membrane


class MitochondriaScene(BaseScene):
    def __init__(self):
        super().__init__("mitochondria", 18.17)

    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        my = H * 0.3

        # Membrane
        cell_membrane(draw, 0, W, my)
        ac = config.get("color_accent", (107, 203, 119))

        # Glucose molecules entering interior
        for i in range(5):
            gx = W // 2 - 200 + i * 100
            gy = my + 50 + i * 15
            glucose_molecule(draw, gx, gy, 0.8, (80, 160, 80))
            if local_t > 0.1:
                arrow(draw, (gx + 25, gy), (W // 2 - 50, H // 2 + 50), ac, width=2, head_size=8)

        # Mitochondrion
        mx, my2 = W // 2, H // 2 + 50
        mitochondrion(draw, mx, my2, 1.5)
        text_centered(draw, (mx, my2 - 60), "Mitochondrion",
                      config.get("_font_label"), (180, 120, 255))
        text_centered(draw, (mx, my2 - 35), '\u201cPowerhouse of the cell\u201d',
                      config.get("_font_small"), (200, 200, 220))

        # ATP molecules being produced
        if local_t > 0.3:
            for ai in range(8):
                at = self.clamp((local_t - 0.3 - ai * 0.03) * 2.5)
                if at > 0:
                    ax = mx + 60 + int(80 * math.cos(at * math.pi * 2 + ai * 0.7))
                    ay = my2 - 40 + ai * 15 + int(30 * math.sin(at * math.pi + ai))
                    rounded_box(draw, (ax - 25, ay - 10, ax + 25, ay + 10), 5, fill=(255, 255, 0))
                    text_centered(draw, (ax, ay), "ATP",
                                  config.get("_font_small"), (0, 0, 0))

        # Energy usage labels
        if local_t > 0.6:
            text_centered(draw, (mx + 200, my2 - 70), '\u2192 Energy for:',
                          config.get("_font_small"), (255, 255, 255))
            for ei, item in enumerate(["Muscle contraction", "Brain function", "Cell repair"]):
                text_centered(draw, (mx + 200, my2 - 40 + ei * 30), f'\u2022 {item}',
                              config.get("_font_small"), (200, 200, 220))

        # Chemical equation
        if local_t > 0.8:
            text_centered(draw, (W // 2, H - 80),
                          'C\u2086H\u2081\u2082O\u2086 + 6O\u2082 \u2192 6CO\u2082 + 6H\u2082O + ATP',
                          config.get("_font_body"), (255, 255, 0))
            text_centered(draw, (W // 2, H - 50), "Cellular Respiration",
                          config.get("_font_small"), (100, 100, 130))

        text_centered(draw, (W // 2, 40), "Cellular Respiration: Making Energy",
                      config.get("_font_body"), (255, 255, 0))
