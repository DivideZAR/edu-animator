"""
Drawing utilities for educational animations.
Provides reusable shapes: molecules, cell structures, arrows, particles.
"""
import math
from PIL import ImageDraw

# ─── Color helpers ───────────────────────────────────────────────────────────

def rgba(color, alpha=1.0):
    """Apply alpha to an RGB tuple for RGBA drawing (not supported by default,
    but useful for overlay compositing)."""
    return tuple(int(c * alpha) for c in color)

def lerp_color(a, b, t):
    """Interpolate between two RGB colors."""
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

# ─── Generic shapes ──────────────────────────────────────────────────────────

def circle(draw, cx, cy, r, fill=None, outline=None, width=2):
    """Draw a circle."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=outline, width=width)

def rounded_box(draw, rect, radius, fill=None, outline=None, width=1):
    """Draw a rounded rectangle. rect = (x1, y1, x2, y2)."""
    if fill and len(fill) == 4 and isinstance(fill[3], int):
        # RGBA to tuple for draw
        from PIL import Image
        pass  # fall through — underlying draw ignores alpha
    draw.rounded_rectangle(rect, radius=radius, fill=fill, outline=outline, width=width)

def arrow(draw, start, end, color, width=3, head_size=12):
    """Draw an arrow from start to end."""
    draw.line([start, end], fill=color, width=width)
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    angle = math.atan2(dy, dx)
    p1 = (end[0] - head_size * math.cos(angle - 0.4),
          end[1] - head_size * math.sin(angle - 0.4))
    p2 = (end[0] - head_size * math.cos(angle + 0.4),
          end[1] - head_size * math.sin(angle + 0.4))
    draw.polygon([end, p1, p2], fill=color)

def text_centered(draw, pos, text, font, color):
    """Draw text centered at pos."""
    draw.text(pos, text, font=font, fill=color, anchor="mm")

# ─── Molecules ───────────────────────────────────────────────────────────────

def glucose_ring(draw, cx, cy, radius=16, fill=(107, 203, 119), outline=(255, 255, 255), width=2):
    """Draw a hexagonal glucose ring."""
    pts = []
    for i in range(6):
        a = i * math.pi / 3 - math.pi / 6
        pts.append((cx + radius * math.cos(a), cy + radius * math.sin(a)))
    draw.polygon(pts, fill=fill, outline=outline, width=width)
    return pts  # vertex positions for OH-group drawing

def glucose_molecule(draw, cx, cy, scale=1.0, color=(107, 203, 119)):
    """Draw a detailed glucose molecule: hexagon ring + OH branches."""
    r = 16 * scale
    vertices = glucose_ring(draw, cx, cy, r, color, (255, 255, 255), 2)
    # OH groups on alternating vertices (positions 0, 2, 4)
    for idx in [0, 2, 4]:
        vx, vy = vertices[idx]
        a = idx * math.pi / 3 - math.pi / 6
        ox = vx + 6 * scale * math.cos(a)
        oy = vy + 6 * scale * math.sin(a)
        draw.line([(vx, vy), (ox, oy)], fill=(255, 255, 255), width=2)
        circle(draw, int(ox), int(oy), int(3 * scale), (255, 100, 100))

def insulin_molecule(draw, cx, cy, scale=1.0, rotation=0):
    """Draw simplified insulin: two polypeptide chains + disulfide bonds."""
    s = 12 * scale
    # A-chain (outer octagon)
    pts = [(cx + s * math.cos(rotation + i * 2 * math.pi / 8),
            cy + s * math.sin(rotation + i * 2 * math.pi / 8)) for i in range(8)]
    draw.polygon(pts, fill=(255, 200, 150), outline=(255, 255, 255), width=2)

    # B-chain (inner hexagon)
    s2 = 7 * scale
    pts2 = [(cx + s2 * math.cos(rotation + math.pi / 6 + i * 2 * math.pi / 6),
             cy + s2 * math.sin(rotation + math.pi / 6 + i * 2 * math.pi / 6)) for i in range(6)]
    draw.polygon(pts2, fill=(255, 150, 100), outline=(255, 255, 255), width=1)

    # Disulfide bridges
    for i in range(3):
        a1 = rotation + i * 2 * math.pi / 8
        a2 = rotation + math.pi / 6 + i * 2 * math.pi / 6
        draw.line([(cx + s * math.cos(a1), cy + s * math.sin(a1)),
                    (cx + s2 * math.cos(a2), cy + s2 * math.sin(a2))],
                   fill=(255, 255, 0), width=1)

# ─── Cell Structures ─────────────────────────────────────────────────────────

def insulin_receptor(draw, cx, cy, scale=1.0, color=(255, 217, 61)):
    """Draw Y-shaped insulin receptor embedded in membrane."""
    w = max(2, int(4 * scale))
    # Extracellular arms
    draw.line([(cx, cy), (cx - 30 * scale, cy - 45 * scale)], fill=color, width=w)
    draw.line([(cx, cy), (cx + 30 * scale, cy - 45 * scale)], fill=color, width=w)
    # Transmembrane
    draw.line([(cx, cy), (cx, cy + 30 * scale)], fill=color, width=w)
    # Intracellular
    draw.line([(cx, cy + 30 * scale), (cx - 15 * scale, cy + 50 * scale)], fill=color, width=w // 2)
    draw.line([(cx, cy + 30 * scale), (cx + 15 * scale, cy + 50 * scale)], fill=color, width=w // 2)
    # Binding pockets
    for dx in [-30, 30]:
        circle(draw, int(cx + dx * scale), int(cy - 45 * scale), int(5 * scale),
               (255, 180, 50), (255, 255, 255), 2)

def cell_membrane(draw, x1, x2, y, color=(150, 150, 180), head_count=25):
    """Draw phospholipid bilayer line with circular heads."""
    draw.line([(x1, y), (x2, y)], fill=color, width=4)
    for i in range(head_count):
        x = x1 + i * (x2 - x1) / (head_count - 1)
        circle(draw, int(x), y - 2, 4, (180, 200, 220), None, 0)
        circle(draw, int(x), y + 2, 4, (180, 200, 220), None, 0)

def glut4_channel(draw, cx, cy, scale=1.0, open_pct=1.0):
    """Draw GLUT4 transporter as a channel with variable opening."""
    w = 36 * scale
    gap = int(w * open_pct * 0.6)
    left = cx - w // 2
    right = cx + w // 2
    draw.rectangle([(left, cy - 8), (cx - gap // 2, cy + 8)], fill=(107, 203, 119), outline=(255, 255, 255), width=2)
    draw.rectangle([(cx + gap // 2, cy - 8), (right, cy + 8)], fill=(107, 203, 119), outline=(255, 255, 255), width=2)
    if open_pct > 0:
        draw.rectangle([(cx - gap // 2, cy - 4), (cx + gap // 2, cy + 4)], fill=(150, 255, 150))

def mitochondrion(draw, cx, cy, scale=1.0):
    """Draw simplified mitochondrion with cristae."""
    dw, dh = 100 * scale, 60 * scale
    draw.ellipse([cx - dw // 2, cy - dh // 2, cx + dw // 2, cy + dh // 2],
                 fill=(180, 80, 180), outline=(255, 255, 255), width=3)
    for i in range(5):
        x = cx - dw // 3 + i * (2 * dw // 3) / 4
        draw.line([(x, cy - dh // 3), (x, cy + dh // 3)], fill=(255, 200, 255), width=2)

# ─── Backgrounds ────────────────────────────────────────────────────────────

def draw_stars(draw, w, h, count=30, bright=0.5):
    """Draw a few subtle dots in the background for visual interest."""
    import random
    random.seed(42)
    for _ in range(count):
        x = random.randint(0, w)
        y = random.randint(0, h)
        r = random.randint(1, 2)
        circle(draw, x, y, r, (int(100 * bright), int(100 * bright), int(130 * bright)))
