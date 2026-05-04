"""
Main renderer — orchestrates frame generation and video encoding.
"""
import os, sys, math, tempfile, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont

from core.scene_base import BaseScene
from scenes.intro import IntroScene
from scenes.bloodstream import BloodstreamScene
from scenes.pancreas import PancreasScene
from scenes.receptor import ReceptorScene
from scenes.glut4 import Glut4Scene
from scenes.mitochondria import MitochondriaScene
from scenes.conclusion import ConclusionScene

# Hose video scenes
from scenes.hose_intro import HoseIntroScene
from scenes.hose_overfill import HoseOverfillScene
from scenes.hose_thumb import HoseThumbScene
from scenes.hose_pipe import HosePipeScene
from scenes.hose_release import HoseReleaseScene


# ─── Scene registry ──────────────────────────────────────────────────────────

SCENE_REGISTRY = {
    # Insulin scenes
    "intro": IntroScene,
    "bloodstream": BloodstreamScene,
    "pancreas": PancreasScene,
    "receptor": ReceptorScene,
    "glut4": Glut4Scene,
    "mitochondria": MitochondriaScene,
    "conclusion": ConclusionScene,
    # Hose scenes
    "hose_intro": HoseIntroScene,
    "hose_overfill": HoseOverfillScene,
    "hose_thumb": HoseThumbScene,
    "hose_pipe": HosePipeScene,
    "hose_release": HoseReleaseScene,
}


def _tuplify(obj):
    """Recursively convert lists to tuples (PIL needs tuples for colors)."""
    if isinstance(obj, list):
        return tuple(_tuplify(v) for v in obj)
    if isinstance(obj, dict):
        return {k: _tuplify(v) for k, v in obj.items()}
    return obj


def load_fonts(config):
    """Load fonts and inject into config as _font_* keys."""
    config = _tuplify(config)  # convert lists to tuples for PIL
    font_path = None
    for p in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ]:
        if os.path.exists(p):
            font_path = p
            break

    cfg_fonts = config.get("fonts", {})
    config["_font_title"] = (
        ImageFont.truetype(font_path, cfg_fonts.get("title", 52))
        if font_path else ImageFont.load_default()
    )
    config["_font_body"] = (
        ImageFont.truetype(font_path, cfg_fonts.get("body", 30))
        if font_path else ImageFont.load_default()
    )
    config["_font_label"] = (
        ImageFont.truetype(font_path, cfg_fonts.get("label", 24))
        if font_path else ImageFont.load_default()
    )
    config["_font_small"] = (
        ImageFont.truetype(font_path, cfg_fonts.get("small", 20))
        if font_path else ImageFont.load_default()
    )
    return config


class Renderer:
    """Orchestrates scene rendering and video encoding."""

    def __init__(self, config):
        self.config = load_fonts(config)
        self.W = config.get("resolution", [1920, 1080])[0]
        self.H = config.get("resolution", [1920, 1080])[1]
        self.fps = config.get("fps", 30)
        self.total_duration = config.get("duration", 120)
        self.num_frames = self.fps * self.total_duration

        # Build scene timeline
        self.scenes = []
        self._build_scenes(config.get("scenes", {}))

    def _build_scenes(self, scene_configs):
        """Build ordered scene list with cumulative start times."""
        cursor = 0.0
        for name, sconfig in scene_configs.items():
            cls = SCENE_REGISTRY.get(name)
            if cls is None:
                continue
            scene = cls()
            scene.start_time = cursor
            scene.end_time = cursor + scene.duration
            self.scenes.append(scene)
            cursor += scene.duration

        # Fill any remaining time with a black slate
        if cursor < self.total_duration:
            remaining = self.total_duration - cursor
            from core.scene_base import BaseScene

            class BlackScene(BaseScene):
                def render(self, draw, t, local_t, config):
                    pass  # just black background

            bs = BlackScene("_black", remaining)
            bs.start_time = cursor
            bs.end_time = self.total_duration
            self.scenes.append(bs)

    def get_scene(self, t):
        """Return (scene, local_t) for time t in seconds."""
        for scene in self.scenes:
            if scene.start_time <= t < scene.end_time:
                local_t = (t - scene.start_time) / scene.duration
                return scene, local_t
        return self.scenes[-1], 1.0

    def render_frame(self, t):
        """Render a single frame at time t (seconds)."""
        img = Image.new("RGB", (self.W, self.H),
                        tuple(self.config.get("color_background", (24, 24, 42))))
        draw = ImageDraw.Draw(img)
        scene, local_t = self.get_scene(t)
        scene.render(draw, t, local_t, self.config)
        return img

    def render_all(self, output_path, temp_dir=None):
        """Render all frames and encode to video."""
        if temp_dir is None:
            temp_dir = tempfile.mkdtemp(prefix="anim_")
            cleanup = True
        else:
            os.makedirs(temp_dir, exist_ok=True)
            cleanup = False

        try:
            # Render frames
            for idx in range(self.num_frames):
                t = idx / self.fps
                img = self.render_frame(t)
                img.save(os.path.join(temp_dir, f"f_{idx:05d}.png"))
                if idx % 60 == 0:
                    pct = idx * 100 // self.num_frames
                    print(f"  {idx}/{self.num_frames} ({pct}%)", file=sys.stderr)

            # Encode video
            print("Encoding video...", file=sys.stderr)
            cmd = [
                "ffmpeg", "-y",
                "-framerate", str(self.fps),
                "-i", os.path.join(temp_dir, "f_%05d.png"),
                "-c:v", "libx264",
                "-preset", "fast",
                "-crf", "18",
                "-pix_fmt", "yuv420p",
                output_path,
            ]
            subprocess.run(cmd, capture_output=True, text=True, check=True)
            size_mb = os.path.getsize(output_path) / 1024 / 1024
            print(f"Video saved: {output_path} ({size_mb:.1f} MB)", file=sys.stderr)
            return output_path

        finally:
            if cleanup:
                shutil.rmtree(temp_dir, ignore_errors=True)
