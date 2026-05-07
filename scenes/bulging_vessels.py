"""Scene: bulging_vessels (60-90s) — Garden hose analogy; water follows salt; rising pressure gauge."""
import math
from core.scene_base import BaseScene
from core.drawer import (
    text_centered, arrow, circle, rounded_box, lerp_color
)


class Bulging_VesselsScene(BaseScene):
    def __init__(self):
        super().__init__("bulging_vessels", 30)

    # ── Pressure gauge ────────────────────────────────────────────────────
    def _draw_gauge(self, draw, cx, cy, radius, pressure_pct, font_label, font_small):
        """pressure_pct: 0 → normal, 1 → dangerously high."""
        bg_col  = (30, 35, 60)
        rim_col = (180, 190, 220)
        circle(draw, cx, cy, radius, bg_col, rim_col, 4)

        # tick marks
        for i in range(11):
            a     = math.pi * (0.75 + i * 1.5 / 10)
            inner = radius - 14
            outer = radius - 4
            x1    = cx + int(inner * math.cos(a))
            y1    = cy + int(inner * math.sin(a))
            x2    = cx + int(outer * math.cos(a))
            y2    = cy + int(outer * math.sin(a))
            col   = (255, 80, 80) if i >= 7 else (180, 190, 220)
            draw.line([(x1, y1), (x2, y2)], fill=col, width=2)

        # danger zone arc (ticks 7-10)
        for i in range(7, 11):
            a  = math.pi * (0.75 + i * 1.5 / 10)
            ar = radius - 8
            sx = cx + int(ar * math.cos(a - 0.08))
            sy = cy + int(ar * math.sin(a - 0.08))
            ex = cx + int(ar * math.cos(a + 0.08))
            ey = cy + int(ar * math.sin(a + 0.08))
            draw.line([(sx, sy), (ex, ey)], fill=(255, 80, 80), width=5)

        # needle
        needle_ang = math.pi * (0.75 + pressure_pct * 1.5)
        nl = radius - 18
        nx = cx + int(nl * math.cos(needle_ang))
        ny = cy + int(nl * math.sin(needle_ang))
        draw.line([(cx, cy), (nx, ny)], fill=(255, 60, 60), width=4)
        circle(draw, cx, cy, 8, (255, 60, 60), None, 0)

        # label
        text_centered(draw, (cx, cy + radius + 22), "PRESSURE", font_small, (200, 210, 230))

    # ── Garden hose ───────────────────────────────────────────────────────
    def _draw_hose(self, draw, x1, y1, x2, y2, bulge_pct, hose_col, water_col):
        """Draw a horizontal hose segment with variable bulge."""
        base_r   = 26
        bulge_r  = int(base_r + 38 * bulge_pct)
        steps    = 80
        dx       = (x2 - x1) / steps
        pts_top  = []
        pts_bot  = []
        for i in range(steps + 1):
            xp = x1 + i * dx
            # bulge profile: sine wave envelope
            env   = math.sin(i / steps * math.pi) ** 1.5
            rad   = base_r + int((bulge_r - base_r) * env)
            pts_top.append((int(xp), y1 - rad))
            pts_bot.append((int(xp), y1 + rad))

        # fill interior
        interior_pts = pts_top + list(reversed(pts_bot))
        draw.polygon(interior_pts, fill=water_col)

        # hose wall (top + bottom lines)
        for i in range(len(pts_top) - 1):
            draw.line([pts_top[i], pts_top[i + 1]], fill=hose_col, width=4)
            draw.line([pts_bot[i], pts_bot[i + 1]], fill=hose_col, width=4)
        # end caps
        draw.line([(x1, pts_top[0][1]), (x1, pts_bot[0][1])], fill=hose_col, width=4)
        draw.line([(x2, pts_top[-1][1]), (x2, pts_bot[-1][1])], fill=hose_col, width=4)

    # ── Render ────────────────────────────────────────────────────────────
    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        bg   = tuple(config.get("color_background",  (20, 25, 40)))
        wht  = (255, 255, 255)
        hb   = tuple(config.get("color_hose_blue",   (70, 150, 255)))
        wb   = tuple(config.get("color_water_blue",  (50, 180, 255)))
        pr   = tuple(config.get("color_pressure_red",(255, 80, 80)))
        hg   = tuple(config.get("color_healthy_green",(100, 220, 120)))
        ins  = tuple(config.get("color_insulin",     (255, 217, 61)))
        mut  = tuple(config.get("color_muted",       (160, 170, 200)))
        sod  = tuple(config.get("color_sodium",      (255, 160, 60)))

        font_title = config.get("_font_title")
        font_body  = config.get("_font_body")
        font_label = config.get("_font_label")
        font_small = config.get("_font_small")

        lt = local_t

        # ── Heading ──────────────────────────────────────────────────────
        sc = config.get("scenes", {}).get("bulging_vessels", {})
        text_centered(draw, (W // 2, 55),
                      sc.get("title", "The Garden Hose Analogy"), font_title, wht)
        text_centered(draw, (W // 2, 110),
                      sc.get("subtitle", ""), font_body, mut)
        draw.line([(80, 140), (W - 80, 140)], fill=(60, 70, 100), width=2)

        # ── Phase timings ────────────────────────────────────────────────
        # 0.00–0.20  Intro — normal hose
        # 0.20–0.55  Water/salt molecules flood in
        # 0.55–0.85  Hose bulges, pressure gauge rises
        # 0.85–1.00  Warning labels

        # ── Hose (two states: normal vs. over-filled) ────────────────────
        hose_y  = 560
        hose_x1 = 160
        hose_x2 = W - 160

        bulge_progress = self.smoothstep(self.clamp((lt - 0.45) / 0.35, 0, 1))
        # gentle breathing on bulge
        breathe = 0.04 * math.sin(t * 3.0)
        bulge_final = bulge_progress + breathe * bulge_progress

        # water colour transitions from healthy blue → danger tint
        wc = lerp_color(wb, (180, 100, 100), bulge_progress * 0.5)

        hose_appear = self.smoothstep(self.clamp(lt * 6, 0, 1))
        if hose_appear > 0.01:
            self._draw_hose(draw, hose_x1, hose_y,
                            hose_x2, hose_y,
                            bulge_final, hb, wc)

            # "BLOOD VESSELS" label below hose
            text_centered(draw, (W // 2, hose_y + 100),
                          "Blood Vessels", font_label, hb)

        # ── Floating SALT ions entering from the left ────────────────────
        salt_appear = self.smoothstep(self.clamp((lt - 0.20) / 0.20, 0, 1))
        if salt_appear > 0.01:
            n_salt = 10
            for i in range(n_salt):
                phase = (lt * 1.4 + i / n_salt * 1.0) % 1.0
                sx    = hose_x1 + 30 + int(phase * (hose_x2 - hose_x1 - 60))
                sy    = hose_y + int(math.sin(phase * math.pi * 4 + i) * 12)
                # salt = white/lavender cube-dots
                circle(draw, sx, sy, 7, (200, 200, 255), (255, 255, 255), 1)

        # ── WATER molecules following salt ───────────────────────────────
        water_appear = self.smoothstep(self.clamp((lt - 0.30) / 0.20, 0, 1))
        if water_appear > 0.01:
            n_water = 14
            for i in range(n_water):
                phase = (lt * 1.8 + i / n_water * 1.0) % 1.0
                wx    = hose_x1 + 30 + int(phase * (hose_x2 - hose_x1 - 60))
                wy    = hose_y - 8 + int(math.sin(phase * math.pi * 5 + i * 1.3) * 10)
                circle(draw, wx, wy, 9, wb, (180, 230, 255), 1)

        # ── PRESSURE GAUGE ───────────────────────────────────────────────
        gauge_cx = W // 2 + 80
        gauge_cy = 330
        gauge_r  = 100
        gauge_appear = self.smoothstep(self.clamp((lt - 0.10) / 0.15, 0, 1))
        if gauge_appear > 0.01:
            # pressure rises from ~0.25 to ~0.85 as hose fills
            pressure_pct = self.lerp(0.25, 0.87,
                                     self.smoothstep(self.clamp((lt - 0.45) / 0.40, 0, 1)))
            # add subtle oscillation
            pressure_pct += 0.03 * math.sin(t * 2.5)
            pressure_pct  = self.clamp(pressure_pct, 0, 1)

            scaled_r = int(gauge_r * gauge_appear)
            if scaled_r > 10:
                self._draw_gauge(draw, gauge_cx, gauge_cy, scaled_r,
                                 pressure_pct, font_label, font_small)

            # "↑ RISING" text when pressure is high
            if bulge_progress > 0.4:
                warn_alpha = self.smoothstep(self.clamp((bulge_progress - 0.4) / 0.3, 0, 1))
                warn_col   = tuple(int(c * warn_alpha + 20 * (1 - warn_alpha)) for c in pr)
                text_centered(draw, (gauge_cx, gauge_cy + gauge_r + 55),
                              "↑ RISING", font_label, warn_col)

        # ── Arrow annotation: water follows salt ────────────────────────
        ann_appear = self.smoothstep(self.clamp((lt - 0.32) / 0.18, 0, 1))
        if ann_appear > 0.05:
            text_centered(draw, (W // 2 - 320, hose_y - 110),
                          "Water always", font_small, wb)
            text_centered(draw, (W // 2 - 320, hose_y - 85),
                          "follows salt →", font_small, wb)

        # ── "Too much water — nowhere to go" callout ─────────────────────
        callout_appear = self.smoothstep(self.clamp((lt - 0.80) / 0.15, 0, 1))
        if callout_appear > 0.05:
            text_centered(draw, (W // 2, H - 100),
                          "Insulin traps fluid in the bloodstream — pressure has NOWHERE to go but UP",
                          font_body, pr)

        # ── Crack lines on hose when over-filled ─────────────────────────
        if bulge_progress > 0.7:
            crack_alpha = (bulge_progress - 0.7) / 0.3
            crack_col   = tuple(int(c * crack_alpha + 20 * (1 - crack_alpha)) for c in pr)
            bx = W // 2 + int(150 * math.sin(t * 2))
            by = hose_y
            for k, (dx, dy, ex, ey) in enumerate([
                (-6, -32, 6, -18), (4, 18, -4, 32),
                (-10, -10, -2, 10), (8, -5, 2, 12)
            ]):
                draw.line([(bx + dx, by + dy), (bx + ex, by + ey)],
                          fill=crack_col, width=2)
