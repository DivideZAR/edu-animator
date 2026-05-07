"""Scene: chemical_friction (45–90s).

Visualises chemical friction on the endothelium.
Shows:
  - Cross-section of blood vessel (artery) with pink endothelium lining
  - Red blood cells flowing through the lumen
  - Sparks / friction scratches accumulating on the inner wall
  - LDL 'putty' particles arriving and smoothing over scratches
  - Insulin / sugar molecules creating the friction
  - Title HUD and annotation labels
"""
import math
from core.scene_base import BaseScene
from core.drawer import (
    circle, rounded_box, arrow, text_centered, cell_membrane, lerp_color
)


class ChemicalFrictionScene(BaseScene):
    def __init__(self):
        super().__init__("chemical_friction", 45)

    # ------------------------------------------------------------------ helpers
    def _draw_vessel_cross_section(self, draw, cx, cy, outer_r, inner_r,
                                   wall_col, lumen_col, endothelium_col,
                                   damage_pct):
        """Draw concentric artery cross-section circles."""
        # Adventitia / outer wall
        circle(draw, cx, cy, outer_r, wall_col, (180, 140, 100), 2)
        # Media (smooth muscle)
        media_r = int(outer_r * 0.82)
        circle(draw, cx, cy, media_r, lerp_color(wall_col, endothelium_col, 0.4),
               None, 0)
        # Endothelium ring
        circle(draw, cx, cy, inner_r + 8, endothelium_col, None, 0)
        # Lumen
        circle(draw, cx, cy, inner_r, lumen_col, None, 0)

        # Damage scratches on inner endothelium wall
        num_scratches = int(damage_pct * 18)
        for i in range(num_scratches):
            angle = math.radians(i * (360 / max(1, num_scratches)))
            sx = cx + int((inner_r + 2) * math.cos(angle))
            sy = cy + int((inner_r + 2) * math.sin(angle))
            ex = cx + int((inner_r - 6) * math.cos(angle))
            ey = cy + int((inner_r - 6) * math.sin(angle))
            scratch_col = lerp_color((255, 180, 180), (255, 60, 60), damage_pct)
            draw.line([(sx, sy), (ex, ey)], fill=scratch_col, width=2)

    def _draw_rbc(self, draw, cx, cy, r, col):
        """Red blood cell — flattened ellipse with inner dip."""
        # Outer ellipse
        rx, ry = r, int(r * 0.6)
        draw.ellipse([(cx - rx, cy - ry), (cx + rx, cy + ry)],
                     fill=col, outline=(200, 80, 80), width=1)
        # Biconcave dimple
        inner_col = lerp_color(col, (20, 25, 40), 0.3)
        draw.ellipse([(cx - rx // 2, cy - ry // 2 + 2),
                      (cx + rx // 2, cy + ry // 2 - 2)],
                     fill=inner_col)

    def _draw_ldl(self, draw, cx, cy, r, label=True):
        """LDL particle — yellow sphere with dotted protein shell."""
        circle(draw, cx, cy, r, (255, 217, 61), (200, 160, 40), 2)
        # Protein coat dots
        for i in range(8):
            angle = math.radians(i * 45)
            px = int(cx + (r - 4) * math.cos(angle))
            py = int(cy + (r - 4) * math.sin(angle))
            circle(draw, px, py, 3, (255, 140, 20))
        if label:
            text_centered(draw, (cx, cy + r + 14), "LDL", None, (255, 217, 61))

    def _draw_spark(self, draw, cx, cy, t_offset, t, intensity):
        """Animated friction spark."""
        age = (t + t_offset) % 1.2
        if age > 0.6:
            return
        fade = 1.0 - age / 0.6
        length = int(18 * intensity * fade)
        angle  = math.radians((t_offset * 237) % 360)
        ex = int(cx + length * math.cos(angle))
        ey = int(cy + length * math.sin(angle))
        spark_col = lerp_color((255, 200, 60), (255, 80, 20), 1 - fade)
        draw.line([(cx, cy), (ex, ey)],
                  fill=(int(spark_col[0] * fade),
                        int(spark_col[1] * fade),
                        int(spark_col[2] * fade)),
                  width=2)

    def _draw_putty_patch(self, draw, cx, cy, r, pct):
        """LDL putty smoothing over a scratch — grows from 0 to full."""
        visible_r = int(r * pct)
        if visible_r < 2:
            return
        circle(draw, cx, cy, visible_r, (255, 217, 61), (200, 140, 30), 2)
        text_centered(draw, (cx, cy + visible_r + 14),
                      "repair putty", None, (255, 200, 80))

    # ------------------------------------------------------------------ render
    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        scene_cfg = config.get("scenes", {}).get("chemical_friction", {})

        ir = config.get("color_inflammation_red", (255, 80, 80))
        ap = config.get("color_artery_pink",      (255, 180, 180))
        py = config.get("color_plaque_yellow",    (255, 217, 61))
        bg = config.get("color_background",       (20, 25, 40))

        # ---- Phase timing ----
        # 0.00–0.20: vessel appears
        # 0.20–0.55: friction sparks build up, scratches form
        # 0.55–0.85: LDL putty arrives and patches scratches
        # 0.85–1.00: annotation labels + conclusion text

        vessel_appear = self.smoothstep(self.clamp(local_t / 0.20, 0, 1))
        damage_pct    = self.smoothstep(self.clamp((local_t - 0.20) / 0.35, 0, 1))
        ldl_appear    = self.smoothstep(self.clamp((local_t - 0.55) / 0.30, 0, 1))

        # ---- Vessel cross-section (left) ----
        vcx, vcy = W // 2 - 320, H // 2 + 20
        outer_r = int(180 * vessel_appear)
        inner_r = int(110 * vessel_appear)
        if outer_r > 4:
            wall_col  = lerp_color((100, 80, 60), (180, 120, 80), damage_pct)
            endo_col  = lerp_color(ap, (255, 100, 100), damage_pct)
            lumen_col = (160, 40, 60)
            self._draw_vessel_cross_section(
                draw, vcx, vcy, outer_r, inner_r,
                wall_col, lumen_col, endo_col, damage_pct)

            # Flowing RBCs inside lumen
            num_rbc = 6
            for i in range(num_rbc):
                angle = math.radians(t * 40 + i * (360 / num_rbc))
                rx = int(vcx + 70 * math.cos(angle))
                ry = int(vcy + 70 * math.sin(angle) * 0.6)
                self._draw_rbc(draw, rx, ry, 14, (200, 40, 40))

            # Friction sparks on endothelium ring
            if damage_pct > 0.05:
                for i in range(12):
                    angle = math.radians(i * 30)
                    sx = int(vcx + (inner_r - 2) * math.cos(angle))
                    sy = int(vcy + (inner_r - 2) * math.sin(angle))
                    self._draw_spark(draw, sx, sy, i * 0.31, t, damage_pct)

        # ---- Friction label ----
        if damage_pct > 0.15:
            fade_col = lerp_color(bg, (255, 120, 60), damage_pct)
            text_centered(draw, (vcx, vcy + outer_r + 30),
                          "⚡ Chemical Friction", None, fade_col)
            text_centered(draw, (vcx, vcy + outer_r + 56),
                          "microscopic scratches forming", None, (180, 160, 140))

        # ---- LDL particles (right side, arriving from right) ----
        if ldl_appear > 0.01:
            # 3 LDL particles flying toward scratch sites
            for i in range(3):
                phase  = self.clamp((ldl_appear - i * 0.25) * 2, 0, 1)
                if phase <= 0:
                    continue
                ldl_start_x = W // 2 + 200
                ldl_target_x = vcx + inner_r - 20
                ldl_x = int(self.lerp(ldl_start_x, ldl_target_x, phase))
                ldl_y = vcy - 40 + i * 50
                self._draw_ldl(draw, ldl_x, ldl_y, 22, label=(i == 0))

            # Putty patches over scratches (appear after LDL arrives)
            patch_pct = self.clamp((ldl_appear - 0.6) * 3, 0, 1)
            for i in range(3):
                angle = math.radians(30 + i * 60)
                px2 = int(vcx + inner_r * math.cos(angle))
                py2 = int(vcy + inner_r * math.sin(angle))
                self._draw_putty_patch(draw, px2, py2, 18, patch_pct)

        # ---- Explainer text panel (right) ----
        tx = W // 2 + 120
        if local_t > 0.60:
            lines = [
                ("LDL isn't the enemy.", (255, 217, 61)),
                ("It's a TRANSPORT VEHICLE", (255, 217, 61)),
                ("doing an appropriate job", (220, 200, 160)),
                ("for the damaged conditions", (220, 200, 160)),
                ("it finds.", (220, 200, 160)),
            ]
            fade = self.clamp((local_t - 0.60) * 4, 0, 1)
            for li, (line, col) in enumerate(lines):
                lc = lerp_color(bg, col, fade)
                text_centered(draw, (tx + 140, H // 2 - 60 + li * 34),
                              line, None, lc)

        # ---- HUD ----
        title = scene_cfg.get("title", "Chemical Friction")
        sub   = scene_cfg.get("subtitle", "LDL: The Repair Vehicle")
        text_centered(draw, (W // 2, 48),
                      title, config.get("_font_title"), (255, 255, 255))
        text_centered(draw, (W // 2, 92),
                      sub, config.get("_font_body"), (255, 160, 80))

        # Progress bar
        bar_w = int(W * local_t)
        draw.rectangle([(0, H - 4), (bar_w, H)], fill=(255, 80, 80))
