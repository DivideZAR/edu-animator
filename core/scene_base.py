"""
Base scene class for educational animations.

Each scene is a self-contained module that renders part of the animation.
Scenes receive timing info and a PIL ImageDraw surface, and draw onto it.
"""
from PIL import ImageDraw


class BaseScene:
    """Base class for all animation scenes.

    Subclasses must implement:
        render(draw, t, local_t, config)  — draw onto the PIL ImageDraw

    Where:
        draw     = ImageDraw object for the current frame
        t        = global time in seconds
        local_t  = normalized time within this scene (0.0 → 1.0)
        config   = dict from config.yaml
    """

    def __init__(self, name, duration):
        self.name = name
        self.duration = duration  # seconds

    def render(self, draw, t, local_t, config):
        """Render this scene onto `draw`. Override in subclass."""
        raise NotImplementedError

    def lerp(self, a, b, t):
        """Linear interpolation helper."""
        return a + (b - a) * t

    def clamp(self, v, lo=0.0, hi=1.0):
        """Clamp value to range."""
        return max(lo, min(hi, v))

    def smoothstep(self, t):
        """Smooth Hermite interpolation."""
        return t * t * (3 - 2 * t)

    @property
    def W(self):
        return 1920

    @property
    def H(self):
        return 1080
