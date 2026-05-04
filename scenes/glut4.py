"""Scene: GLUT4 translocation, glucose enters cell (57.44-77.12s)."""
import math
from core.scene_base import BaseScene
from core.drawer import text_centered, glucose_molecule, glut4_channel, arrow, cell_membrane, circle


class Glut4Scene(BaseScene):
    def __init__(self):
        super().__init__("glut4", 19.68)

    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        my = H * 0.52
        ac = config.get("color_accent", (107, 203, 119))
        tx, ty = W // 2 + 200, int(my)

        # Membrane
        cell_membrane(draw, 0, W, my)
        text_centered(draw, (W // 2, my + 25), "Cell Membrane",
                      config.get("_font_small"), (100, 100, 130))

        # GLUT4 vesicles in cytoplasm
        for vx, vy in [(W // 3, my + 100), (2 * W // 3 - 50, my + 150), (W // 2 + 100, my + 80)]:
            circle(draw, vx, vy, 25, (80, 160, 80), ac, 2)
            text_centered(draw, (vx, vy), "GLUT4",
                          config.get("_font_small"), (255, 255, 255))

        # Vesicle fusion with membrane at right side
        if local_t > 0.2:
            fuse_t = self.clamp((local_t - 0.2) * 1.2)

            # Vesicle moving up
            cvy = int(self.lerp(my + 120, my, fuse_t))
            circle(draw, tx, cvy, 22, (80, 160, 80), ac, 2)
            arrow(draw, (tx, my + 120), (tx, cvy), (255, 255, 0), width=2, head_size=8)

            if fuse_t > 0.7:
                opn = self.clamp((fuse_t - 0.7) * 4)
                glut4_channel(draw, tx, ty, 1.2, opn)
                text_centered(draw, (tx, ty - 35), "GLUT4 Transporter",
                              config.get("_font_label"), ac)

            # Glucose entering through channel
            if fuse_t > 0.5:
                for gi in range(6):
                    gt = self.clamp((fuse_t - 0.5 - gi * 0.05) * 2.5)
                    if gt > 0:
                        gx = tx + (gi - 2) * 18 + int(12 * math.sin(gt * math.pi * 2 + gi))
                        gy = int(self.lerp(ty - 80, ty + 150, gt))
                        if gy < ty + 5:
                            glucose_molecule(draw, gx, gy, 0.6, ac)
                        else:
                            # Inside cell — simple circle
                            circle(draw, gx, gy, 8, (80, 160, 80), (255, 255, 255), 2)

        text_centered(draw, (W // 2, 50), "Glucose Enters the Cell",
                      config.get("_font_body"), ac)
