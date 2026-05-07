# Config & Output System - Brainstorming & Solutions

## Current Problem
```python
# main.py - Lines 26-27
out_video = config.get("output_video", "output/animation_noaudio.mp4")
renderer.render_all(out_video)

# main.py - Lines 29-30
out_final = config.get("output_final", "output/final_video.mp4")
```

**Issue:** All configs use the same default output paths, causing overwrites.

---

## Solution Options

### Option A: Config-Based Output Paths (Explicit)

**Changes to config.yaml:**
```yaml
# config_series7.yaml
duration: 270
fps: 30
resolution: [1920, 1080]

# NEW: Output configuration
output_dir: "output/series7"
output_video: "07_rusting_from_within_noaudio.mp4"
output_final: "07_rusting_from_within.mp4"

scenes:
  engine_never_stops:
    duration: 45
    # ...
```

**Changes to main.py:**
```python
def main():
    config_path = os.environ.get("EDU_CONFIG", "config.yaml")
    config = load_config(config_path)

    # NEW: Read output paths from config
    output_dir = config.get("output_dir", "output")
    os.makedirs(output_dir, exist_ok=True)

    out_video = config.get("output_video",
        os.path.join(output_dir, "animation_noaudio.mp4"))
    out_final = config.get("output_final",
        os.path.join(output_dir, "final_video.mp4"))

    # Rest of the code remains the same...
```

**Pros:**
- Explicit and clear
- Follows existing config pattern
- Easy to understand and maintain
- Full control over output paths

**Cons:**
- Requires updating all existing config files
- More verbose config files
- Manual configuration required

---

### Option B: Series-Based Auto-Detection

**Changes to main.py:**
```python
def main():
    config_path = os.environ.get("EDU_CONFIG", "config.yaml")

    # NEW: Auto-detect series from config filename
    series_name = None
    if "series" in config_path:
        # Extract series number: config_series7.yaml → series7
        import re
        match = re.search(r'series(\d+)', config_path)
        if match:
            series_num = match.group(1)
            series_name = f"series{series_num}"

    # NEW: Determine output directory
    if series_name:
        output_dir = os.path.join("output", series_name)
    else:
        output_dir = "output"

    os.makedirs(output_dir, exist_ok=True)

    # NEW: Generate output filenames
    base_name = os.path.splitext(os.path.basename(config_path))[0]
    out_video = os.path.join(output_dir, f"{base_name}_noaudio.mp4")
    out_final = os.path.join(output_dir, f"{base_name}.mp4")

    config = load_config(config_path)
    # Rest of the code...
```

**Pros:**
- Automatic, no manual config updates needed
- Works with existing config files immediately
- Consistent naming convention
- Less config boilerplate

**Cons:**
- Less explicit (magic based on filename)
- Harder to customize output paths
- Requires filename parsing logic
- Breaks if config naming convention changes

---

### Option C: Environment Variable Override

**Usage:**
```bash
# Render series7
EDU_CONFIG=config_series7.yaml EDU_OUTPUT_DIR=output/series7 python3 main.py

# Render series1
EDU_CONFIG=config_series1.yaml EDU_OUTPUT_DIR=output/series1 python3 main.py
```

**Changes to main.py:**
```python
def main():
    config_path = os.environ.get("EDU_CONFIG", "config.yaml")
    config = load_config(config_path)

    # NEW: Read output directory from env var
    output_dir = os.environ.get("EDU_OUTPUT_DIR", "output")
    os.makedirs(output_dir, exist_ok=True)

    out_video = config.get("output_video",
        os.path.join(output_dir, "animation_noaudio.mp4"))
    out_final = config.get("output_final",
        os.path.join(output_dir, "final_video.mp4"))

    # Rest of the code...
```

**Pros:**
- Flexible, works with existing EDU_CONFIG pattern
- No config file changes needed
- Easy to override for special cases
- Simple implementation

**Cons:**
- Requires setting env var for each render
- More manual process
- Easy to forget and cause overwrites
- Not self-documenting in config

---

### Option D: Hybrid Approach (Recommended)

**Combines A + B with fallback:**

**Changes to config.yaml (optional but recommended):**
```yaml
# config_series7.yaml
duration: 270
fps: 30
resolution: [1920, 1080]

# NEW: Optional output configuration
# If omitted, auto-detected from filename
output:
  dir: "output/series7"
  video: "07_rusting_from_within_noaudio.mp4"
  final: "07_rusting_from_within.mp4"

scenes:
  engine_never_stops:
    duration: 45
    # ...
```

**Changes to main.py:**
```python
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
            import re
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

    # NEW: Get output paths with fallback
    output_dir, out_video, out_final = get_output_paths(config_path, config)

    print(f"Output directory: {output_dir}", flush=True)
    print(f"Video output: {out_video}", flush=True)
    print(f"Final output: {out_final}", flush=True)

    # Rest of the code remains the same...
    renderer = Renderer(config)
    renderer.render_all(out_video)

    total_dur = config.get("duration", 120)

    # Audio composition...
    compose_video_audio(out_video, "audio/scene_composite.mp3", out_final, total_dur)
```

**Pros:**
- Best of both worlds: explicit when needed, automatic when not
- Backward compatible with existing configs
- Flexible for special cases
- Self-documenting when explicit
- No breaking changes

**Cons:**
- More complex implementation
- Slightly more code to maintain
- Multiple strategies to understand

---

## Migration Strategy

### For Existing Configs (Series 1-6)

**Option 1: Add explicit output keys (recommended for production)**
```bash
# Update each config file
for i in 1 2 3 4 5 6; do
  config_file="config_series${i}.yaml"
  # Add output section to config
  # ...
done
```

**Option 2: Rely on auto-detection (no changes needed)**
- Existing configs will work immediately
- Auto-detection creates `output/series1/`, `output/series2/`, etc.
- No manual updates required

### For New Configs (Series 7+)

**Recommended: Add explicit output keys**
```yaml
output:
  dir: "output/series7"
  video: "07_rusting_from_within_noaudio.mp4"
  final: "07_rusting_from_within.mp4"
```

---

## Testing Checklist

- [ ] Test with config that has explicit output keys
- [ ] Test with config that has no output keys (auto-detection)
- [ ] Test with config.yaml (default behavior)
- [ ] Test with EDU_CONFIG env var pointing to different configs
- [ ] Verify output directories are created automatically
- [ ] Verify no overwriting between different series
- [ ] Test backward compatibility with existing workflow

---

## Recommendation

**Go with Option D (Hybrid Approach)** because:
1. Backward compatible - existing configs work immediately
2. Flexible - can override when needed
3. Self-documenting - explicit when it matters
4. Future-proof - supports both patterns
5. No breaking changes - safe to deploy

**Implementation priority:**
1. Implement auto-detection first (works with existing configs)
2. Add explicit config support (for new configs)
3. Update documentation
4. Migrate existing configs to explicit (optional but recommended)
