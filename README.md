# Edu-Animator: Modular Educational Animation Pipeline

A modular Python framework for creating educational animations with molecular-level biology illustrations. Generates YouTube-ready MP4 videos with synchronized narration.

## Quick Start

```bash
# Install dependencies
pip install pillow pyyaml

# Ensure ffmpeg is installed
sudo apt install ffmpeg

# Place narration audio at audio/narration_full.mp3
# Then run:
python main.py

# Or render the insulin animation directly:
python main.py
```

## Project Structure

```
edu-animator/
├── main.py                 # Entry point
├── config.yaml             # Video settings (durations, colors, text)
├── core/
│   ├── drawer.py           # Reusable drawing utilities (molecules, etc.)
│   ├── scene_base.py       # BaseScene class
│   ├── renderer.py         # Frame generation + video encoding
│   └── audio.py            # Audio concatenation + composition
├── scenes/
│   ├── intro.py            # Title card
│   ├── bloodstream.py      # Rising blood glucose after a meal
│   ├── pancreas.py         # Pancreas releasing insulin
│   ├── receptor.py         # Insulin binding + signal cascade
│   ├── glut4.py            # GLUT4 translocation + glucose entry
│   ├── mitochondria.py     # Cellular respiration + ATP
│   └── conclusion.py       # Type 2 Diabetes summary
├── audio/                  # Place narration files here
└── output/                 # Generated videos
```

## Creating a New Scene

1. Create a new file in `scenes/` that extends `BaseScene`
2. Implement the `render(draw, t, local_t, config)` method
3. Add your scene to `SCENE_REGISTRY` in `core/renderer.py`
4. Add timing + text content in `config.yaml`

## Dependencies

- Python 3.8+
- Pillow
- PyYAML
- ffmpeg (for video encoding)
