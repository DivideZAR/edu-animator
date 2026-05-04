"""
Edu-Animator: Modular educational animation pipeline.
Entry point: renders an animation from config.yaml.
"""
import os, sys, yaml

from core.renderer import Renderer
from core.audio import compose_video_audio


def load_config(path="config.yaml"):
    with open(path) as f:
        return yaml.safe_load(f)


def main():
    config_path = os.environ.get("EDU_CONFIG", "config.yaml")
    config = load_config(config_path)
    print(f"Loaded config: {config_path}", flush=True)

    # Create output directory
    os.makedirs("output", exist_ok=True)

    # Render video (no audio)
    renderer = Renderer(config)
    out_video = config.get("output_video", "output/animation_noaudio.mp4")
    renderer.render_all(out_video)

    # Compose with audio if available
    audio_path = config.get("audio_path", "audio/narration_full.mp3")
    out_final = config.get("output_final", "output/final_video.mp4")
    if os.path.exists(audio_path):
        print("Composing with audio...", flush=True)
        compose_video_audio(
            out_video, audio_path, out_final,
            total_duration=config.get("duration", 120)
        )
    else:
        print(f"No audio at {audio_path}. Video-only output: {out_video}", flush=True)

    print("Done!", flush=True)


if __name__ == "__main__":
    main()
