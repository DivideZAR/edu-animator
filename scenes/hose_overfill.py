"""Scene: hose_overfill (15-40s)."""
import math
from core.scene_base import BaseScene
from core.drawer import text_centered, circle, arrow

class HoseOverfillScene(BaseScene):
    def __init__(self):
        super().__init__("hose_overfill", 25.0)

    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        
        hose = config.get("color_hose_blue", (70, 150, 255))
        water = config.get("color_water_blue", (50, 180, 255))
        pressure = config.get("color_pressure_red", (255, 80, 80))
        font_body = config.get("_font_body")
        font_label = config.get("_font_label")

        title_text = config.get("scenes", {}).get(self.name, {}).get("title", "")
        text_centered(draw, (W//2, 100), title_text, font_body, (255, 255, 255))

        center_y = H // 2 + 50

        # Animate hose bulging
        bulge_amount = self.clamp(local_t * 2, 0, 1) # Full bulge by 50% of scene
        pulsation = math.sin(t * 5) * 10 * bulge_amount
        thickness = 40 + (30 * bulge_amount) + pulsation
        
        # Color shifting towards red pressure
        current_hose_color = (
            int(self.lerp(hose[0], pressure[0], bulge_amount * 0.8)),
            int(self.lerp(hose[1], pressure[1], bulge_amount * 0.8)),
            int(self.lerp(hose[2], pressure[2], bulge_amount * 0.8))
        )

        # Draw Hose
        draw.rectangle([200, center_y - thickness, W - 200, center_y + thickness], fill=current_hose_color)
        
        # Water inside
        for i in range(25):
            px = 200 + ((t * 300 + i * 80) % (W - 400))
            spread = thickness - 15
            py = center_y + math.sin(t * 3 + i * 2.5) * spread
            circle(draw, px, py, 12 + (bulge_amount*5), water)

        # Kidneys at top
        kidney_y = center_y - 250
        draw.ellipse([W//2 - 100, kidney_y - 60, W//2 - 20, kidney_y + 20], fill=(150, 50, 50))
        draw.ellipse([W//2 + 20, kidney_y - 60, W//2 + 100, kidney_y + 20], fill=(150, 50, 50))
        text_centered(draw, (W//2, kidney_y - 80), "Kidneys", font_label, (255, 255, 255))

        # Arrows pumping sodium and water into hose
        if local_t > 0.1:
            arrow_progress = (t * 2) % 1.0
            ay = self.lerp(kidney_y + 30, center_y - thickness - 10, arrow_progress)
            arrow(draw, (W//2 - 50, ay - 20), (W//2 - 50, ay), (200, 200, 200), 4, 10)
            arrow(draw, (W//2 + 50, ay - 20), (W//2 + 50, ay), (200, 200, 200), 4, 10)
            
            text_centered(draw, (W//2 - 80, ay - 30), "Na+", font_label, (255, 255, 0))
            text_centered(draw, (W//2 + 80, ay - 30), "H2O", font_label, water)