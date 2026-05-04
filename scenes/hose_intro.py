"""Scene: hose_intro (0-15s)."""
import math
from core.scene_base import BaseScene
from core.drawer import text_centered, circle, rounded_box

class HoseIntroScene(BaseScene):
    def __init__(self):
        super().__init__("hose_intro", 15.0)

    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        
        # Colors
        bg = config.get("color_background", (20, 25, 40))
        hose = config.get("color_hose_blue", (70, 150, 255))
        water = config.get("color_water_blue", (50, 180, 255))
        healthy = config.get("color_healthy_green", (100, 220, 120))
        font_body = config.get("_font_body")
        font_title = config.get("_font_title")

        # Background clearing is handled by framework, but we ensure layout bounds
        center_y = H // 2 + 50

        # Split screen separator
        draw.line([(W//2, 200), (W//2, H-100)], fill=(100, 100, 100), width=4)

        # Title Card (fades or slides out, but here we show it at the top continuously)
        title_text = config.get("scenes", {}).get(self.name, {}).get("title", "")
        text_centered(draw, (W//2, 100), title_text, font_title, (255, 255, 255))

        # --- Left Side: Garden Hose ---
        text_centered(draw, (W//4, 250), "Garden Hose", font_body, hose)
        
        # Hose body
        hose_rect = [100, center_y - 40, W//2 - 100, center_y + 40]
        rounded_box(draw, hose_rect, 10, hose, outline=None, width=0)
        
        # Water particles
        for i in range(10):
            # Particle loops based on time
            offset = (t * 200 + i * 50) % (W//2 - 200)
            px = 150 + offset
            py = center_y + math.sin(t * 5 + i) * 15
            circle(draw, px, py, 12, water)

        # --- Right Side: Blood Vessel ---
        text_centered(draw, (3*W//4, 250), "Blood Vessel", font_body, healthy)
        
        # Vessel body (drawn as outline/walls to show cross-section)
        draw.rectangle([W//2 + 100, center_y - 40, W - 100, center_y - 30], fill=healthy)
        draw.rectangle([W//2 + 100, center_y + 30, W - 100, center_y + 40], fill=healthy)
        
        # Blood cells
        for i in range(8):
            offset = (t * 250 + i * 60) % (W//2 - 200)
            px = W//2 + 150 + offset
            py = center_y + math.cos(t * 4 + i) * 10
            # Draw a stylized blood cell
            circle(draw, px, py, 15, (255, 100, 100))
            circle(draw, px, py, 8, (200, 50, 50))