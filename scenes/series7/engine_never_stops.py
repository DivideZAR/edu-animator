"""Scene: engine_never_stops (0–45s).

Visualizes inflammation as an engine that never stops idling.
Shows:
  - A stylized car engine block with animated RPM needle at 2000 RPM
  - Heat waves / thermal shimmer radiating from the engine
  - An exhausted immune cell worker figure to the right
  - Pulsing 'simmering' overlay that slowly intensifies over the scene
  - Disease foundation blocks rising from the bottom
  - Title + subtitle HUD
"""
import math
from core.scene_base import BaseScene
from core.drawer import (
    circle, rounded_box, arrow, text_centered, lerp_color
)


class EngineNeverStopsScene(BaseScene):
    def __init__(self):
        super().__init__("engine_never_stops", 45)

    # ------------------------------------------------------------------ helpers
    def _draw_engine_block(self, draw, cx, cy, scale, heat_pct):
        """Draw a stylised engine block with cylinder bores."""
        W = int(120 * scale)
        H = int(90 * scale)
        x0, y0 = cx - W // 2, cy - H // 2

        # Body
        base_col = (80, 60, 45)
        hot_col  = (210, 100, 30)
        body_col = lerp_color(base_col, hot_col, heat_pct)
        rounded_box(draw, (x0, y0, x0 + W, y0 + H), int(8 * scale),
                    body_col, (200, 160, 80), max(1, int(2 * scale)))

        # Cylinder bores (3)
        bore_r = int(14 * scale)
        bore_y = cy - int(10 * scale)
        for i in range(3):
            bx = cx - int(36 * scale) + i * int(36 * scale)
            bore_inner = lerp_color((30, 20, 15), (200, 80, 20), heat_pct)
            circle(draw, bx, bore_y, bore_r, bore_inner,
                   (150, 120, 60), max(1, int(2 * scale)))

        # Oil cap
        oc_col = lerp_color((60, 60, 60), (180, 60, 20), heat_pct)
        circle(draw, cx, y0 - int(8 * scale), int(10 * scale),
               oc_col, (200, 200, 200), 1)

    def _draw_rpm_gauge(self, draw, cx, cy, r, rpm_pct, color):
        """Arc gauge from 0 to 8000 RPM. rpm_pct = 0..1 (0=0k, 1=8k)."""
        import PIL.ImageDraw as ID
        # Outer ring
        circle(draw, cx, cy, r, (30, 30, 50), (180, 160, 80), 2)
        # Arc sweep: 210° start, 300° total
        arc_start = 210
        arc_end   = int(210 + 300 * rpm_pct)
        arc_col   = lerp_color((80, 200, 80), (255, 60, 60), rpm_pct)
        # We approximate the arc with line segments
        prev = None
        for deg in range(arc_start, arc_end + 1, 3):
            rad = math.radians(deg)
            px = int(cx + (r - 6) * math.cos(rad))
            py = int(cy + (r - 6) * math.sin(rad))
            if prev:
                draw.line([prev, (px, py)], fill=arc_col, width=4)
            prev = (px, py)

        # Needle
        needle_deg = arc_start + 300 * rpm_pct
        rad = math.radians(needle_deg)
        nx = int(cx + (r - 14) * math.cos(rad))
        ny = int(cy + (r - 14) * math.sin(rad))
        draw.line([(cx, cy), (nx, ny)], fill=(255, 255, 255), width=3)
        circle(draw, cx, cy, 5, (255, 255, 255))

        # Label at bottom of gauge
        text_centered(draw, (cx, cy + r + 14), "RPM x1000",
                      None, (180, 160, 100))

    def _draw_heat_waves(self, draw, cx, cy_top, width, t, intensity):
        """Wavy heat shimmer lines above the engine."""
        num_lines = int(5 * intensity) + 2
        for i in range(num_lines):
            y_base = cy_top - 18 * (i + 1)
            alpha_fade = 1.0 - i / (num_lines + 1)
            wave_col = lerp_color((255, 120, 20),
                                  (255, 200, 100),
                                  alpha_fade * intensity)
            prev = None
            for x in range(cx - width // 2, cx + width // 2, 6):
                phase = t * 3.0 + i * 0.7
                y = int(y_base + math.sin((x - cx) * 0.05 + phase) * 6 * intensity)
                if prev:
                    draw.line([prev, (x, y)], fill=wave_col,
                              width=max(1, int(2 * alpha_fade)))
                prev = (x, y)

    def _draw_immune_worker(self, draw, cx, cy, scale, fatigue):
        """Stick-figure immune worker — slumping with fatigue."""
        # Body
        head_r = int(18 * scale)
        body_col = lerp_color((100, 200, 120), (120, 80, 80), fatigue)
        circle(draw, cx, cy - int(50 * scale), head_r, body_col,
               (200, 200, 200), 2)
        # Torso
        torso_lean = int(fatigue * 15)
        draw.line([(cx, cy - int(32 * scale)),
                   (cx + torso_lean, cy + int(10 * scale))],
                  fill=body_col, width=int(4 * scale))
        # Arms
        arm_droop = int(fatigue * 20)
        draw.line([(cx + torso_lean // 2, cy - int(15 * scale)),
                   (cx - int(22 * scale) + torso_lean, cy + arm_droop)],
                  fill=body_col, width=int(3 * scale))
        draw.line([(cx + torso_lean // 2, cy - int(15 * scale)),
                   (cx + int(22 * scale) + torso_lean, cy + arm_droop)],
                  fill=body_col, width=int(3 * scale))
        # Legs
        draw.line([(cx + torso_lean, cy + int(10 * scale)),
                   (cx - int(12 * scale) + torso_lean, cy + int(48 * scale))],
                  fill=body_col, width=int(3 * scale))
        draw.line([(cx + torso_lean, cy + int(10 * scale)),
                   (cx + int(12 * scale) + torso_lean, cy + int(48 * scale))],
                  fill=body_col, width=int(3 * scale))
        # Sweat drops when fatigued
        if fatigue > 0.4:
            for i in range(3):
                sx = cx + int(22 * scale) + torso_lean + i * 10
                sy = cy - int(40 * scale) + i * 8
                circle(draw, sx, sy, 3, (100, 180, 255))

    def _draw_disease_blocks(self, draw, cx, base_y, local_t):
        """Rising disease foundation blocks, appear in sequence."""
        labels = ["Type 2
Diabetes", "Heart
Disease", "Alzheimer's",
                  "Cancer", "Stroke", "Fatty
Liver"]
        cols   = [(200, 80, 80), (255, 100, 60), (200, 120, 200),
                  (255, 80, 80), (200, 60, 140), (180, 140, 60)]
        bw, bh = 130, 52
        gap    = 16
        total  = len(labels)
        start_x = cx - (total * (bw + gap)) // 2

        for i, (label, col) in enumerate(zip(labels, cols)):
            # Stagger appearance: each block appears at local_t ~ i/(total+2)
            appear_t = self.clamp((local_t - i / (total + 2)) * 3, 0, 1)
            if appear_t <= 0:
                continue
            by = int(self.lerp(base_y + 80, base_y, appear_t))
            bx = start_x + i * (bw + gap)
            # Pulsing alpha-simulated glow via slightly lighter outline
            outline_col = lerp_color(col, (255, 255, 255),
                                     0.2 + 0.1 * math.sin(self.t_global + i))
            rounded_box(draw, (bx, by, bx + bw, by + bh), 8,
                        col, outline_col, 2)
            # Label text (two lines)
            lines = label.split("\n")
            for li, line in enumerate(lines):
                ly = by + 14 + li * 18
                text_centered(draw, (bx + bw // 2, ly), line, None,
                              (255, 255, 255))

    # ------------------------------------------------------------------ render
    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        self.t_global = t

        scene_cfg = config.get("scenes", {}).get("engine_never_stops", {})
        rc  = config.get("color_rust_brown",       (160, 110, 60))
        ir  = config.get("color_inflammation_red", (255, 80, 80))
        bg  = config.get("color_background",       (20, 25, 40))

        # ---- Phase markers ----
        # 0.00–0.15: intro fade-in, engine shown
        # 0.15–0.55: RPM climbs to 2000
        # 0.55–0.80: heat waves intensify, worker slumps
        # 0.80–1.00: disease blocks rise from bottom

        heat_pct    = self.smoothstep(self.clamp((local_t - 0.1) * 2.0, 0, 1))
        rpm_target  = 0.25   # 2000 / 8000 = 0.25
        rpm_pct     = self.smoothstep(self.clamp((local_t - 0.15) / 0.40, 0, 1)) * rpm_target
        fatigue     = self.smoothstep(self.clamp((local_t - 0.50) / 0.35, 0, 1))
        wave_intens = self.clamp((local_t - 0.30) / 0.40, 0, 1)

        # ---- Simmering background pulse ----
        pulse = 0.04 * math.sin(t * 4.0) + 0.04
        sim_col = (int(ir[0] * pulse * 2), int(ir[1] * pulse * 0.3), int(ir[2] * pulse * 0.3))
        draw.rectangle([(0, 0), (W, H)], fill=sim_col)

        # ---- Engine block (center-left) ----
        eng_cx, eng_cy = W // 2 - 240, H // 2 + 20
        scale = 1.8
        self._draw_engine_block(draw, eng_cx, eng_cy, scale, heat_pct)
        self._draw_heat_waves(draw, eng_cx, eng_cy - int(45 * scale),
                              int(130 * scale), t, wave_intens)

        # ---- RPM gauge (right of engine) ----
        gauge_cx, gauge_cy = eng_cx + 240, eng_cy - 30
        self._draw_rpm_gauge(draw, gauge_cx, gauge_cy, 80, rpm_pct, ir)

        # RPM text
        rpm_value = int(rpm_pct * 8000)
        rpm_col   = lerp_color((80, 200, 80), (255, 60, 60), rpm_pct / rpm_target)
        text_centered(draw, (gauge_cx, gauge_cy - 14),
                      f"{rpm_value:,} RPM", None, rpm_col)

        # ---- "2000 RPM" annotation arrow ----
        if rpm_pct >= rpm_target - 0.01:
            target_deg = 210 + 300 * rpm_target
            tr = math.radians(target_deg)
            tip_x = int(gauge_cx + 64 * math.cos(tr))
            tip_y = int(gauge_cy + 64 * math.sin(tr))
            arrow(draw, (tip_x + 30, tip_y - 30), (tip_x, tip_y),
                  (255, 200, 60), 2, 8)
            text_centered(draw, (tip_x + 70, tip_y - 38),
                          "2,000 RPM", None, (255, 200, 60))
            text_centered(draw, (tip_x + 70, tip_y - 18),
                          "ALL NIGHT", None, (255, 140, 40))

        # ---- Immune worker (far right) ----
        worker_cx = W // 2 + 380
        worker_cy = H // 2 + 30
        self._draw_immune_worker(draw, worker_cx, worker_cy, 1.2, fatigue)
        if fatigue > 0.2:
            text_centered(draw, (worker_cx, worker_cy + 90),
                          "Immune System", None, (200, 200, 200))
            text_centered(draw, (worker_cx, worker_cy + 114),
                          "Never Resting", None, (255, 100, 100))

        # ---- "PARKED but ENGINE ON" label ----
        if local_t > 0.10:
            fade_in = self.clamp((local_t - 0.10) * 5, 0, 1)
            label_col = lerp_color(bg, (255, 200, 60), fade_in)
            text_centered(draw, (eng_cx, eng_cy + int(70 * scale)),
                          "PARKED — ENGINE STILL IDLING", None, label_col)

        # ---- Disease blocks at bottom ----
        if local_t > 0.70:
            self._draw_disease_blocks(draw, W // 2, H - 90, local_t)
            text_centered(draw, (W // 2, H - 110),
                          "Foundation of 90%+ Chronic Diseases",
                          None, (220, 180, 100))

        # ---- HUD Title ----
        title = scene_cfg.get("title", "Inflammation: The Idling Engine")
        sub   = scene_cfg.get("subtitle", "Chronic low-grade heat, wear & tear")
        text_centered(draw, (W // 2, 48),
                      title, config.get("_font_title"), (255, 255, 255))
        text_centered(draw, (W // 2, 92),
                      sub, config.get("_font_body"), (200, 160, 100))

        # Progress bar
        bar_w = int(W * local_t)
        draw.rectangle([(0, H - 4), (bar_w, H)], fill=(255, 80, 80))
