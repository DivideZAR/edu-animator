# AGENTS.md - Edu-Animator

## Overview
Modular educational animation framework for molecular biology videos, built with PIL + ffmpeg.

## Workflow
1. Edit `config.yaml` to change durations, colors, scene text
2. Create/modify scene files in `scenes/` (each extends BaseScene)
3. Generate narration audio and place in `audio/` as `narration_full.mp3`
4. Run `python main.py` to render

## Adding a New Scene
1. `scenes/new_topic.py` — subclass BaseScene, implement `render(draw, t, local_t, config)`
2. `core/renderer.py` — import and add to `SCENE_REGISTRY`
3. `config.yaml` — add scene entry with duration and text content

## Key Components
- **core/drawer.py** — reusable molecule/cell drawing functions
- **core/renderer.py** — frame generator, video encoder
- **core/audio.py** — TTS concat + audio-video composition

## Dependencies
- Pillow, PyYAML, ffmpeg
