"""Scene: hose_pipe (65-80s)."""
import math
from core.scene_base import BaseScene
from core.drawer import text_centered

class HosePipeScene(BaseScene):
    def __init__(self):
        super().__init__("hose_pipe", 15.0)

    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        
        hose = config.get("color_hose_blue", (70, 150, 255))
        pipe_gray = config.get("color_pipe_gray", (140, 140, 150))
        rust_brown = config.get("color_rust_brown", (160, 110, 60))
        font_body = config.get("_font_body")

        title_text = config.get("scenes", {}).get(self.name, {}).get("title", "")
        text_centered(draw, (W//2, 100), title_text, font_body, (255, 255, 255))

        center_y = H // 2 + 50
        
        # Morphing calculation
        morph = self.smoothstep(self.clamp(local_t * 2, 0, 1))
        
        # Blend colors
        curr_r = int(self.lerp(hose[0], pipe_gray[0], morph))
        curr_g = int(self.lerp(hose[1], pipe_gray[1], morph))
        curr_b = int(self.lerp(hose[2], pipe_gray[2], morph))
        current_color = (curr_r, curr_g, curr_b)

        # Draw Pipe/Hose body
        draw.rectangle([200, center_y - 60, W - 200, center_y + 60], fill=current_color)

        # Add crust/rust as it morphs
        if morph > 0:
            for i in range(15):
                rx = 250 + i * 100
                draw.rectangle([rx, center_y - 65, rx + 40, center_y - 50], fill=rust_brown)
                draw.rectangle([rx + 30, center_y + 50, rx + 70, center_y + 65], fill=rust_brown)
                
        # Draw sugar cubes sticking inside
        sugar_progress = self.clamp((local_t - 0.5) * 2, 0, 1)
        if sugar_progress > 0:
            for i in range(20):
                # Staggered positions
                sx = 250 + (i * 70)
                sy_top = center_y - 45 + (i % 3) * 5
                sy_bottom = center_y + 25 + (i % 2) * 10
                
                # Fade in sugar cubes (white squares)
                alpha_white = int(self.lerp(0, 255, sugar_progress))
                cube_color = (alpha_white, alpha_white, alpha_white)
                
                # Draw top row cubes
                draw.rectangle([sx, sy_top, sx + 15, sy_top + 15], fill=cube_color)
                # Draw bottom row cubes
                draw.rectangle([sx + 30, sy_bottom, sx + 45, sy_bottom + 15], fill=cube_color)