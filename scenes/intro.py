"""Scene: Title + introduction (0-5.79s)."""
from core.scene_base import BaseScene
from core.drawer import text_centered, glucose_molecule


class IntroScene(BaseScene):
    def __init__(self):
        super().__init__("intro", 5.79)

    def render(self, draw, t, local_t, config):
        W, H = self.W, self.H
        cfg = config.get("scenes", {}).get("intro", {})
        title = cfg.get("title", "How Insulin Works")
        subtitle = cfg.get("subtitle", "at the Cellular Level")
        tagline = cfg.get("tagline", "A detailed look at glucose metabolism")

        # Dark backdrop card
        alpha = self.clamp(local_t * 3)
        card = (W // 4, H // 4, 3 * W // 4, 3 * H // 4)
        # Draw dark overlay by filling a large rect with semi-transparent look
        # Since ImageDraw doesn't support RGBA, we do a solid dark fill with fade
        draw.rectangle(card, fill=(int(24 * (1 - alpha) + 0 * alpha),
                                   int(24 * (1 - alpha) + 0 * alpha),
                                   int(42 * (1 - alpha) + 0 * alpha)))

        # Title text
        text_centered(draw, (W // 2, H // 3), title,
                      cfg.get("_font_title"), cfg.get("color_primary", (255, 107, 107)))
        text_centered(draw, (W // 2, H // 3 + 75), subtitle,
                      cfg.get("_font_body"), (255, 255, 255))
        text_centered(draw, (W // 2, H // 2 + 40), tagline,
                      cfg.get("_font_label"), (200, 200, 220))

        # Glucose molecule flying in
        if local_t > 0.5:
            gt = self.clamp((local_t - 0.5) * 2)
            gx = int(self.lerp(W + 100, W // 2, gt))
            glucose_molecule(draw, gx, H // 2 + 130, 1.5,
                             config.get("color_accent", (107, 203, 119)))
            text_centered(draw, (gx, H // 2 + 185), "C\u2086H\u2081\u2082O\u2086",
                          cfg.get("_font_small"), config.get("color_accent", (107, 203, 119)))

        # Subtle bloodstream background
        for i in range(10):
            gx2 = (i * 200 + int(t * 30) % 500) % W
            from core.drawer import glucose_molecule as gm
            gm(draw, gx2, 150 + i * 50, 0.5,
               (config.get("color_accent", (107, 203, 119))[0] // 2,
                config.get("color_accent", (107, 203, 119))[1] + 40,
                config.get("color_accent", (107, 203, 119))[2] // 2))
        text_centered(draw, (W // 2, 50), "Bloodstream",
                      cfg.get("_font_label"), (100, 100, 130))
