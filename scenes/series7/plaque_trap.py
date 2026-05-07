"""Scene: plaque_trap (90–135s).

Layer-by-layer plaque buildup, rupture mechanism, heart attack/stroke.
Shows:
  - Longitudinal artery cross-section (tube view)
  - Cholesterol layers building up from one wall inward
  - Plaque cap forming on top
  - Rupture animation (plaque bursts open)
  - Blood clot (thrombus) forming post-rupture
  - Heart icon with blocked coronary vessel
  - Title HUD and annotation labels
"""
import math
from core.scene_base import BaseScene
from core.drawer import (
    circle, rounded_box, arrow, text_centered, lerp_color
)


class PlaqueTraapScene(BaseScene):
    def __init__(self):
        super().__init__("plaque_trap", 45)

    # ------------------------------------------------------------------ helpers
    def _draw_artery_tube(self, draw, cx, cy, length, outer_h, wall_thickness,
                          wall_col, lumen_col):
        """Horizontal artery cross-section (longitudinal)."""
        x0 = cx - length // 2
        x1 = cx + length // 2
        # Top wall
        draw.rectangle([(x0, cy - outer_h // 2),
                         (x1, cy - outer_h // 2 + wall_thickness)],
                        fill=wall_col)
        # Bottom wall
        draw.rectangle([(x0, cy + outer_h // 2 - wall_thickness),
                         (x1, cy + outer_h // 2)],
                        fill=wall_col)
        # Lumen
        draw.rectangle([(x0, cy - outer_h // 2 + wall_thickness),
                         (x1, cy + outer_h // 2 - wall_thickness)],
                        fill=lumen_col)
        # End caps
        draw.rectangle([(x0, cy - outer_h // 2),
                         (x0 + 4, cy + outer_h // 2)], fill=wall_col)
        draw.rectangle([(x1 - 4, cy - outer_h // 2),
                         (x1, cy + outer_h // 2)], fill=wall_col)

    def _draw_plaque_layers(self, draw, plaque_cx, cy, lumen_top, num_layers,
                             max_height, ruptured, rupture_pct):
        """Plaque growing up from lumen_top, building layers."""
        layer_h   = max_height // max(num_layers, 1)
        cols = [
            (255, 217, 61),   # bright cholesterol
            (220, 180, 40),
            (190, 140, 40),
            (160, 110, 60),   # rust-brown oxidised
            (140, 90,  50),
            (120, 70,  40),
        ]
        pw = 260  # plaque width

        for i in range(num_layers):
            y0 = lumen_top - (i + 1) * layer_h
            y1 = lumen_top - i * layer_h
            col = cols[min(i, len(cols) - 1)]

            if ruptured and i == num_layers - 1:
                # Top cap ruptures: draw with jagged split
                split_x = plaque_cx + int(20 * math.sin(rupture_pct * 10))
                # Left half
                draw.rectangle([(plaque_cx - pw // 2, y0),
                                  (split_x - 4, y1)], fill=col)
                # Right half (shifted up)
                shift = int(rupture_pct * 18)
                draw.rectangle([(split_x + 4, y0 - shift),
                                  (plaque_cx + pw // 2, y1 - shift)], fill=col)
                # Rupture gap
                rupture_col = (255, 60, 60)
                draw.rectangle([(split_x - 3, y0 - 4),
                                  (split_x + 3, y1 + 4)], fill=rupture_col)
                # Crack lines
                for j in range(5):
                    cx2 = split_x + int(j * 6 - 15)
                    draw.line([(cx2, y0), (cx2 + 8, y1)],
                              fill=rupture_col, width=1)
            else:
                draw.rectangle([(plaque_cx - pw // 2, y0),
                                  (plaque_cx + pw // 2, y1)], fill=col)

            # Layer label on right side
            if i < 3:
                label = ["1st layer", "2nd layer", "3rd layer"][i]
                text_centered(draw, (plaque_cx + pw // 2 + 60, (y0 + y1) // 2),
                              label, None, (200, 180, 100))

    def _draw_thrombus(self, draw, cx, cy, r, pct):
        """Dark red blood clot forming after rupture."""
        if pct <= 0:
            return
        tr = int(r * pct)
        clot_col = (180, 20, 20)
        circle(draw, cx, cy, tr, clot_col, (255, 60, 60), 2)
        if pct > 0.5:
            text_centered(draw, (cx, cy + tr + 16),
                          "THROMBUS", None, (255, 60, 60))
            text_centered(draw, (cx, cy + tr + 36),
                          "(blood clot)", None, (200, 140, 140))

    def _draw_heart(self, draw, cx, cy, scale, blocked_pct):
        """Simple heart silhouette with blocked coronary artery indicator."""
        # Two overlapping circles for top humps
        hr = int(28 * scale)
        c1x = cx - hr // 2
        c2x = cx + hr // 2
        hy  = cy - hr // 3
        heart_col = lerp_color((220, 60, 80), (180, 30, 30), blocked_pct)
        circle(draw, c1x, hy, hr, heart_col)
        circle(draw, c2x, hy, hr, heart_col)
        # Bottom triangle point
        pts = [c1x - hr, hy + hr // 2,
               c2x + hr, hy + hr // 2,
               cx,       cy + int(60 * scale)]
        draw.polygon(pts, fill=heart_col)
        # Coronary artery line (blocked)
        draw.line([(cx - 10, hy), (cx - 10, cy + 20)],
                  fill=(255, 255, 255), width=2)
        if blocked_pct > 0.3:
            block_y = hy + int(blocked_pct * 20)
            circle(draw, cx - 10, block_y, int(8 * blocked_pct),
                   (255, 217, 61), (255, 60, 60), 2)
        if blocked_pct > 0.7:
            text_centered(draw, (cx, cy + int(80 * scale)),
                          "BLOCKED!", None, (255, 60, 60))

    # ------------------------------------------------------------------ render
    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        scene_cfg = config.get("scenes", {}).get("plaque_trap", {})

        py_c = config.get("color_plaque_yellow",    (255, 217, 61))
        ir   = config.get("color_inflammation_red", (255, 80, 80))
        ap   = config.get("color_artery_pink",      (255, 180, 180))
        rc   = config.get("color_rust_brown",       (160, 110, 60))
        bg   = config.get("color_background",       (20, 25, 40))

        # ---- Phase timing ----
        # 0.00–0.20: artery appears
        # 0.20–0.60: plaque layers build up (1 layer per 0.08 local_t)
        # 0.60–0.75: unstable plaque cap forms (darkens)
        # 0.75–0.90: RUPTURE animation
        # 0.90–1.00: thrombus forms, heart blocked, conclusion text

        artery_appear = self.smoothstep(self.clamp(local_t / 0.20, 0, 1))
        raw_layers    = self.clamp((local_t - 0.20) / 0.40, 0, 1)
        num_layers    = int(raw_layers * 6)
        ruptured      = local_t > 0.75
        rupture_pct   = self.smoothstep(self.clamp((local_t - 0.75) / 0.15, 0, 1))
        thrombus_pct  = self.smoothstep(self.clamp((local_t - 0.88) / 0.12, 0, 1))

        # ---- Artery tube (centre) ----
        artery_cx  = W // 2 - 80
        artery_cy  = H // 2 + 20
        tube_len   = int(600 * artery_appear)
        outer_h    = int(200 * artery_appear)
        wall_thick = int(20 * artery_appear)
        lumen_top  = artery_cy - outer_h // 2 + wall_thick + 2

        if outer_h > 4:
            wall_col  = lerp_color((100, 80, 60), (180, 120, 80), raw_layers * 0.5)
            lumen_col = (140, 30, 50)
            self._draw_artery_tube(draw, artery_cx, artery_cy, tube_len,
                                   outer_h, wall_thick, wall_col, lumen_col)

            # Flowing RBCs in lumen
            lumen_inner_h = outer_h - 2 * wall_thick
            for i in range(8):
                phase = (t * 0.25 + i / 8.0) % 1.0
                rx = int(artery_cx - tube_len // 2 + phase * tube_len)
                ry = artery_cy + int(math.sin(t * 2 + i) * lumen_inner_h * 0.25)
                self._draw_rbc_inline(draw, rx, ry, 10)

        # ---- Plaque layers ----
        if num_layers > 0 and outer_h > 4:
            max_plaque_h = int(outer_h * 0.55)
            self._draw_plaque_layers(
                draw, artery_cx, artery_cy, lumen_top,
                num_layers, max_plaque_h, ruptured, rupture_pct)

        # ---- Rupture flash ----
        if ruptured and rupture_pct > 0.1:
            flash_alpha = int(self.clamp(rupture_pct * 2 - 1.0, 0, 0.5) * 255)
            if flash_alpha > 0:
                draw.rectangle([(0, 0), (W, H)],
                                fill=(255, 60, 60))

        # ---- Thrombus ----
        if thrombus_pct > 0:
            tcx = artery_cx - 40
            tcy = lumen_top + 30
            self._draw_thrombus(draw, tcx, tcy, 45, thrombus_pct)

        # ---- Heart icon (right) ----
        heart_cx = W // 2 + 340
        heart_cy = H // 2 - 20
        if local_t > 0.40:
            blocked = self.clamp((local_t - 0.40) / 0.50, 0, 1)
            self._draw_heart(draw, heart_cx, heart_cy, 1.0, blocked * raw_layers)

        # ---- Root cause annotation ----
        if local_t > 0.65:
            fade = self.clamp((local_t - 0.65) * 4, 0, 1)
            lines = [
                ("Inflammation = root cause", (255, 80, 80)),
                ("Cholesterol = the repair tool", (255, 217, 61)),
                ("Chronic friction = the real killer", (255, 140, 60)),
            ]
            for li, (line, col) in enumerate(lines):
                lc = lerp_color(bg, col, fade)
                text_centered(draw, (W // 2 + 340, artery_cy + 80 + li * 32),
                              line, None, lc)

        # ---- HUD ----
        title = scene_cfg.get("title", "The Plaque Trap")
        sub   = scene_cfg.get("subtitle", "Layer by layer — until rupture")
        text_centered(draw, (W // 2, 48),
                      title, config.get("_font_title"), (255, 255, 255))
        text_centered(draw, (W // 2, 92),
                      sub, config.get("_font_body"), (255, 200, 80))

        bar_w = int(W * local_t)
        draw.rectangle([(0, H - 4), (bar_w, H)], fill=(255, 80, 80))

    def _draw_rbc_inline(self, draw, cx, cy, r):
        draw.ellipse([(cx - r, cy - int(r * 0.6)),
                      (cx + r, cy + int(r * 0.6))],
                     fill=(200, 40, 40), outline=(180, 30, 30), width=1)
