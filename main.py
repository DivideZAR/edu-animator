"""
Edu-Animator: Modular educational animation pipeline.
Entry point: renders an animation from config.yaml.
"""
import os, sys, yaml, re

from core.renderer import Renderer
from core.audio import compose_video_audio, compose_multi_scene_audio


def load_config(path="config.yaml"):
    with open(path) as f:
        return yaml.safe_load(f)


def get_output_paths(config_path, config):
    """
    Determine output paths with multiple fallback strategies:
    1. Explicit config keys (if present)
    2. Auto-detection from config filename
    3. Default to current behavior
    """
    # Strategy 1: Check for explicit output config
    output_cfg = config.get("output", {})

    if output_cfg.get("dir"):
        output_dir = output_cfg["dir"]
    else:
        # Strategy 2: Auto-detect from filename
        series_name = None
        if "series" in config_path:
            match = re.search(r'series(\d+)', config_path)
            if match:
                series_num = match.group(1)
                series_name = f"series{series_num}"

        if series_name:
            output_dir = os.path.join("output", series_name)
        else:
            # Strategy 3: Default
            output_dir = "output"

    os.makedirs(output_dir, exist_ok=True)

    # Determine video filenames
    if output_cfg.get("video"):
        out_video = os.path.join(output_dir, output_cfg["video"])
    else:
        base_name = os.path.splitext(os.path.basename(config_path))[0]
        out_video = os.path.join(output_dir, f"{base_name}_noaudio.mp4")

    if output_cfg.get("final"):
        out_final = os.path.join(output_dir, output_cfg["final"])
    else:
        base_name = os.path.splitext(os.path.basename(config_path))[0]
        out_final = os.path.join(output_dir, f"{base_name}.mp4")

    return output_dir, out_video, out_final


def main():
    config_path = os.environ.get("EDU_CONFIG", "config.yaml")
    config = load_config(config_path)
    print(f"Loaded config: {config_path}", flush=True)

    # Get output paths with fallback strategies
    output_dir, out_video, out_final = get_output_paths(config_path, config)
    print(f"Output directory: {output_dir}", flush=True)
    print(f"Video output: {out_video}", flush=True)
    print(f"Final output: {out_final}", flush=True)

    # Render video (no audio)
    renderer = Renderer(config)
    renderer.render_all(out_video)

    total_dur = config.get("duration", 120)

    # Check for per-scene audio (list of {path, start} entries)
    scene_audio_cfg = config.get("scene_audio", [])
    if scene_audio_cfg:
        # Per-scene: each audio plays in its own time window, no padding
        scene_audio = [
            (entry["path"], int(entry.get("start_ms", entry.get("start", 0) * 1000)))
            for entry in scene_audio_cfg
            if os.path.exists(entry["path"])
        ]
        if scene_audio:
            print(f"Composing {len(scene_audio)} scene audio segments...", flush=True)
            compose_multi_scene_audio(
                scene_audio, "audio/scene_composite.mp3", total_duration=total_dur
            )
            compose_video_audio(out_video, "audio/scene_composite.mp3", out_final, total_dur)
        else:
            print(f"No scene audio files found. Video-only output: {out_video}", flush=True)
    else:
        # Legacy single-audio mode
        audio_path = config.get("audio_path", "audio/narration_full.mp3")
        if os.path.exists(audio_path):
            print("Composing with audio...", flush=True)
            compose_video_audio(out_video, audio_path, out_final, total_duration=total_dur)
        else:
            print(f"No audio at {audio_path}. Video-only output: {out_video}", flush=True)

    print("Done!", flush=True)


if __name__ == "__main__":
    main()
