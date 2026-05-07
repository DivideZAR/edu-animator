# TODO: Config and Output System Investigation

## Problem Statement
Processing one scene/series overwrites the previous one because:
- `main.py` always writes to `output/animation_noaudio.mp4` and `output/final_video.mp4`
- Multiple config files exist (config_series1.yaml, config_series6_backup.yaml, etc.) but all use the same output paths
- Current workaround: manually copy final video to series-specific directory after each render

## Investigation Plan

### Phase 1: Understand Current Architecture
- [ ] Analyze how config files are structured and loaded
- [ ] Map out the output file flow from config → render → final video
- [ ] Identify all hardcoded output paths in the codebase
- [ ] Review existing series directories and their naming conventions

### Phase 2: Brainstorm Solutions

#### Option A: Config-Based Output Paths
- Add `output_video` and `output_final` keys to each config file
- Pros: Simple, explicit, follows existing config pattern
- Cons: Requires updating all existing config files

#### Option B: Series-Based Output Directory
- Auto-detect series from config filename (e.g., config_series7.yaml → output/series7/)
- Pros: Automatic, no manual config updates needed
- Cons: Requires filename parsing logic, less explicit

#### Option C: Environment Variable Override
- Use `EDU_OUTPUT_DIR` env var to specify output directory
- Pros: Flexible, works with existing EDU_CONFIG pattern
- Cons: Requires setting env var for each render, more manual

#### Option D: Hybrid Approach (Recommended)
- Support config-based output paths with fallback to series-based detection
- Add `output_dir` key to config (optional)
- If missing, auto-detect from config filename or use default
- Pros: Best of both worlds, backward compatible, flexible
- Cons: More complex implementation

### Phase 3: Design the Solution

#### Proposed Changes:
1. **Update config.yaml structure:**
   - Add optional `output_dir` key (e.g., `output/series7/`)
   - Add optional `output_video` key (e.g., `07_rusting_from_within_noaudio.mp4`)
   - Add optional `output_final` key (e.g., `07_rusting_from_within.mp4`)

2. **Update main.py:**
   - Read output paths from config with sensible defaults
   - Auto-create output directory if it doesn't exist
   - Maintain backward compatibility (if keys missing, use current behavior)

3. **Update renderer.py:**
   - Accept output_path parameter (already exists, no change needed)

4. **Update skill documentation:**
   - Document new config keys
   - Update workflow to include output path configuration
   - Add migration guide for existing configs

### Phase 4: Implementation Steps
- [ ] Update main.py to read output paths from config
- [ ] Add auto-detection logic for series-based output
- [ ] Update all existing config files with output paths
- [ ] Test with existing series (1-6)
- [ ] Test with new series (7)
- [ ] Update skill documentation
- [ ] Create migration script for existing configs

### Phase 5: Testing & Validation
- [ ] Test rendering series1 with new config
- [ ] Test rendering series2 with new config
- [ ] Verify no overwriting occurs
- [ ] Test backward compatibility (config without output keys)
- [ ] Test auto-detection fallback

## Questions for User
1. Do you prefer explicit config keys (Option A) or auto-detection (Option B)?
2. Should we maintain backward compatibility with existing configs?
3. What naming convention do you prefer for output files?
4. Should we create a migration script for existing configs?

## Next Steps
- Get user approval on approach
- Implement chosen solution
- Test thoroughly
- Update documentation
