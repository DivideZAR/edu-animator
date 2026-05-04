"""Scene: Conclusion + Type 2 Diabetes (95.29-120s)."""
from core.scene_base import BaseScene
from core.drawer import text_centered


class ConclusionScene(BaseScene):
    def __init__(self):
        super().__init__("conclusion", 24.71)  # 95.29 to 120

    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        pc = config.get("color_primary", (255, 107, 107))

        # Solid black background
        draw.rectangle([(0, 0), (W, H)], fill=(0, 0, 0))

        # Title
        text_centered(draw, (W // 2, H // 3), "Type 2 Diabetes",
                      config.get("_font_title"), pc)

        # Bullet points with staggered fade-in
        points = [
            "Cells become resistant to insulin",
            "Glucose cannot enter cells effectively",
            "Blood sugar levels remain high",
            "Leads to metabolic complications",
        ]
        for i, pt in enumerate(points):
            pa = self.clamp((local_t - 0.15 - i * 0.06) * 3)
            # Scale the color brightness for fade effect
            gray = int(255 * pa)
            color = (gray, gray, gray)
            text_centered(draw, (W // 2, H // 2 - 60 + i * 40), pt,
                          config.get("_font_body"), color)

        # Closing message
        if local_t > 0.6:
            text_centered(draw, (W // 2, H - 100),
                          "Understanding insulin = Understanding metabolic health",
                          config.get("_font_label"), pc)
            text_centered(draw, (W // 2, H - 60), "Thanks for watching!",
                          config.get("_font_label"), (200, 200, 220))
