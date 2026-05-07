# Architecture Comparison: Current vs Proposed

## Current Architecture (Problematic)

```
┌─────────────────────────────────────────────────────────────┐
│                    Current Flow                             │
└─────────────────────────────────────────────────────────────┘

config_series1.yaml ──┐
                      │
config_series2.yaml ──┤
                      ├──► main.py ──► output/animation_noaudio.mp4
config_series3.yaml ──┤              │
                      │              └──► output/final_video.mp4
config_series6.yaml ──┘
                      │
                      ▼
              ❌ OVERWRITE PROBLEM
                      │
                      ▼
         Only last render survives!

Example:
1. Render series1 → output/final_video.mp4 (series1 content)
2. Render series2 → output/final_video.mp4 (series2 content) ❌ series1 lost!
3. Render series3 → output/final_video.mp4 (series3 content) ❌ series1,2 lost!
```

---

## Proposed Architecture (Solution D - Hybrid)

```
┌─────────────────────────────────────────────────────────────┐
│              Proposed Flow (Hybrid Approach)                │
└─────────────────────────────────────────────────────────────┘

config_series1.yaml ──┐
                      │
config_series2.yaml ──┤
                      ├──► main.py ──► get_output_paths()
config_series3.yaml ──┤              │
                      │              ▼
config_series6.yaml ──┘         ┌──────────────┐
                                 │ Strategy 1: │
config_series7.yaml ────────────│ Explicit cfg │
                                 │ (if present)│
                                 └──────────────┘
                                          │
                                          ▼ (fallback)
                                 ┌──────────────┐
                                 │ Strategy 2:  │
                                 │ Auto-detect   │
                                 │ from filename │
                                 └──────────────┘
                                          │
                                          ▼ (fallback)
                                 ┌──────────────┐
                                 │ Strategy 3:  │
                                 │ Default       │
                                 │ behavior     │
                                 └──────────────┘
                                          │
                                          ▼
                    ┌─────────────────────────────────────┐
                    │         Output Paths                 │
                    └─────────────────────────────────────┘
                                          │
          ┌───────────────────────────────┼───────────────────────────────┐
          │                               │                               │
          ▼                               ▼                               ▼
  output/series1/                   output/series2/                   output/series7/
  ├─ 01_invisible_enemy.mp4        ├─ 02_gatekeeper.mp4             ├─ 07_rusting_from_within.mp4
  └─ 01_invisible_enemy_noaudio.mp4└─ 02_gatekeeper_noaudio.mp4     └─ 07_rusting_from_within_noaudio.mp4

          ✅ No overwriting!
          ✅ All renders preserved!
          ✅ Organized by series!
```

---

## Decision Flow Diagram

```
                    ┌─────────────────┐
                    │  Load Config    │
                    └────────┬────────┘
                             │
                             ▼
              ┌──────────────────────────┐
              │ config["output"] exists? │
              └────────────┬─────────────┘
                    │ YES            │ NO
                    ▼                ▼
         ┌──────────────────┐  ┌──────────────────────┐
         │ Use explicit     │  │ "series" in filename?│
         │ output paths     │  └──────────┬───────────┘
         └────────┬─────────┘       │ YES            │ NO
                  │                 ▼                ▼
         ┌──────────────────┐  ┌────────────┐  ┌──────────────┐
         │ Create output dir│  │ Extract    │  │ Use default  │
         │ from config      │  │ series num │  │ "output/"    │
         └────────┬─────────┘  └─────┬──────┘  └──────┬───────┘
                  │                  │                 │
                  └──────────────────┴─────────────────┘
                                     │
                                     ▼
                          ┌──────────────────────┐
                          │ Generate filenames   │
                          │ (config or auto)     │
                          └──────────┬───────────┘
                                     │
                                     ▼
                          ┌──────────────────────┐
                          │ Create dir if needed │
                          └──────────┬───────────┘
                                     │
                                     ▼
                          ┌──────────────────────┐
                          │ Render to unique path│
                          └──────────────────────┘
```

---

## Config File Examples

### Current Config (No Output Section)
```yaml
# config_series1.yaml
duration: 120
fps: 30
resolution: [1920, 1080]

scenes:
  shock:
    duration: 30.0
    title: "The Invisible Root"
    # ...
```

**Behavior:** Auto-detects → `output/series1/01_invisible_enemy.mp4`

---

### Proposed Config (With Output Section)
```yaml
# config_series7.yaml
duration: 270
fps: 30
resolution: [1920, 1080]

# NEW: Explicit output configuration
output:
  dir: "output/series7"
  video: "07_rusting_from_within_noaudio.mp4"
  final: "07_rusting_from_within.mp4"

scenes:
  engine_never_stops:
    duration: 45
    title: "Inflammation: The Idling Engine"
    # ...
```

**Behavior:** Uses explicit → `output/series7/07_rusting_from_within.mp4`

---

## Migration Examples

### Example 1: Existing Config (No Changes)
```bash
# Current workflow
EDU_CONFIG=config_series1.yaml python3 main.py
# Output: output/series1/config_series1.mp4 (auto-detected)

# After fix
EDU_CONFIG=config_series1.yaml python3 main.py
# Output: output/series1/config_series1.mp4 (auto-detected)
# ✅ No overwriting with other series!
```

### Example 2: New Config (With Explicit Output)
```bash
# New workflow
EDU_CONFIG=config_series7.yaml python3 main.py
# Output: output/series7/07_rusting_from_within.mp4 (explicit)
```

### Example 3: Custom Output Directory
```yaml
# config_custom.yaml
output:
  dir: "output/custom_project"
  video: "custom_noaudio.mp4"
  final: "custom.mp4"
```

```bash
EDU_CONFIG=config_custom.yaml python3 main.py
# Output: output/custom_project/custom.mp4
```

---

## Benefits Summary

| Aspect | Current | Proposed |
|--------|---------|----------|
| Overwriting | ❌ Yes | ✅ No |
| Organization | ❌ Mixed | ✅ By series |
| Config Updates | ❌ Required | ✅ Optional |
| Backward Compatible | N/A | ✅ Yes |
| Flexibility | ❌ Low | ✅ High |
| Self-Documenting | ❌ No | ✅ Yes |
| Breaking Changes | N/A | ✅ None |
