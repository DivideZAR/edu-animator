"""Scene: safety_valve (30-60s) — Healthy pressure diuresis vs. insulin-forced sodium reabsorption."""
import math
from core.scene_base import BaseScene
from core.drawer import (
    text_centered, arrow, circle, rounded_box, cell_membrane, insulin_molecule
)


class Safety_ValveScene(BaseScene):
    def __init__(self):
        super().__init__("safety_valve", 30)

    def _draw_kidney_bean(self, draw, cx, cy, scale, fill_color, outline=(255,255,255)):
        rx = int(50 * scale)
        ry = int(72 * scale)
        draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry],
                     fill=fill_color, outline=outline, width=2)
        draw.ellipse([cx - rx, cy - int(ry * 0.3), cx + int(rx * 0.15), cy + int(ry * 0.3)],
                     fill=(20, 25, 40))
        inner = (min(fill_color[0]+25, 255), min(fill_color[1]+25, 255), min(fill_color[2]+25, 255))
        draw.ellipse([cx + int(rx * 0.05), cy - int(ry * 0.5),
                      cx + int(rx * 0.8),  cy + int(ry * 0.5)],
                     fill=inner)

    def _draw_water_drop(self, draw, cx, cy, r, color):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
        pts = [(cx, cy - r - int(r * 1.2)), (cx - r, cy - r // 2), (cx + r, cy - r // 2)]
        draw.polygon(pts, fill=color)

    def _draw_sodium_ion(self, draw, cx, cy, r, color=(255, 160, 60)):
        circle(draw, cx, cy, r, color, (255, 255, 255), 1)
        # "Na+" label
        # We skip text inside tiny circle to avoid clutter; use colour only

    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        bg   = tuple(config.get("color_background", (20, 25, 40)))
        wht  = (255, 255, 255)
        hg   = tuple(config.get("color_healthy_green", (100, 220, 120)))
        pr   = tuple(config.get("color_pressure_red",  (255, 80, 80)))
        wb   = tuple(config.get("color_water_blue",    (50, 180, 255)))
        ins  = tuple(config.get("color_insulin",       (255, 217, 61)))
        mut  = tuple(config.get("color_muted",         (160, 170, 200)))
        sod  = tuple(config.get("color_sodium",        (255, 160, 60)))

        font_title = config.get("_font_title")
        font_body  = config.get("_font_body")
        font_label = config.get("_font_label")
        font_small = config.get("_font_small")

        lt = local_t

        # ── Heading ──────────────────────────────────────────────────────
        sc = config.get("scenes", {}).get("safety_valve", {})
        text_centered(draw, (W // 2, 55),
                      sc.get("title", "The Kidney's Safety Valve"), font_title, wht)
        text_centered(draw, (W // 2, 110),
                      sc.get("subtitle", ""), font_body, mut)
        draw.line([(80, 140), (W - 80, 140)], fill=(60, 70, 100), width=2)

        # ── Split screen divider ─────────────────────────────────────────
        mid_x = W // 2
        divider_appear = self.smoothstep(self.clamp(lt * 5, 0, 1))
        draw.line([(mid_x, 155), (mid_x, H - 40)],
                  fill=(80, 90, 130), width=int(2 * divider_appear))

        # column labels
        col_label_appear = self.smoothstep(self.clamp((lt - 0.05) * 6, 0, 1))
        if col_label_appear > 0.05:
            text_centered(draw, (mid_x // 2, 185), "HEALTHY", font_label, hg)
            text_centered(draw, (mid_x + mid_x // 2, 185), "INSULIN RESISTANT", font_label, pr)

        # ── LEFT: Healthy kidney + pressure diuresis ─────────────────────
        lk_cx, lk_cy = 350, 430
        left_appear  = self.smoothstep(self.clamp((lt - 0.10) / 0.18, 0, 1))
        if left_appear > 0.01:
            self._draw_kidney_bean(draw, lk_cx, lk_cy, left_appear, (80, 160, 100))

            # Blood pressure arrows coming in (top)
            bp_y = lk_cy - 160
            arrow(draw, (lk_cx, bp_y), (lk_cx, lk_cy - 80),
                  (200, 220, 255), 3, 12)
            text_centered(draw, (lk_cx, bp_y - 22),
                          "↑ Blood Pressure", font_small, (200, 220, 255))

            # Animated water drops flowing OUT (downward)
            n_drops = 5
            for i in range(n_drops):
                phase    = (lt * 2.5 + i / n_drops) % 1.0
                drop_y   = lk_cy + 90 + int(phase * 220)
                drop_x   = lk_cx - 30 + i * 14
                drop_r   = 9
                drop_alpha = 1 - phase * 0.6
                col = tuple(int(c * drop_alpha + 20 * (1 - drop_alpha)) for c in wb)
                self._draw_water_drop(draw, drop_x, drop_y, drop_r, col)

            # Sodium ions flowing out
            for i in range(4):
                phase  = (lt * 2.0 + i * 0.25) % 1.0
                sy_pos = lk_cy + 85 + int(phase * 200)
                sx_pos = lk_cx + 20 + i * 15
                self._draw_sodium_ion(draw, sx_pos, sy_pos, 8, sod)

            text_centered(draw, (lk_cx, lk_cy + 330),
                          "Excretes salt & water", font_small, hg)
            text_centered(draw, (lk_cx, lk_cy + 356),
                          "→ Pressure comes DOWN", font_small, hg)

        # ── RIGHT: Insulin-resistant kidney — reabsorption ───────────────
        rk_cx, rk_cy = W - 350, 430
        right_appear = self.smoothstep(self.clamp((lt - 0.30) / 0.18, 0, 1))
        if right_appear > 0.01:
            self._draw_kidney_bean(draw, rk_cx, rk_cy, right_appear, (180, 70, 70))

            # Insulin molecules crowding the kidney
            n_ins = int(4 * right_appear)
            for i in range(n_ins):
                ang   = -math.pi * 0.7 + i * 0.45 + t * 0.3
                dist  = 130
                ix    = rk_cx + int(dist * math.cos(ang))
                iy    = rk_cy + int(dist * math.sin(ang))
                ins_scale = 0.45 * right_appear
                insulin_molecule(draw, ix, iy, ins_scale, rotation=t * 20 + i * 45)

            # BLOCK arrows (sodium/water bouncing back)
            arrow(draw, (rk_cx, rk_cy + 80), (rk_cx, rk_cy + 80 - 120),
                  pr, 3, 12)
            text_centered(draw, (rk_cx, rk_cy + 110),
                          "REABSORBED", font_small, pr)

            # Water drops going back UP (red-tinted)
            for i in range(4):
                phase  = (lt * 2.2 + i / 4) % 1.0
                dy_pos = rk_cy + 70 - int(phase * 160)
                dx_pos = rk_cx - 25 + i * 16
                col    = tuple(int(c * 0.6 + pr[j] * 0.4) for j, c in enumerate(wb))
                self._draw_water_drop(draw, dx_pos, dy_pos, 9, col)

            # Block "X" symbol
            bx_cx, bx_cy = rk_cx, rk_cy + 200
            bx_r = int(22 * right_appear)
            circle(draw, bx_cx, bx_cy, bx_r, (200, 40, 40), wht, 2)
            draw.line([(bx_cx - 12, bx_cy - 12), (bx_cx + 12, bx_cy + 12)], fill=wht, width=3)
            draw.line([(bx_cx - 12, bx_cy + 12), (bx_cx + 12, bx_cy - 12)], fill=wht, width=3)

            text_centered(draw, (rk_cx, rk_cy + 330),
                          "Insulin BLOCKS excretion", font_small, pr)
            text_centered(draw, (rk_cx, rk_cy + 356),
                          "→ Pressure stays HIGH", font_small, pr)

        # ── Bottom explanation bar ────────────────────────────────────────
        expl_appear = self.smoothstep(self.clamp((lt - 0.72) / 0.20, 0, 1))
        if expl_appear > 0.05:
            text_centered(draw, (W // 2, H - 65),
                          "Chronically high insulin overrides pressure diuresis — forcing sodium & water retention",
                          font_body, wht)
