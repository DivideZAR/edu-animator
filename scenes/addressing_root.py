"""Scene: addressing_root (90-120s) — Salt restriction fails; fix insulin resistance; tease Part 7."""
import math
from core.scene_base import BaseScene
from core.drawer import (
    text_centered, arrow, circle, rounded_box, insulin_molecule, lerp_color
)


class Addressing_RootScene(BaseScene):
    def __init__(self):
        super().__init__("addressing_root", 30)

    def _draw_salt_shaker_xed(self, draw, cx, cy, scale, cross_pct):
        """Salt shaker with growing red X."""
        sw = int(55 * scale)
        sh = int(110 * scale)
        # body
        rounded_box(draw,
                    [cx - sw, cy - sh, cx + sw, cy + sh // 2],
                    radius=16,
                    fill=(200, 210, 230),
                    outline=(255, 255, 255),
                    width=3)
        # cap
        cap_x0 = cx - sw + 8
        cap_y0 = cy - sh - 26
        cap_x1 = cx + sw - 8
        cap_y1 = cy - sh + 4
        # Normalize coordinates to ensure x0 <= x1 and y0 <= y1
        if cap_x0 > cap_x1:
            cap_x0, cap_x1 = cap_x1, cap_x0
        if cap_y0 > cap_y1:
            cap_y0, cap_y1 = cap_y1, cap_y0
        rounded_box(draw,
                    [cap_x0, cap_y0, cap_x1, cap_y1],
                    radius=10,
                    fill=(170, 180, 210),
                    outline=(255, 255, 255),
                    width=2)
        # holes
        for hx, hy in [(-12, -18), (0, -25), (12, -18), (-6, -8), (6, -8)]:
            circle(draw, cx + hx, cy - sh // 2 + hy, 5, (20, 25, 40))

        # Red X overlay
        if cross_pct > 0.01:
            xr = int(65 * scale * cross_pct)
            xc = (255, 50, 50)
            lw = max(1, int(10 * cross_pct))
            draw.line([(cx - xr, cy - xr), (cx + xr, cy + xr - 30)], fill=xc, width=lw)
            draw.line([(cx - xr, cy + xr - 30), (cx + xr, cy - xr)], fill=xc, width=lw)
            circle(draw, cx, cy - 15, int(72 * scale), None, (255, 50, 50), lw)

    def _draw_confused_kidney(self, draw, cx, cy, scale, confusion_pct, font_small):
        """Kidney with question marks floating around it."""
        fill = lerp_color((80, 160, 100), (180, 70, 70), confusion_pct)
        rx = int(50 * scale)
        ry = int(72 * scale)
        draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry],
                     fill=fill, outline=(255, 255, 255), width=2)
        draw.ellipse([cx - rx, cy - int(ry * 0.3), cx + int(rx * 0.15), cy + int(ry * 0.3)],
                     fill=(20, 25, 40))
        inner = (min(fill[0] + 25, 255), min(fill[1] + 25, 255), min(fill[2] + 25, 255))
        draw.ellipse([cx + int(rx * 0.05), cy - int(ry * 0.5),
                      cx + int(rx * 0.8),  cy + int(ry * 0.5)],
                     fill=inner)
        # floating question marks (chaos symbols)
        if confusion_pct > 0.1 and font_small:
            n_q = int(5 * confusion_pct)
            for i in range(n_q):
                import time as _t
                ang   = i * 1.26 + _t.time() * 0.8
                dist  = 100
                qx    = cx + int(dist * math.cos(ang))
                qy    = cy + int(dist * math.sin(ang))
                text_centered(draw, (qx, qy), "?", font_small, (255, 200, 60))

    def _draw_root_diagram(self, draw, cx, cy, scale, appear, ins_col,
                           font_label, font_small):
        """Tree-root diagram: Insulin Resistance → Kidney confusion → High BP."""
        box_w, box_h = int(260 * scale), int(56 * scale)

        def box_text(bx, by, label, col):
            rounded_box(draw,
                        [bx - box_w // 2, by - box_h // 2,
                         bx + box_w // 2, by + box_h // 2],
                        radius=12,
                        fill=(30, 40, 70),
                        outline=col,
                        width=2)
            text_centered(draw, (bx, by), label, font_small, col)

        r_top = cy - 130
        r_mid = cy
        r_bot = cy + 130
        # root cause
        box_text(cx, r_top, "Insulin Resistance", ins_col)
        arrow(draw, (cx, r_top + box_h // 2), (cx, r_mid - box_h // 2), ins_col, 2, 10)
        # kidney confusion
        box_text(cx, r_mid, "Kidney Confusion", (255, 140, 80))
        arrow(draw, (cx, r_mid + box_h // 2), (cx, r_bot - box_h // 2), (255, 80, 80), 2, 10)
        # high BP
        box_text(cx, r_bot, "High Blood Pressure", (255, 80, 80))

    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        wht  = (255, 255, 255)
        pr   = tuple(config.get("color_pressure_red",  (255, 80, 80)))
        hg   = tuple(config.get("color_healthy_green", (100, 220, 120)))
        ins  = tuple(config.get("color_insulin",       (255, 217, 61)))
        mut  = tuple(config.get("color_muted",         (160, 170, 200)))
        wb   = tuple(config.get("color_water_blue",    (50, 180, 255)))

        font_title = config.get("_font_title")
        font_body  = config.get("_font_body")
        font_label = config.get("_font_label")
        font_small = config.get("_font_small")

        lt = local_t

        # ── Phase timings ────────────────────────────────────────────────
        # 0.00–0.20  Title
        # 0.20–0.45  Salt shaker with X — "why restriction fails"
        # 0.45–0.70  Confused kidney + insulin resistance root diagram
        # 0.70–1.00  Part 7 tease — inflammation / rust

        # ── Heading ──────────────────────────────────────────────────────
        sc = config.get("scenes", {}).get("addressing_root", {})
        text_centered(draw, (W // 2, 55),
                      sc.get("title", "Fix the Root, Not the Symptom"), font_title, wht)
        text_centered(draw, (W // 2, 110),
                      sc.get("subtitle", ""), font_body, mut)
        draw.line([(80, 140), (W - 80, 140)], fill=(60, 70, 100), width=2)

        # ── LEFT: Salt shaker with X ─────────────────────────────────────
        salt_cx, salt_cy = 380, 500

        salt_appear = self.smoothstep(self.clamp((lt - 0.15) / 0.18, 0, 1))
        if salt_appear > 0.01:
            self._draw_salt_shaker_xed(draw, salt_cx, salt_cy, salt_appear,
                                       cross_pct=salt_appear)
            text_centered(draw, (salt_cx, salt_cy + 145),
                          "Salt Restriction", font_label, (200, 210, 230))
            text_centered(draw, (salt_cx, salt_cy + 178),
                          "INEFFECTIVE alone", font_small, pr)

            # "Losing battle" label
            lb_appear = self.smoothstep(self.clamp((lt - 0.38) / 0.15, 0, 1))
            if lb_appear > 0.05:
                text_centered(draw, (salt_cx, salt_cy + 210),
                              "\"a losing battle\"", font_small,
                              tuple(int(c * lb_appear + 20 * (1 - lb_appear)) for c in mut))

        # ── CENTRE: Root cause diagram ────────────────────────────────────
        root_cx, root_cy = W // 2 + 30, 510
        root_appear = self.smoothstep(self.clamp((lt - 0.42) / 0.22, 0, 1))
        if root_appear > 0.01:
            self._draw_root_diagram(draw, root_cx, root_cy, root_appear,
                                    root_appear, ins, font_label, font_small)

        # ── RIGHT: Confused kidney ────────────────────────────────────────
        kid_cx, kid_cy = W - 360, 490
        kid_appear = self.smoothstep(self.clamp((lt - 0.50) / 0.18, 0, 1))
        if kid_appear > 0.01:
            confusion = self.smoothstep(self.clamp((lt - 0.55) / 0.30, 0, 1))
            self._draw_confused_kidney(draw, kid_cx, kid_cy,
                                       kid_appear, confusion, font_small)
            # insulin arrows pointing at kidney (confusion signal)
            for i in range(3):
                ang  = -math.pi * 0.5 + (i - 1) * 0.35
                dist = 160
                ix   = kid_cx + int(dist * math.cos(ang))
                iy   = kid_cy + int(dist * math.sin(ang))
                ex   = kid_cx + int(85 * math.cos(ang))
                ey   = kid_cy + int(85 * math.sin(ang))
                if kid_appear > 0.3:
                    insulin_molecule(draw, ix, iy, 0.38 * kid_appear, rotation=t * 18 + i * 60)
                    arrow(draw, (ix, iy), (ex, ey), ins, 2, 8)

            text_centered(draw, (kid_cx, kid_cy + 120),
                          "KIDNEY", font_label, (200, 120, 100))
            text_centered(draw, (kid_cx, kid_cy + 152),
                          "confused by insulin signals", font_small, mut)

        # ── Part 7 Tease ─────────────────────────────────────────────────
        tease_appear = self.smoothstep(self.clamp((lt - 0.72) / 0.20, 0, 1))
        if tease_appear > 0.05:
            tease_col = tuple(int(c * tease_appear + 20 * (1 - tease_appear)) for c in wb)
            # rust/oxidation dots around a vessel segment
            v_cx, v_cy = W // 2, H - 160
            v_w, v_h   = 400, 50
            draw.rectangle([v_cx - v_w, v_cy - v_h // 2,
                             v_cx + v_w, v_cy + v_h // 2],
                            fill=(70, 35, 35), outline=(180, 90, 60), width=3)

            # rust spots
            n_rust = int(12 * tease_appear)
            for i in range(n_rust):
                rx = v_cx - v_w + 30 + i * int((v_w * 2 - 60) / max(n_rust - 1, 1))
                ry = v_cy + int(math.sin(i * 1.2) * 12)
                circle(draw, rx, ry, 8, (180, 80, 40), (220, 120, 60), 1)

            text_centered(draw, (v_cx, v_cy + 50),
                          "Next: Part 7 — Chemical Friction & Inflammation",
                          font_body, wb)
            text_centered(draw, (v_cx, v_cy + 84),
                          "\"Rusting your vessels from within\"",
                          font_small,
                          tuple(int(c * tease_appear) for c in (220, 120, 60)))

        # ── Bottom CTA ────────────────────────────────────────────────────
        cta_appear = self.smoothstep(self.clamp((lt - 0.88) / 0.10, 0, 1))
        if cta_appear > 0.05:
            text_centered(draw, (W // 2, H - 50),
                          "To lower pressure — address insulin resistance, not just salt",
                          font_body, hg)
