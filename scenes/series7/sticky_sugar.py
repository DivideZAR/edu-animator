"""Scene: sticky_sugar (135–180s).

Glycation: sugar molecules sticking to proteins, AGEs forming,
vessel stiffening from flexible → rigid pipes.
Shows:
  - Free protein chain (wavy)
  - Sugar hexagons drifting in and physically attaching
  - Golden 'AGE' cross-links forming between proteins
  - Side-by-side healthy (flexible) vs stiff (rigid) vessel
  - Pipe analogy: stretchy rubber tube → old cracked plastic pipe
  - Title HUD
"""
import math
from core.scene_base import BaseScene
from core.drawer import (
    circle, rounded_box, arrow, text_centered, lerp_color, glucose_molecule
)


class StickySugarScene(BaseScene):
    def __init__(self):
        super().__init__("sticky_sugar", 45)

    # ------------------------------------------------------------------ helpers
    def _draw_protein_chain(self, draw, cx, cy, length, stiffen_pct, t):
        """Wavy protein backbone. Stiffen_pct 0→1 straightens it."""
        pts = []
        n   = 30
        for i in range(n):
            x    = cx - length // 2 + i * (length // n)
            wave = math.sin(x * 0.025 + t * 1.5) * (30 * (1 - stiffen_pct))
            y    = int(cy + wave)
            pts.append((x, y))
        # Draw backbone
        col = lerp_color((100, 200, 180), (160, 100, 50), stiffen_pct)
        for i in range(len(pts) - 1):
            draw.line([pts[i], pts[i + 1]], fill=col, width=4)
        # Amino acid beads
        for i, (px, py) in enumerate(pts[::3]):
            bead_col = lerp_color((80, 180, 220), (140, 80, 40), stiffen_pct)
            circle(draw, px, py, 8, bead_col, col, 1)
        return pts

    def _draw_sugar_hex(self, draw, cx, cy, scale, attached):
        """Hexagonal sugar (glucose) shape."""
        r = int(16 * scale)
        pts = []
        for i in range(6):
            angle = math.radians(60 * i - 30)
            pts.append((int(cx + r * math.cos(angle)),
                         int(cy + r * math.sin(angle))))
        col = (255, 200, 60) if not attached else (255, 120, 20)
        out = (200, 140, 20) if not attached else (255, 60, 20)
        draw.polygon(pts, fill=col, outline=out)
        text_centered(draw, (cx, cy), "C₆", None, (60, 40, 20))

    def _draw_age_crosslink(self, draw, p1, p2, pct, t):
        """Golden AGE crosslink forming between two protein chains."""
        if pct <= 0:
            return
        # Partial segment growth
        tx = int(self.lerp(p1[0], p2[0], pct))
        ty = int(self.lerp(p1[1], p2[1], pct))
        glow = 0.5 + 0.5 * math.sin(t * 5)
        link_col = lerp_color((200, 150, 20), (255, 230, 80), glow)
        draw.line([p1, (tx, ty)], fill=link_col, width=3)
        if pct > 0.9:
            mid_x = (p1[0] + p2[0]) // 2
            mid_y = (p1[1] + p2[1]) // 2
            text_centered(draw, (mid_x, mid_y - 14), "AGE",
                          None, (255, 220, 60))

    def _draw_vessel_segment(self, draw, cx, cy, length, thickness, elastic,
                              col, label):
        """Vessel shown as a horizontal tube segment.
           elastic=1.0 → wavy/flexible, elastic=0.0 → straight/rigid."""
        y_top  = cy - thickness // 2
        y_bot  = cy + thickness // 2
        pts_top, pts_bot = [], []
        n = 40
        for i in range(n + 1):
            x     = cx - length // 2 + i * (length // n)
            wave  = math.sin(i * 0.4) * (thickness * 0.15 * elastic)
            pts_top.append((x, int(y_top + wave)))
            pts_bot.append((x, int(y_bot + wave)))

        # Fill lumen
        for i in range(n):
            x0, y0t, y0b = pts_top[i][0], pts_top[i][1], pts_bot[i][1]
            x1, y1t, y1b = pts_top[i + 1][0], pts_top[i + 1][1], pts_bot[i + 1][1]
            lumen_col = lerp_color((140, 30, 50), (180, 60, 80), elastic)
            draw.polygon([(x0, y0t), (x1, y1t), (x1, y1b), (x0, y0b)],
                         fill=lumen_col)

        # Walls
        crack_col = lerp_color(col, (80, 60, 40), 1 - elastic)
        for i in range(n):
            draw.line([pts_top[i], pts_top[i + 1]],
                      fill=crack_col, width=int(3 + (1 - elastic) * 4))
            draw.line([pts_bot[i], pts_bot[i + 1]],
                      fill=crack_col, width=int(3 + (1 - elastic) * 4))

        # Cracks on rigid vessel
        if elastic < 0.3:
            for k in range(5):
                crack_x = cx - length // 3 + k * (length // 4)
                draw.line([(crack_x, y_top - 2), (crack_x + 8, y_bot + 2)],
                          fill=(120, 90, 50), width=1)

        text_centered(draw, (cx, cy + thickness // 2 + 24),
                      label, None, col)

    # ------------------------------------------------------------------ render
    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        scene_cfg = config.get("scenes", {}).get("sticky_sugar", {})

        py_c = config.get("color_plaque_yellow",    (255, 217, 61))
        ir   = config.get("color_inflammation_red", (255, 80, 80))
        ac   = config.get("color_acid_green",       (180, 200, 100))
        bg   = config.get("color_background",       (20, 25, 40))

        # ---- Phase timing ----
        # 0.00–0.18: protein chain appears
        # 0.18–0.50: sugars drift in and stick
        # 0.50–0.75: AGE crosslinks form — chain stiffens
        # 0.75–1.00: vessel comparison panel (healthy vs rigid)

        chain_appear  = self.smoothstep(self.clamp(local_t / 0.18, 0, 1))
        sugar_phase   = self.clamp((local_t - 0.18) / 0.32, 0, 1)
        age_phase     = self.smoothstep(self.clamp((local_t - 0.50) / 0.25, 0, 1))
        vessel_phase  = self.smoothstep(self.clamp((local_t - 0.75) / 0.25, 0, 1))
        stiffen_pct   = age_phase

        # ---- Two protein chains (centre-left panel) ----
        proto_panel_cx = W // 2 - 260

        if chain_appear > 0.1:
            chain_pts1 = self._draw_protein_chain(
                draw, proto_panel_cx, H // 2 - 70, 480,
                stiffen_pct, t)
            chain_pts2 = self._draw_protein_chain(
                draw, proto_panel_cx, H // 2 + 40, 480,
                stiffen_pct, t)

            # Sugar molecules drifting toward chain
            num_sugars = int(sugar_phase * 10)
            for i in range(num_sugars):
                sx_start = proto_panel_cx - 200 + (i % 5) * 60
                sy_start = H // 2 - 200 + (i % 3) * 40
                # Drift toward chain attachment point
                attach_idx = min(i * 3, len(chain_pts1) - 1)
                ax, ay = chain_pts1[attach_idx]
                arrive  = self.clamp((sugar_phase - i * 0.08) * 4, 0, 1)
                sx = int(self.lerp(sx_start, ax, arrive))
                sy = int(self.lerp(sy_start, ay - 20, arrive))
                self._draw_sugar_hex(draw, sx, sy, 0.9, arrive > 0.9)

            # AGE crosslinks
            if age_phase > 0.05 and len(chain_pts1) > 0 and len(chain_pts2) > 0:
                crosslink_count = max(1, int(age_phase * 8))
                step = max(1, len(chain_pts1) // (crosslink_count + 1))
                for k in range(min(crosslink_count, len(chain_pts1) // step)):
                    idx   = k * step
                    p1    = chain_pts1[min(idx, len(chain_pts1) - 1)]
                    p2    = chain_pts2[min(idx, len(chain_pts2) - 1)]
                    cross_pct = self.clamp((age_phase - k * 0.1) * 5, 0, 1)
                    self._draw_age_crosslink(draw, p1, p2, cross_pct, t)

            # AGE label
            if age_phase > 0.3:
                text_centered(draw, (proto_panel_cx, H // 2 + 110),
                              "AGEs — Advanced Glycation End-products",
                              None, lerp_color(bg, (255, 200, 60), age_phase))
                text_centered(draw, (proto_panel_cx, H // 2 + 140),
                              "Toxic cross-links stiffen everything",
                              None, lerp_color(bg, (220, 180, 100), age_phase))

        # ---- Vessel comparison panel (right side) ----
        if vessel_phase > 0.05:
            # Healthy flexible vessel (top)
            hcx, hcy = W // 2 + 280, H // 2 - 80
            elastic_h = 1.0 - 0.05 * math.sin(t * 2.5)  # gently pulsing
            self._draw_vessel_segment(
                draw, hcx, hcy, 340, 55, elastic_h * vessel_phase,
                (100, 220, 120), "Healthy — Elastic, Pulsing")

            # Stiff rigid vessel (bottom)
            scx, scy = W // 2 + 280, H // 2 + 80
            self._draw_vessel_segment(
                draw, scx, scy, 340, 55, 0.0,
                (160, 110, 60), "AGE-stiffened — Like Old Plastic Pipe")

            # Comparison arrow
            if vessel_phase > 0.5:
                arrow(draw, (hcx, hcy + 38), (scx, scy - 38),
                      (255, 80, 80), 2, 10)
                text_centered(draw, (hcx + 80, (hcy + scy) // 2),
                              "GLYCATION", None, (255, 200, 60))

        # ---- HUD ----
        title = scene_cfg.get("title", "Sticky Sugar & AGEs")
        sub   = scene_cfg.get("subtitle", "Glycation: Stiffening Your Vessels")
        text_centered(draw, (W // 2, 48),
                      title, config.get("_font_title"), (255, 255, 255))
        text_centered(draw, (W // 2, 92),
                      sub, config.get("_font_body"), (255, 200, 60))

        bar_w = int(W * local_t)
        draw.rectangle([(0, H - 4), (bar_w, H)], fill=(255, 80, 80))
