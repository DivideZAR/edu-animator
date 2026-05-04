# Edu-Animator: Modular Educational Animation Pipeline

A modular Python framework for creating educational biology/medicine animations with PIL + ffmpeg. Generates YouTube-ready MP4 videos with synchronized narration.

## Workflow: Creating a New Video

### Step 1 — Describe your idea
Tell me (or paste to Gemini/GPT) what you want: topic, timing, key visual moments.

### Step 2 — Generate scene code via external LLM (optional, saves tokens)
Copy `DEVELOPER_PROMPT.md` to Gemini 3.1 Pro Thinking, GPT-5.4, or any capable LLM.
Paste your video description after the prompt. They'll generate:
- `config.yaml` entries (timing, colors, text)
- Scene `.py` files (one per visual segment)

### Step 3 — Drop files into the repo
Save the generated files into `scenes/` and update `config.yaml`.

### Step 4 — Register new scenes
Open `core/renderer.py` and add your scenes to the `SCENE_REGISTRY` dict.

### Step 5 — Generate TTS narration
Ask me: "Generate narration audio for [title]" — I'll use the text_to_speech tool to create the TTS files and concatenate them into `audio/narration_full.mp3`.

### Step 6 — Render
```bash
python main.py
```

Final video lands at `output/final_video.mp4`.

## Quick Start

```bash
pip install pillow pyyaml
sudo apt install ffmpeg
python main.py
```

## Project Structure

```
edu-animator/
├── main.py                 # Entry point
├── config.yaml             # Video settings (durations, colors, text)
├── DEVELOPER_PROMPT.md     # Copy-paste to GPT/Gemini for scene generation
├── core/
│   ├── drawer.py           # Reusable drawing utilities (molecules, shapes, arrows)
│   ├── scene_base.py       # BaseScene class — all scenes extend this
│   ├── renderer.py         # Frame generation + video encoding
│   └── audio.py            # TTS concatenation + audio-video composition
├── scenes/                 # One Python file per scene
│   ├── intro.py            # Existing insulin animation scenes (reference)
│   ├── bloodstream.py
│   ├── pancreas.py
│   ├── receptor.py
│   ├── glut4.py
│   ├── mitochondria.py
│   └── conclusion.py
├── audio/                  # Place narration audio files here
└── output/                 # Generated videos
```

## Token Economy

| Step | Where | Tokens |
|------|-------|--------|
| Topic → scene code | Gemini/GPT (your paid plan) | ~25,000 |
| Scene registration + TTS | Me (Hermes) | ~2,000 |
| Render | Your local GPU | $0 |

## Dependencies

- Python 3.8+
- Pillow
- PyYAML
- ffmpeg
