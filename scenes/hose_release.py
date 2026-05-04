"""Scene: hose_release (80-90s)."""
import math
from core.scene_base import BaseScene
from core.drawer import text_centered, rounded_box, circle, arrow

class HoseReleaseScene(BaseScene):
    def __init__(self):
        super().__init__("hose_release", 10.0)

    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        
        hose = config.get("color_hose_blue", (70, 150, 255))
        pipe_gray = config.get("color_pipe_gray", (140, 140, 150))
        water = config.get("color_water_blue", (50, 180, 255))
        food_c = config.get("color_food_warm", (240, 200, 100))
        healthy = config.get("color_healthy_green", (100, 220, 120))
        thumb_c = config.get("color_thumb_skin", (240, 200, 170))
        
        font_body = config.get("_font_body")

        title_text = config.get("scenes", {}).get(self.name, {}).get("title", "")
        text_centered(draw, (W//2, 100), title_text, font_body, (255, 255, 255))

        center_y = H // 2 + 100
        nozzle_x = W // 2 - 100

        # Restoration morphing
        restore = self.smoothstep(self.clamp(local_t * 2, 0, 1))
        
        curr_r = int(self.lerp(pipe_gray[0], hose[0], restore))
        curr_g = int(self.lerp(pipe_gray[1], hose[1], restore))
        curr_b = int(self.lerp(pipe_gray[2], hose[2], restore))
        current_color = (curr_r, curr_g, curr_b)

        # Draw Hose
        draw.rectangle([100, center_y - 60, nozzle_x, center_y + 60], fill=current_color)
        draw.rectangle([nozzle_x, center_y - 70, nozzle_x + 40, center_y + 70], fill=(200, 200, 200))

        # Thumb lifting up
        thumb_y = self.lerp(center_y - 50, center_y - 350, restore)
        if thumb_y < center_y - 60: # Keep drawing thumb until it's off high enough
            rounded_box(draw, [nozzle_x - 30, thumb_y - 150, nozzle_x + 70, thumb_y + 50], 40, thumb_c, outline=None, width=0)

        # Normal Water spray returns
        spray_origin_x = nozzle_x + 40
        for i in range(15):
            px = spray_origin_x + ((t * 400 + i * 60) % 800)
            py = center_y + math.sin(t * 4 + i) * 20 + ((px - spray_origin_x) * 0.1) # Gentle arc
            circle(draw, int(px), int(py), 12, water)

        # Food icons appearing (Fixing insulin resistance)
        if restore > 0.5:
            icon_alpha = self.clamp((restore - 0.5) * 2, 0, 1)
            icon_y = int(self.lerp(center_y - 100, center_y - 200, icon_alpha))
            
            # Veggie icon (broccoli shape)
            circle(draw, 250, icon_y, 30, healthy)
            circle(draw, 230, icon_y + 20, 25, healthy)
            circle(draw, 270, icon_y + 20, 25, healthy)
            draw.rectangle([240, icon_y + 20, 260, icon_y + 60], fill=healthy)
            
            # Grain icon (wheat stalk)
            draw.line([(350, icon_y + 60), (380, icon_y - 20)], fill=food_c, width=6)
            for j in range(4):
                draw.ellipse([350 + j*8, icon_y + 20 - j*10, 365 + j*8, icon_y + 35 - j*10], fill=food_c)
                draw.ellipse([365 + j*8, icon_y + 15 - j*10, 380 + j*8, icon_y + 30 - j*10], fill=food_c)

            text_centered(draw, (300, icon_y - 60), "Whole Foods", config.get("_font_label"), (255, 255, 255))
            arrow(draw, (300, icon_y + 70), (300, center_y - 70), healthy, 6, 15)