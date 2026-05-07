"""Scene: salt_myth (0-30s) — Salt as innocent bystander; insulin as commander; kidney as safety valve."""
import math
from core.scene_base import BaseScene
from core.drawer import (
    text_centered, arrow, circle, rounded_box, insulin_molecule, cell_membrane
)


class Salt_MythScene(BaseScene):
    def __init__(self):
        super().__init__("salt_myth", 30)

    # ── helpers ────────────────────────────────────────────────────────────
    def _draw_salt_crystal(self, draw, cx, cy, scale, alpha_factor=1.0):
        """Draw a NaCl lattice cube suggestion as white/grey dots in a grid."""
        spacing = int(14 * scale)
        cols = [cx - spacing, cx, cx + spacing]
        rows = [cy - spacing, cy, cy + spacing]
        na_col = (220, 220, 255)
        cl_col = (180, 140, 255)
        for i, rx in enumerate(cols):
            for j, ry in enumerate(rows):
                col = na_col if (i + j) % 2 == 0 else cl_col
                r = int(7 * scale)
                circle(draw, rx, ry, r, col, (255, 255, 255), 1)

    def _draw_kidney(self, draw, cx, cy, scale, color, label_font):
        """Draw a simplified kidney bean shape via two ellipses."""
        from PIL import ImageDraw as _id
        rx = int(55 * scale)
        ry = int(80 * scale)
        # outer bean — notch cut on left side
        draw.ellipse(
            [cx - rx, cy - ry, cx + rx, cy + ry],
            fill=color,
            outline=(255, 255, 255),
            width=3,
        )
        # notch
        notch_col = (20, 25, 40)
        draw.ellipse(
            [cx - rx, cy - int(ry * 0.35), cx + int(rx * 0.1), cy + int(ry * 0.35)],
            fill=notch_col,
        )
        # inner highlight
        draw.ellipse(
            [cx + int(rx * 0.05), cy - int(ry * 0.55),
             cx + int(rx * 0.75), cy + int(ry * 0.55)],
            fill=(
                min(color[0] + 30, 255),
                min(color[1] + 30, 255),
                min(color[2] + 30, 255),
            ),
        )

    def _draw_commander_badge(self, draw, cx, cy, scale, font_label, font_small):
        """Draw a star-badge 'COMMANDER' emblem."""
        r = int(50 * scale)
        # gold star background
        star_col = (255, 200, 40)
        circle(draw, cx, cy, r, star_col, (255, 255, 255), 2)
        # draw simple 5-point star outline
        pts = []
        for i in range(10):
            angle = math.pi / 2 + i * 2 * math.pi / 10
            radius = r if i % 2 == 0 else r * 0.45
            pts.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
        draw.polygon(pts, fill=(255, 215, 0), outline=(200, 150, 0))
        text_centered(draw, (cx, cy - 4), "CMD", font_small, (30, 20, 0))

    # ── main render ────────────────────────────────────────────────────────
    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        bg   = tuple(config.get("color_background", (20, 25, 40)))
        pr   = tuple(config.get("color_primary",    (255, 107, 107)))
        ins  = tuple(config.get("color_insulin",    (255, 217, 61)))
        hg   = tuple(config.get("color_healthy_green", (100, 220, 120)))
        mut  = tuple(config.get("color_muted",      (160, 170, 200)))
        wht  = (255, 255, 255)

        font_title  = config.get("_font_title")
        font_body   = config.get("_font_body")
        font_label  = config.get("_font_label")
        font_small  = config.get("_font_small")

        # ── Phase timings ────────────────────────────────────────────────
        # 0.00–0.25 : Fade in title
        # 0.25–0.50 : Show salt shaker (innocent bystander)
        # 0.50–0.75 : Reveal insulin commander
        # 0.75–1.00 : Show kidney safety-valve + hierarchy arrows

        lt = local_t  # 0→1

        # ── Background title bar ─────────────────────────────────────────
        title_alpha = self.clamp(lt * 8, 0, 1)
        sc = config.get("scenes", {}).get("salt_myth", {})
        if title_alpha > 0.05:
            text_centered(draw, (W // 2, 55),
                          sc.get("title", "The Overfilled Hose"),
                          font_title, wht)
            text_centered(draw, (W // 2, 110),
                          sc.get("subtitle", ""),
                          font_body, mut)

        # ── Divider line ─────────────────────────────────────────────────
        draw.line([(80, 140), (W - 80, 140)], fill=(60, 70, 100), width=2)

        # ── Section positions ─────────────────────────────────────────────
        # Left  third : SALT  (x≈320, y≈580)
        # Centre      : INSULIN commander (x≈960, y≈520)
        # Right third : KIDNEY (x≈1600, y≈560)

        salt_cx,   salt_cy   = 320,  580
        ins_cx,    ins_cy    = 960,  500
        kidney_cx, kidney_cy = 1600, 560

        # ── SALT SHAKER (innocent bystander) ────────────────────────────
        salt_appear = self.smoothstep(self.clamp((lt - 0.10) / 0.20, 0, 1))
        if salt_appear > 0.01:
            # bystander spotlight
            spot_r = int(160 * salt_appear)
            circle(draw, salt_cx, salt_cy, spot_r, (30, 35, 60), None, 0)

            # salt shaker body (rounded rect)
            sw = int(60 * salt_appear)
            sh = int(120 * salt_appear)
            rounded_box(
                draw,
                [salt_cx - sw, salt_cy - sh, salt_cx + sw, salt_cy + sh // 2],
                radius=18,
                fill=(200, 210, 230),
                outline=wht,
                width=3,
            )
            # cap
            cap_x0 = salt_cx - sw + 8
            cap_y0 = salt_cy - sh - 28
            cap_x1 = salt_cx + sw - 8
            cap_y1 = salt_cy - sh + 5
            # Normalize coordinates to ensure x0 <= x1 and y0 <= y1
            if cap_x0 > cap_x1:
                cap_x0, cap_x1 = cap_x1, cap_x0
            if cap_y0 > cap_y1:
                cap_y0, cap_y1 = cap_y1, cap_y0
            rounded_box(
                draw,
                [cap_x0, cap_y0, cap_x1, cap_y1],
                radius=10,
                fill=(170, 180, 210),
                outline=wht,
                width=2,
            )
            # holes
            for hx, hy in [(-14, -20), (0, -28), (14, -20), (-7, -10), (7, -10)]:
                circle(draw, salt_cx + hx, salt_cy - sh // 2 + hy, 5, bg)

            # crystals floating out
            n_crystals = int(6 * salt_appear)
            for i in range(n_crystals):
                ang = math.pi * 1.4 + i * 0.28 + t * 0.5
                cr  = 50 + i * 18
                cx2 = salt_cx + int(cr * math.cos(ang))
                cy2 = salt_cy - 80 + int(cr * math.sin(ang) * 0.5)
                circle(draw, cx2, cy2, 7, (220, 220, 255), wht, 1)

            # label + tagline
            text_centered(draw, (salt_cx, salt_cy + 120),
                          "SALT", font_label, (200, 210, 230))
            text_centered(draw, (salt_cx, salt_cy + 152),
                          "innocent bystander", font_small, mut)

            # "X" bystander badge
            bx = salt_cx + 55
            by = salt_cy - 105
            circle(draw, bx, by, 22, (60, 200, 100), wht, 2)
            draw.line([(bx - 10, by - 10), (bx + 10, by + 10)], fill=wht, width=3)
            draw.line([(bx - 10, by + 10), (bx + 10, by - 10)], fill=wht, width=3)

        # ── INSULIN COMMANDER ────────────────────────────────────────────
        ins_appear = self.smoothstep(self.clamp((lt - 0.35) / 0.20, 0, 1))
        if ins_appear > 0.01:
            # glow halo
            halo_r = int(140 * ins_appear)
            circle(draw, ins_cx, ins_cy, halo_r, (60, 55, 20), None, 0)

            # insulin molecule
            insulin_molecule(draw, ins_cx, ins_cy - 40,
                             scale=ins_appear * 1.1,
                             rotation=t * 15)

            # commander badge
            self._draw_commander_badge(draw, ins_cx + 70, ins_cy - 100,
                                       ins_appear, font_label, font_small)

            text_centered(draw, (ins_cx, ins_cy + 90),
                          "INSULIN", font_label, ins)
            text_centered(draw, (ins_cx, ins_cy + 122),
                          "commander of blood pressure", font_small, ins)

        # ── KIDNEY SAFETY VALVE ──────────────────────────────────────────
        kidney_appear = self.smoothstep(self.clamp((lt - 0.60) / 0.20, 0, 1))
        if kidney_appear > 0.01:
            self._draw_kidney(draw, kidney_cx, kidney_cy,
                              kidney_appear, (210, 100, 90), font_label)

            # pressure gauge above kidney
            gauge_cx = kidney_cx + 80
            gauge_cy = kidney_cy - 120
            gauge_r  = int(38 * kidney_appear)
            circle(draw, gauge_cx, gauge_cy, gauge_r, (40, 50, 80), wht, 2)
            # needle
            angle = -math.pi * 0.7 + math.pi * 0.3 * math.sin(t * 1.2)
            nx = gauge_cx + int((gauge_r - 8) * math.cos(angle))
            ny = gauge_cy + int((gauge_r - 8) * math.sin(angle))
            draw.line([(gauge_cx, gauge_cy), (nx, ny)], fill=(255, 120, 80), width=3)

            text_centered(draw, (kidney_cx, kidney_cy + 115),
                          "KIDNEYS", font_label, (210, 120, 100))
            text_centered(draw, (kidney_cx, kidney_cy + 147),
                          "safety valve", font_small, mut)

        # ── HIERARCHY ARROWS (final phase) ──────────────────────────────
        hier_appear = self.smoothstep(self.clamp((lt - 0.78) / 0.18, 0, 1))
        if hier_appear > 0.01 and ins_appear > 0.5:
            # insulin → kidney arrow
            ax1 = ins_cx + 90
            ax2 = kidney_cx - 90
            ay  = ins_cy + 20
            arrow(draw, (ax1, ay), (ax2, ay), ins, 3, 14)
            text_centered(draw, ((ax1 + ax2) // 2, ay - 22),
                          "commands", font_small,
                          tuple(int(c * hier_appear + 20 * (1 - hier_appear)) for c in ins))

            # salt → kidney arrow (dashed style — draw in segments)
            sx1 = salt_cx + 80
            sx2 = kidney_cx - 90
            sy  = salt_cy + 20
            seg_len = 20
            total   = sx2 - sx1
            segs    = int(total / (seg_len * 2))
            for i in range(segs):
                xa = sx1 + i * 2 * seg_len
                xb = xa + seg_len
                draw.line([(xa, sy), (xb, sy)], fill=(140, 150, 180), width=2)
            text_centered(draw, ((sx1 + sx2) // 2, sy - 22),
                          "follows orders", font_small, (140, 150, 180))

            # bottom label: hierarchy chain
            chain_y = H - 90
            text_centered(draw, (W // 2, chain_y),
                          "Insulin  →  Kidney  →  Blood Pressure",
                          font_body, wht)
