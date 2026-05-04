"""Scene: hose_thumb (40-65s)."""
import math
import random
from core.scene_base import BaseScene
from core.drawer import text_centered, rounded_box, circle, arrow

class HoseThumbScene(BaseScene):
    def __init__(self):
        super().__init__("hose_thumb", 25.0)
        self.droplets = []
        for _ in range(50):
            self.droplets.append((random.random(), random.random(), random.random()))

    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        
        hose = config.get("color_hose_blue", (70, 150, 255))
        water = config.get("color_water_blue", (50, 180, 255))
        thumb_c = config.get("color_thumb_skin", (240, 200, 170))
        font_body = config.get("_font_body")
        font_label = config.get("_font_label")

        title_text = config.get("scenes", {}).get(self.name, {}).get("title", "")
        text_centered(draw, (W//2, 100), title_text, font_body, (255, 255, 255))

        center_y = H // 2 + 100
        nozzle_x = W // 2 - 100

        # Draw Hose Nozzle
        draw.rectangle([100, center_y - 60, nozzle_x, center_y + 60], fill=hose)
        draw.rectangle([nozzle_x, center_y - 70, nozzle_x + 40, center_y + 70], fill=(200, 200, 200))

        # Thumb pressing down
        press_amount = self.smoothstep(self.clamp(local_t * 3 - 0.2, 0, 1))
        thumb_y = self.lerp(center_y - 300, center_y - 50, press_amount)
        rounded_box(draw, [nozzle_x - 30, thumb_y - 150, nozzle_x + 70, thumb_y + 50], 40, thumb_c, outline=None, width=0)

        # Brain / Stress signal
        brain_x, brain_y = 200, 250
        circle(draw, brain_x, brain_y, 40, (255, 100, 200))
        circle(draw, brain_x + 30, brain_y - 20, 35, (255, 100, 200))
        circle(draw, brain_x + 50, brain_y + 10, 30, (255, 100, 200))
        text_centered(draw, (brain_x + 30, brain_y + 60), "Fight or Flight", font_label, (255, 255, 255))
        
        # Stress signal arrows
        if press_amount > 0:
            arrow(draw, (brain_x + 100, brain_y), (nozzle_x - 50, thumb_y - 50), (255, 50, 50), 4, 15)

        # Water spray
        spray_origin_x = nozzle_x + 40
        spray_origin_y = center_y + 20 # Thumb presses top, water shoots from bottom half

        for i, (r1, r2, r3) in enumerate(self.droplets):
            speed = 800 + r1 * 600
            if press_amount < 0.1:
                # Gentle flow before press
                angle = (r2 - 0.5) * 0.2
                speed = 300 + r1 * 200
            else:
                # Violent spray
                angle = (r2 - 0.5) * (1.5 * press_amount) - (0.5 * press_amount)
            
            life = (t * 2 + r3) % 1.0
            dx = math.cos(angle) * speed * life
            dy = math.sin(angle) * speed * life + (500 * life * life) # gravity
            
            px = spray_origin_x + dx
            py = spray_origin_y + dy
            
            if px < W and py < H:
                circle(draw, int(px), int(py), int(6 + r1 * 6), water)