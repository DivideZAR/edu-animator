"""Scene: rusty_mitochondria (180–225s).

Damaged mitochondria spewing free radicals and oxidative stress.
Shows:
  - Healthy mitochondrion (clean, green glow) → damaged (rust-brown, cracked)
  - Clean-burn blue flame vs dirty black-smoke exhaust
  - Free radical particles (spiky red) emanating outward
  - DNA strand nearby accumulating oxidative damage marks
  - Side-by-side: clean burn vs smoky burn comparison
  - Title HUD
"""
import math
from core.scene_base import BaseScene
from core.drawer import (
    circle, rounded_box, arrow, text_centered, mitochondrion, lerp_color
)


class RustyMitoScene(BaseScene):
    def __init__(self):
        super().__init__("rusty_mitochondria", 45)

    # ------------------------------------------------------------------ helpers
    def _draw_mito(self, draw, cx, cy, scale, damage_pct):
        """Mitochondrion oval with cristae; colour shifts healthy→rusty."""
        rx = int(80 * scale)
        ry = int(45 * scale)
        outer_col = lerp_color((100, 220, 120), (160, 110, 60), damage_pct)
        inner_col = lerp_color((60, 180, 80),   (120, 70, 30),  damage_pct)
        # Outer membrane
        draw.ellipse([(cx - rx, cy - ry), (cx + rx, cy + ry)],
                     fill=outer_col, outline=(200, 200, 200), width=2)
        # Inner membrane (slightly smaller)
        draw.ellipse([(cx - int(rx * 0.8), cy - int(ry * 0.8)),
                      (cx + int(rx * 0.8), cy + int(ry * 0.8))],
                     fill=inner_col)
        # Cristae folds (horizontal lines)
        crista_col = lerp_color((40, 150, 60), (100, 60, 20), damage_pct)
        for i in range(4):
            y_fold = cy - int(ry * 0.5) + i * int(ry * 0.3)
            x_start = cx - int(rx * 0.6)
            x_end   = cx + int(rx * 0.6)
            draw.arc([(x_start, y_fold - 8), (x_end, y_fold + 8)],
                     start=0, end=180, fill=crista_col, width=2)
        # Damage cracks
        if damage_pct > 0.4:
            num_cracks = int(damage_pct * 6)
            for i in range(num_cracks):
                angle = math.radians(i * (360 / max(1, num_cracks)))
                cx2 = int(cx + rx * 0.75 * math.cos(angle))
                cy2 = int(cy + ry * 0.75 * math.sin(angle))
                ex  = int(cx2 + 12 * math.cos(angle + 0.3))
                ey  = int(cy2 + 12 * math.sin(angle + 0.3))
                draw.line([(cx2, cy2), (ex, ey)],
                          fill=(80, 50, 20), width=2)

    def _draw_free_radical(self, draw, cx, cy, r, t_offset, t, intensity):
        """Spiky free radical particle — animated outward drift."""
        age  = (t * 0.8 + t_offset) % 2.0
        if age > 1.2:
            return
        drift = int(age * 120 * intensity)
        fade  = 1.0 - age / 1.2
        angle = math.radians(t_offset * 137.5)  # golden angle spread
        px = int(cx + drift * math.cos(angle))
        py = int(cy + drift * math.sin(angle))
        rad = max(2, int(r * fade))
        base_col = lerp_color((255, 80, 80), (255, 200, 60), t_offset % 1.0)
        col = (int(base_col[0] * fade), int(base_col[1] * fade),
               int(base_col[2] * fade))
        circle(draw, px, py, rad, col)
        # Spikes
        for i in range(6):
            spike_angle = math.radians(i * 60 + t * 30)
            sx = int(px + (rad + 4) * math.cos(spike_angle))
            sy = int(py + (rad + 4) * math.sin(spike_angle))
            draw.line([(px, py), (sx, sy)], fill=col, width=1)

    def _draw_smoke_particle(self, draw, cx, cy, t_offset, t, intensity):
        """Dark smoke puff drifting upward."""
        age   = (t * 0.5 + t_offset) % 3.0
        if age > 2.0:
            return
        rise  = int(age * 60 * intensity)
        sway  = int(math.sin(age * 2 + t_offset) * 20)
        fade  = max(0, 1.0 - age / 2.0)
        r     = max(3, int((8 + age * 12) * fade))
        px = cx + sway
        py = cy - rise
        gray_val = int(100 + 30 * fade)
        col = (gray_val, gray_val, gray_val + 10)
        circle(draw, px, py, r, col)

    def _draw_dna_strand(self, draw, cx, cy, length, damage_pct, t):
        """Simple double-helix DNA; damage marks appear as dark blotches."""
        n = 40
        for i in range(n - 1):
            x0 = cx - length // 2 + i * (length // n)
            x1 = x0 + length // n
            phase = i * 0.4
            y0a = cy + int(20 * math.sin(phase + t * 0.5))
            y1a = cy + int(20 * math.sin(phase + 0.4 + t * 0.5))
            y0b = cy - int(20 * math.sin(phase + t * 0.5))
            y1b = cy - int(20 * math.sin(phase + 0.4 + t * 0.5))
            # Two backbone strands
            draw.line([(x0, y0a), (x1, y1a)], fill=(80, 160, 220), width=3)
            draw.line([(x0, y0b), (x1, y1b)], fill=(80, 220, 160), width=3)
            # Base-pair rungs
            if i % 3 == 0:
                draw.line([(x0, y0a), (x0, y0b)], fill=(180, 180, 180), width=1)

        # Oxidative damage blotches
        num_dmg = int(damage_pct * 12)
        for k in range(num_dmg):
            dx = cx - length // 2 + k * (length // max(num_dmg, 1))
            dy = cy + int(math.sin(k * 0.6) * 20)
            dmg_r = 6
            circle(draw, dx, dy, dmg_r, (200, 60, 60), (255, 80, 80), 1)

    # ------------------------------------------------------------------ render
    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        scene_cfg = config.get("scenes", {}).get("rusty_mitochondria", {})

        sg  = config.get("color_smoke_gray",        (120, 120, 130))
        rb  = config.get("color_rust_brown",        (160, 110, 60))
        ir  = config.get("color_inflammation_red",  (255, 80, 80))
        hb  = config.get("color_healthy_blue",      (100, 220, 120))
        bg  = config.get("color_background",        (20, 25, 40))

        # ---- Phase timing ----
        # 0.00–0.20: healthy mito introduced
        # 0.20–0.55: damage builds, mito turns rusty
        # 0.55–0.80: free radicals spew, smoke fills upper area
        # 0.80–1.00: DNA damage panel; comparative text

        mito_appear   = self.smoothstep(self.clamp(local_t / 0.20, 0, 1))
        damage_pct    = self.smoothstep(self.clamp((local_t - 0.20) / 0.35, 0, 1))
        radical_intens = self.clamp((local_t - 0.55) / 0.25, 0, 1)
        dna_appear    = self.smoothstep(self.clamp((local_t - 0.75) / 0.25, 0, 1))

        # ---- Healthy mito (left, fading out) ----
        healthy_fade = self.clamp(1.0 - damage_pct * 2, 0, 1)
        if mito_appear > 0.05 and healthy_fade > 0.05:
            hcx, hcy = W // 2 - 400, H // 2
            scale_h = mito_appear
            self._draw_mito(draw, hcx, hcy, scale_h, 0.0)
            text_centered(draw, (hcx, hcy + int(55 * scale_h) + 18),
                          "Healthy — Clean Burn", None,
                          lerp_color(bg, hb, healthy_fade))
            # Clean blue flame below
            for fi in range(5):
                fx = hcx - 10 + fi * 5
                fy = hcy + int(48 * scale_h) + 10
                fh = 20 + fi * 4
                flame_col = lerp_color((80, 160, 255), (60, 220, 200), fi / 5)
                draw.line([(fx, fy), (fx, fy + fh)],
                          fill=flame_col, width=3)

        # ---- Damaged mito (centre) ----
        if mito_appear > 0.05:
            mcx, mcy = W // 2 - 40, H // 2
            self._draw_mito(draw, mcx, mcy, mito_appear, damage_pct)
            status_col = lerp_color(hb, ir, damage_pct)
            status_txt = "Metabolic Stress" if damage_pct > 0.5 else "Energy Factory"
            text_centered(draw, (mcx, mcy + int(55 * mito_appear) + 18),
                          status_txt, None, status_col)

            # Free radicals emanating from mito
            if radical_intens > 0.05:
                for i in range(20):
                    self._draw_free_radical(
                        draw, mcx, mcy, 7, i * 0.31, t, radical_intens)

            # Smoke particles rising upward
            if radical_intens > 0.1:
                for i in range(15):
                    self._draw_smoke_particle(
                        draw, mcx + int(math.sin(i) * 30), mcy - 50,
                        i * 0.27, t, radical_intens)
                text_centered(draw, (mcx, mcy - 140),
                              "Oxidative Smoke",
                              None, lerp_color(bg, sg, radical_intens))

        # ---- "Rusty engine" label ----
        if damage_pct > 0.5:
            fade = self.clamp((damage_pct - 0.5) * 2, 0, 1)
            text_centered(draw, (W // 2 - 40, H // 2 + 120),
                          "Dirty Burn → Free Radicals",
                          None, lerp_color(bg, (255, 140, 40), fade))

        # ---- DNA strand (right side) ----
        if dna_appear > 0.05:
            dna_cx, dna_cy = W // 2 + 340, H // 2 + 20
            self._draw_dna_strand(draw, dna_cx, dna_cy, 380,
                                  damage_pct * dna_appear, t)
            text_centered(draw, (dna_cx, dna_cy + 60),
                          "DNA Damage", None,
                          lerp_color(bg, ir, dna_appear))
            text_centered(draw, (dna_cx, dna_cy + 84),
                          "Accelerated Aging", None,
                          lerp_color(bg, (200, 160, 100), dna_appear))

        # ---- HUD ----
        title = scene_cfg.get("title", "Rusty Mitochondria")
        sub   = scene_cfg.get("subtitle", "Free Radicals & Oxidative Stress")
        text_centered(draw, (W // 2, 48),
                      title, config.get("_font_title"), (255, 255, 255))
        text_centered(draw, (W // 2, 92),
                      sub, config.get("_font_body"), (160, 120, 80))

        bar_w = int(W * local_t)
        draw.rectangle([(0, H - 4), (bar_w, H)], fill=(255, 80, 80))