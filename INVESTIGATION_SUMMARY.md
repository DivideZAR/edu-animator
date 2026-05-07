# Investigation Summary & Recommendations

## Problem Identified

**Root Cause:** The `main.py` script uses hardcoded default output paths that are shared across all config files:
- `output/animation_noaudio.mp4`
- `output/final_video.mp4`

When you render different series (1, 2, 3, etc.), each render overwrites the previous one's output files.

**Current Workaround:** Manually copy `output/final_video.mp4` to `output/seriesN/` after each render.

---

## Solution Options Evaluated

### Option A: Config-Based Output Paths
- Add explicit `output_dir`, `output_video`, `output_final` keys to each config
- **Pros:** Explicit, clear, follows existing pattern
- **Cons:** Requires updating all 6 existing config files

### Option B: Series-Based Auto-Detection
- Auto-detect series from config filename (e.g., `config_series7.yaml` → `output/series7/`)
- **Pros:** Automatic, works immediately with existing configs
- **Cons:** Less explicit, relies on filename convention

### Option C: Environment Variable Override
- Use `EDU_OUTPUT_DIR` env var to specify output directory
- **Pros:** Flexible, no config changes needed
- **Cons:** Manual, easy to forget, not self-documenting

### Option D: Hybrid Approach ⭐ **RECOMMENDED**
- Support explicit config keys with auto-detection fallback
- **Pros:** Best of both worlds, backward compatible, flexible
- **Cons:** Slightly more complex implementation

---

## Recommended Solution: Option D (Hybrid)

### Why This Approach?

1. **Backward Compatible:** Existing configs work immediately without changes
2. **Flexible:** Can override with explicit config when needed
3. **Self-Documenting:** Explicit when it matters for production
4. **Future-Proof:** Supports both automatic and manual patterns
5. **No Breaking Changes:** Safe to deploy without migration

### Implementation Strategy

#### Phase 1: Core Implementation (Priority)
1. Add `get_output_paths()` function to `main.py`
2. Implement 3-strategy fallback system:
   - Strategy 1: Check for explicit `output` config section
   - Strategy 2: Auto-detect from config filename
   - Strategy 3: Default to current behavior
3. Update `main()` to use new function
4. Test with existing configs (series 1-6)

#### Phase 2: Documentation & Migration (Optional)
1. Update skill documentation with new config keys
2. Add explicit output sections to new configs (series 7+)
3. Create migration guide for existing configs
4. Update AGENTS.md workflow

---

## Proposed Code Changes

### main.py - New Function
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
```

### main.py - Updated main()
```python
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

---

## Config File Examples

### Existing Config (No Changes Required)
```yaml
# config_series1.yaml
duration: 120
fps: 30
resolution: [1920, 1080]

scenes:
  shock:
    duration: 30.0
    title: "The Invisible Root"
```

**Result:** Auto-detects → `output/series1/config_series1.mp4`

### New Config (With Explicit Output)
```yaml
# config_series7.yaml
duration: 270
fps: 30
resolution: [1920, 1080]

# NEW: Optional output configuration
output:
  dir: "output/series7"
  video: "07_rusting_from_within_noaudio.mp4"
  final: "07_rusting_from_within.mp4"

scenes:
  engine_never_stops:
    duration: 45
    title: "Inflammation: The Idling Engine"
```

**Result:** Uses explicit → `output/series7/07_rusting_from_within.mp4`

---

## Testing Plan

### Unit Tests
- [ ] Test with config that has explicit output keys
- [ ] Test with config that has no output keys (auto-detection)
- [ ] Test with config.yaml (default behavior)
- [ ] Test with EDU_CONFIG env var

### Integration Tests
- [ ] Render series1 → verify output in `output/series1/`
- [ ] Render series2 → verify output in `output/series2/`
- [ ] Render series3 → verify no overwriting of series1/2
- [ ] Render series7 with explicit config → verify custom paths

### Regression Tests
- [ ] Verify existing workflow still works
- [ ] Verify audio composition still works
- [ ] Verify frame rendering still works

---

## Migration Path

### For Existing Configs (Series 1-6)
**Option 1: Do nothing (recommended)**
- Auto-detection works immediately
- No config updates needed
- Output: `output/series1/config_series1.mp4`

**Option 2: Add explicit output (optional)**
- Update each config with output section
- More control over filenames
- Output: `output/series1/01_invisible_enemy.mp4`

### For New Configs (Series 7+)
**Recommended: Add explicit output**
```yaml
output:
  dir: "output/series7"
  video: "07_rusting_from_within_noaudio.mp4"
  final: "07_rusting_from_within.mp4"
```

---

## Benefits

| Benefit | Impact |
|---------|--------|
| ✅ No overwriting | Critical - preserves all renders |
| ✅ Organized output | High - easy to find files |
| ✅ Backward compatible | High - no breaking changes |
| ✅ Flexible | Medium - supports both patterns |
| ✅ Self-documenting | Medium - clear when explicit |
| ✅ Future-proof | High - scales to new series |

---

## Next Steps

1. **Review this plan** - Confirm approach and priorities
2. **Implement Phase 1** - Core functionality
3. **Test thoroughly** - Verify no regressions
4. **Update documentation** - Skill and AGENTS.md
5. **Migrate configs** - Optional, for new series

---

## Questions for You

1. **Approach:** Do you agree with Option D (Hybrid) as the recommended solution?

2. **Priority:** Should we implement Phase 1 only (core functionality) or both phases (core + documentation)?

3. **Migration:** Should we add explicit output sections to existing configs (series 1-6) or rely on auto-detection?

4. **Testing:** Do you want me to implement this now and test it, or would you prefer to review the code first?

5. **Naming:** Do you prefer the auto-detected filenames (`config_series1.mp4`) or custom names (`01_invisible_enemy.mp4`)?

---

## Files Created

1. `TODO.md` - Investigation plan and implementation steps
2. `OUTPUT_SYSTEM_BRAINSTORM.md` - Detailed solution options with code examples
3. `ARCHITECTURE_COMPARISON.md` - Visual diagrams and flow charts
4. `INVESTIGATION_SUMMARY.md` - This file - recommendations and next steps

Ready to proceed when you give the go-ahead! 🚀
