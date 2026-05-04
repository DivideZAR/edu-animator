"""Scene: Rising blood glucose after a meal (5.79-21.89s)."""
import math
from core.scene_base import BaseScene
from core.drawer import text_centered, glucose_molecule, arrow, circle


class BloodstreamScene(BaseScene):
    def __init__(self):
        super().__init__("bloodstream", 16.1)

    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        ac = config.get("color_accent", (107, 203, 119))

        # Floating glucose molecules
        for i in range(18):
            speed = 0.2 + (i % 5) * 0.05
            gx = (i * 110 + int(t * speed * 60) % W) % W
            gy = 150 + (i * 43 + int(math.sin(t * 2 + i) * 30)) % 450
            glucose_molecule(draw, gx, gy, 0.6 + (i % 3) * 0.2, ac)

        # Title
        text_centered(draw, (W // 2, 50), "Bloodstream: Rising Glucose Levels",
                      config.get("_font_body"), (255, 150, 150))

        # Rising arrow
        if local_t > 0.3:
            at = self.clamp((local_t - 0.3) * 2)
            ys = 400
            ye = int(self.lerp(400, 150, at))
            arrow(draw, (W // 2, ys), (W // 2, ye), (255, 100, 100), width=4)
            text_centered(draw, (W // 2 - 80, (ys + ye) // 2 - 10), "Rising",
                          config.get("_font_small"), (255, 100, 100))
            text_centered(draw, (W // 2 - 80, (ys + ye) // 2 + 15), "blood sugar",
                          config.get("_font_small"), (255, 100, 100))

        # Meal icon
        if local_t < 0.5:
            circle(draw, 160, 280, 50, (255, 200, 100), (255, 255, 255), 3)
            draw.text((160, 280), "\u2615", font=config.get("_font_title"),
                      fill=(0, 0, 0), anchor="mm")
            text_centered(draw, (160, 350), "Meal",
                          config.get("_font_small"), (200, 200, 220))
