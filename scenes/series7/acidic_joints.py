"""Scene: acidic_joints (225–270s).

Acidic body fluids, cartilage breakdown, osteoarthritis.
Shows:
  - pH indicator strip with value sliding from neutral (7.4) → acidic (6.0)
  - Joint cross-section: two bone ends with cartilage pad between them
  - Cartilage layer eroding (height shrinks, colour shifts) over scene
  - Acid droplets (green, corrosive) raining into the joint space
  - Bone edge erosion (jagged outline forms)
  - Weight arrows pressing down on joint from above
  - "Stop the Rust" call-to-action conclusion panel
  - Title HUD
"""
import math
from core.scene_base import BaseScene
from core.drawer import (
    circle, rounded_box, arrow, text_centered, lerp_color
)


class AcidicJointsScene(BaseScene):
    def __init__(self):
        super().__init__("acidic_joints", 45)

    # ------------------------------------------------------------------ helpers
    def _draw_ph_strip(self, draw, cx, cy, width, height, ph_value):
        """pH strip: colour gradient from green (7.4) → yellow → red (5.5)."""
        ph_min, ph_max = 5.5, 7.4
        ph_norm = self.clamp((ph_value - ph_min) / (ph_max - ph_min), 0, 1)
        # Background gradient bar
        for x in range(cx - width // 2, cx + width // 2):
            frac = (x - (cx - width // 2)) / width
            col  = lerp_color((255, 60, 60), (60, 200, 80), frac)
            draw.line([(x, cy - height // 2), (x, cy + height // 2)], fill=col)
        # Outline
        draw.rectangle([(cx - width // 2, cy - height // 2),
                          (cx + width // 2, cy + height // 2)],
                        outline=(200, 200, 200), width=2)
        # Indicator line at current pH
        ind_x = int((cx - width // 2) + ph_norm * width)
        draw.line([(ind_x, cy - height // 2 - 8),
                   (ind_x, cy + height // 2 + 8)],
                  fill=(255, 255, 255), width=3)
        # pH value label
        text_centered(draw, (ind_x, cy + height // 2 + 22),
                      f"pH {ph_value:.1f}", None, (255, 255, 255))
        # Scale labels
        text_centered(draw, (cx - width // 2 + 10, cy + height // 2 + 22),
                      "5.5 Acidic", None, (255, 100, 80))
        text_centered(draw, (cx + width // 2 - 10, cy + height // 2 + 22),
                      "7.4 Normal", None, (80, 200, 80))

    def _draw_joint(self, draw, cx, cy, bone_h, bone_w, cartilage_h,
                    erosion_pct, t):
        """Two bone ends with cartilage pad; erosion shrinks & cracks cartilage."""
        bone_col   = (220, 200, 160)
        bone_out   = (180, 160, 120)
        cart_col   = lerp_color((160, 220, 180), (140, 100, 80), erosion_pct)
        cart_h     = max(4, int(cartilage_h * (1 - erosion_pct * 0.8)))

        # Top bone
        rounded_box(draw,
                    (cx - bone_w // 2,
                     cy - cartilage_h // 2 - bone_h,
                     cx + bone_w // 2,
                     cy - cartilage_h // 2),
                    10, bone_col, bone_out, 2)

        # Bottom bone
        rounded_box(draw,
                    (cx - bone_w // 2,
                     cy + cartilage_h // 2,
                     cx + bone_w // 2,
                     cy + cartilage_h // 2 + bone_h),
                    10, bone_col, bone_out, 2)

        # Cartilage pad (top half)
        draw.rectangle([(cx - bone_w // 2, cy - cartilage_h // 2),
                          (cx + bone_w // 2, cy - cartilage_h // 2 + cart_h)],
                        fill=cart_col)
        # Cartilage pad (bottom half)
        draw.rectangle([(cx - bone_w // 2, cy + cartilage_h // 2 - cart_h),
                          (cx + bone_w // 2, cy + cartilage_h // 2)],
                        fill=cart_col)

        # Joint space (gap)
        joint_gap_col = lerp_color((40, 60, 80), (100, 80, 40), erosion_pct)
        gap_h = int((cartilage_h - 2 * cart_h) * (1 + erosion_pct * 0.5))
        if gap_h > 0:
            draw.rectangle([(cx - bone_w // 2, cy - gap_h // 2),
                              (cx + bone_w // 2, cy + gap_h // 2)],
                            fill=joint_gap_col)

        # Erosion cracks on bone ends
        if erosion_pct > 0.35:
            num_cracks = int(erosion_pct * 8)
            for k in range(num_cracks):
                cx2 = cx - bone_w // 2 + k * (bone_w // max(num_cracks, 1))
                draw.line([(cx2, cy - cartilage_h // 2),
                            (cx2 + 6, cy - cartilage_h // 2 + 10)],
                          fill=(180, 140, 100), width=1)
                draw.line([(cx2, cy + cartilage_h // 2),
                            (cx2 + 6, cy + cartilage_h // 2 - 10)],
                          fill=(180, 140, 100), width=1)

        # Bone spur (osteophyte) at erosion > 0.6
        if erosion_pct > 0.60:
            spur_pct = self.clamp((erosion_pct - 0.6) / 0.4, 0, 1)
            spur_x   = cx + bone_w // 2 - 10
            spur_pts = [
                (spur_x, cy - cartilage_h // 2),
                (spur_x + int(22 * spur_pct), cy - cartilage_h // 2 - int(16 * spur_pct)),
                (spur_x + int(30 * spur_pct), cy - cartilage_h // 2 + int(6 * spur_pct)),
            ]
            draw.polygon(spur_pts, fill=(200, 180, 140), outline=(160, 140, 100))
            if spur_pct > 0.7:
                text_centered(draw, (spur_x + 40, cy - cartilage_h // 2 - 18),
                              "osteophyte", None, (200, 180, 100))

    def _draw_acid_drop(self, draw, cx, cy, t_offset, t, intensity):
        """Acid drop falling into joint."""
        age   = (t * 0.7 + t_offset) % 2.5
        if age > 1.8:
            return
        drop_y = int(age * 80 * intensity)
        fade   = 1.0 - age / 1.8
        r      = max(3, int(7 * fade))
        col    = lerp_color((80, 160, 40), (200, 220, 60), t_offset % 1.0)
        col    = (int(col[0] * fade), int(col[1] * fade), int(col[2] * fade))
        circle(draw, cx, cy + drop_y, r, col)
        # Teardrop tail
        draw.line([(cx, cy + drop_y - r),
                   (cx, cy + drop_y - r - int(8 * fade))],
                  fill=col, width=max(1, int(2 * fade)))

    # ------------------------------------------------------------------ render
    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        scene_cfg = config.get("scenes", {}).get("acidic_joints", {})

        ag  = config.get("color_acid_green",        (180, 200, 100))
        rb  = config.get("color_rust_brown",        (160, 110, 60))
        ir  = config.get("color_inflammation_red",  (255, 80, 80))
        bg  = config.get("color_background",        (20, 25, 40))
        py  = config.get("color_plaque_yellow",     (255, 217, 61))

        # ---- Phase timing ----
        # 0.00–0.18: joint appears
        # 0.18–0.50: pH drops, acid drops fall
        # 0.50–0.80: cartilage erodes, osteophytes form
        # 0.80–1.00: weight arrows, conclusion CTA

        joint_appear  = self.smoothstep(self.clamp(local_t / 0.18, 0, 1))
        ph_drop       = self.clamp((local_t - 0.18) / 0.32, 0, 1)
        erosion_pct   = self.smoothstep(self.clamp((local_t - 0.40) / 0.40, 0, 1))
        cta_appear    = self.smoothstep(self.clamp((local_t - 0.80) / 0.20, 0, 1))

        ph_current    = self.lerp(7.4, 5.8, ph_drop)

        # ---- pH strip (top-left) ----
        if local_t > 0.10:
            ph_fade = self.clamp((local_t - 0.10) * 5, 0, 1)
            self._draw_ph_strip(draw, 340, 200, 420, 30, ph_current)
            text_centered(draw, (340, 148),
                          "Body Fluid Acidity", None,
                          lerp_color(bg, (200, 220, 160), ph_fade))

        # ---- Joint cross-section (centre) ----
        jcx, jcy = W // 2 - 60, H // 2 + 30
        bone_h_full   = int(100 * joint_appear)
        bone_w_full   = int(160 * joint_appear)
        cart_h_full   = int(60 * joint_appear)

        if bone_h_full > 4:
            self._draw_joint(draw, jcx, jcy, bone_h_full, bone_w_full,
                             cart_h_full, erosion_pct, t)

            # Acid drops falling into joint space
            if ph_drop > 0.2:
                acid_intens = self.clamp((ph_drop - 0.2) / 0.5, 0, 1)
                for i in range(14):
                    drop_cx = jcx - bone_w_full // 2 + i * (bone_w_full // 13)
                    self._draw_acid_drop(draw, drop_cx, jcy - cart_h_full - 60,
                                         i * 0.23, t, acid_intens)

            # Cartilage status label
            if erosion_pct > 0.1:
                cart_status = lerp_color((100, 220, 120), (200, 80, 60), erosion_pct)
                label = (f"Cartilage: {int((1 - erosion_pct * 0.8) * 100)}% remaining"
                         if erosion_pct < 0.95
                         else "Bone-on-Bone!")
                text_centered(draw, (jcx, jcy + bone_h_full // 2 + cart_h_full + 30),
                              label, None, cart_status)

        # ---- Weight / load arrows ----
        if local_t > 0.55 and bone_h_full > 4:
            load_pct = self.clamp((local_t - 0.55) / 0.25, 0, 1)
            for i in range(3):
                ax = jcx - 60 + i * 60
                arrow(draw,
                      (ax, jcy - bone_h_full // 2 - cart_h_full - int(50 * load_pct)),
                      (ax, jcy - bone_h_full // 2 - cart_h_full - 4),
                      (255, 140, 60), 3, 10)
            if load_pct > 0.6:
                text_centered(draw, (jcx, jcy - bone_h_full // 2 - cart_h_full - 70),
                              "Mechanical Load (weight gain)",
                              None, (255, 160, 80))

        # ---- Osteoarthritis annotation ----
        if erosion_pct > 0.30:
            fade = self.clamp((erosion_pct - 0.30) * 2, 0, 1)
            text_centered(draw, (jcx + 220, jcy),
                          "Osteoarthritis =", None,
                          lerp_color(bg, (255, 200, 80), fade))
            text_centered(draw, (jcx + 220, jcy + 28),
                          "Chemical Insult +", None,
                          lerp_color(bg, (255, 140, 60), fade))
            text_centered(draw, (jcx + 220, jcy + 56),
                          "Mechanical Load", None,
                          lerp_color(bg, (255, 100, 60), fade))

        # ---- CTA: Stop the Rust ----
        if cta_appear > 0.05:
            box_w, box_h = 480, 120
            bx = W // 2 - box_w // 2
            by = H - box_h - 60
            cta_bg = lerp_color(bg, (60, 20, 20), cta_appear * 0.9)
            rounded_box(draw, (bx, by, bx + box_w, by + box_h), 16,
                        cta_bg, (255, 80, 80), 2)
            text_centered(draw, (W // 2, by + 32),
                          "To stop the RUST —",
                          config.get("_font_body"),
                          lerp_color(bg, (255, 255, 255), cta_appear))
            text_centered(draw, (W // 2, by + 68),
                          "LOWER THE INSULIN THAT FUELS THE FIRE",
                          config.get("_font_body"),
                          lerp_color(bg, (255, 200, 60), cta_appear))

        # ---- HUD ----
        title = scene_cfg.get("title", "Acidic Joints")
        sub   = scene_cfg.get("subtitle", "Chemical Insult on Cartilage & Bone")
        text_centered(draw, (W // 2, 48),
                      title, config.get("_font_title"), (255, 255, 255))
        text_centered(draw, (W // 2, 92),
                      sub, config.get("_font_body"), (180, 200, 100))

        bar_w = int(W * local_t)
        draw.rectangle([(0, H - 4), (bar_w, H)], fill=(255, 80, 80))