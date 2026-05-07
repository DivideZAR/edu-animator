# Quick Reference: Config & Output System Fix

## The Problem
```python
# Current behavior - all configs write to same files
config_series1.yaml → output/final_video.mp4  ❌
config_series2.yaml → output/final_video.mp4  ❌ (overwrites series1)
config_series3.yaml → output/final_video.mp4  ❌ (overwrites series1,2)
```

## The Solution
```python
# Proposed behavior - each config writes to unique files
config_series1.yaml → output/series1/config_series1.mp4  ✅
config_series2.yaml → output/series2/config_series2.mp4  ✅
config_series3.yaml → output/series3/config_series3.mp4  ✅
```

## Implementation

### Add to main.py
```python
def get_output_paths(config_path, config):
    """Determine output paths with fallback strategies."""
    output_cfg = config.get("output", {})

    # Strategy 1: Explicit config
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

    # Generate filenames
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
```

### Update main() function
```python
def main():
    config_path = os.environ.get("EDU_CONFIG", "config.yaml")
    config = load_config(config_path)

    # NEW: Get output paths
    output_dir, out_video, out_final = get_output_paths(config_path, config)

    print(f"Output directory: {output_dir}", flush=True)
    print(f"Video output: {out_video}", flush=True)
    print(f"Final output: {out_final}", flush=True)

    # Rest remains the same...
    renderer = Renderer(config)
    renderer.render_all(out_video)

    total_dur = config.get("duration", 120)
    # ... audio composition ...
```

## Config Examples

### Existing Config (No Changes)
```yaml
# config_series1.yaml
duration: 120
fps: 30
scenes:
  shock:
    duration: 30.0
    title: "The Invisible Root"
```
**Result:** `output/series1/config_series1.mp4` (auto-detected)

### New Config (With Output Section)
```yaml
# config_series7.yaml
duration: 270
fps: 30

output:
  dir: "output/series7"
  video: "07_rusting_from_within_noaudio.mp4"
  final: "07_rusting_from_within.mp4"

scenes:
  engine_never_stops:
    duration: 45
    title: "Inflammation: The Idling Engine"
```
**Result:** `output/series7/07_rusting_from_within.mp4` (explicit)

## Usage Examples

### Existing Workflow (No Changes)
```bash
cd /home/divide/edu-animator
python3 main.py
# Output: output/series7/config_series7.mp4
```

### With Specific Config
```bash
EDU_CONFIG=config_series1.yaml python3 main.py
# Output: output/series1/config_series1.mp4
```

### With Custom Output
```bash
EDU_CONFIG=config_custom.yaml python3 main.py
# Output: output/custom/config_custom.mp4
```

## Benefits

✅ **No overwriting** - Each render goes to unique path
✅ **Backward compatible** - Existing configs work immediately
✅ **Organized** - Files grouped by series
✅ **Flexible** - Can override with explicit config
✅ **No breaking changes** - Safe to deploy

## Testing Checklist

- [ ] Test series1 auto-detection
- [ ] Test series2 auto-detection
- [ ] Test series7 with explicit config
- [ ] Test default config.yaml behavior
- [ ] Verify no overwriting between series
- [ ] Verify output directories created automatically

## Files to Modify

1. `main.py` - Add `get_output_paths()` function, update `main()`
2. `config_series7.yaml` - Add `output` section (optional)
3. `edu-animator` skill - Update documentation (optional)

## Migration

### For Existing Configs (Series 1-6)
**No changes required** - Auto-detection works immediately

### For New Configs (Series 7+)
**Recommended:** Add explicit `output` section for custom filenames

## Decision Matrix

| Approach | Config Changes | Auto-Detect | Explicit | Recommended |
|----------|----------------|-------------|----------|-------------|
| A (Config only) | Required | ❌ | ✅ | No |
| B (Auto only) | None | ✅ | ❌ | No |
| C (Env var) | None | ❌ | ✅ | No |
| D (Hybrid) | Optional | ✅ | ✅ | **Yes** ⭐ |

## Quick Commands

```bash
# Test the fix
cd /home/divide/edu-animator
python3 main.py

# Test with different config
EDU_CONFIG=config_series1.yaml python3 main.py

# Verify outputs
ls -la output/series1/
ls -la output/series2/
ls -la output/series7/
```

## Common Issues & Solutions

### Issue: Output directory not created
**Solution:** The fix includes `os.makedirs(output_dir, exist_ok=True)`

### Issue: Filename conflicts
**Solution:** Use explicit `output` section in config to customize names

### Issue: Want to use old behavior
**Solution:** Don't add `output` section to config, uses default `output/`

## Next Steps

1. Review this plan
2. Implement the code changes
3. Test with existing configs
4. Update documentation
5. Deploy to production
