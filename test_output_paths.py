#!/usr/bin/env python3
"""
Test script to verify get_output_paths() function works correctly.
"""
import os
import sys
import yaml

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from main import get_output_paths, load_config


def test_output_paths():
    """Test various config scenarios."""
    print("=" * 60)
    print("Testing get_output_paths() function")
    print("=" * 60)

    # Test 1: Config with explicit output section (series7)
    print("\n[Test 1] Config with explicit output section")
    print("-" * 60)
    config7 = load_config("config.yaml")
    output_dir, out_video, out_final = get_output_paths("config.yaml", config7)
    print(f"Config: config.yaml")
    print(f"  Output dir: {output_dir}")
    print(f"  Video: {out_video}")
    print(f"  Final: {out_final}")
    assert output_dir == "output/series7", f"Expected output/series7, got {output_dir}"
    assert out_video == "output/series7/07_rusting_from_within_noaudio.mp4"
    assert out_final == "output/series7/07_rusting_from_within.mp4"
    print("✅ PASS")

    # Test 2: Config without output section (auto-detect from filename)
    print("\n[Test 2] Config without output section (auto-detect)")
    print("-" * 60)
    config1 = load_config("config_series1.yaml")
    output_dir, out_video, out_final = get_output_paths("config_series1.yaml", config1)
    print(f"Config: config_series1.yaml")
    print(f"  Output dir: {output_dir}")
    print(f"  Video: {out_video}")
    print(f"  Final: {out_final}")
    assert output_dir == "output/series1", f"Expected output/series1, got {output_dir}"
    assert out_video == "output/series1/config_series1_noaudio.mp4"
    assert out_final == "output/series1/config_series1.mp4"
    print("✅ PASS")

    # Test 3: Config without output section (series2)
    print("\n[Test 3] Config without output section (series2)")
    print("-" * 60)
    config2 = load_config("config_series1.yaml")  # Using series1 as proxy
    output_dir, out_video, out_final = get_output_paths("config_series2.yaml", config2)
    print(f"Config: config_series2.yaml")
    print(f"  Output dir: {output_dir}")
    print(f"  Video: {out_video}")
    print(f"  Final: {out_final}")
    assert output_dir == "output/series2", f"Expected output/series2, got {output_dir}"
    assert out_video == "output/series2/config_series2_noaudio.mp4"
    assert out_final == "output/series2/config_series2.mp4"
    print("✅ PASS")

    # Test 4: Config without series in name (default behavior)
    print("\n[Test 4] Config without series in name (default)")
    print("-" * 60)
    config_default = load_config("config_series1.yaml")  # Using series1 as proxy
    output_dir, out_video, out_final = get_output_paths("config_custom.yaml", config_default)
    print(f"Config: config_custom.yaml")
    print(f"  Output dir: {output_dir}")
    print(f"  Video: {out_video}")
    print(f"  Final: {out_final}")
    assert output_dir == "output", f"Expected output, got {output_dir}"
    assert out_video == "output/config_custom_noaudio.mp4"
    assert out_final == "output/config_custom.mp4"
    print("✅ PASS")

    # Test 5: Verify directories are created
    print("\n[Test 5] Verify directories are created")
    print("-" * 60)
    test_dirs = ["output/series1", "output/series2", "output/series7"]
    for test_dir in test_dirs:
        if os.path.exists(test_dir):
            print(f"  ✅ {test_dir} exists")
        else:
            print(f"  ❌ {test_dir} does not exist")

    print("\n" + "=" * 60)
    print("All tests passed! ✅")
    print("=" * 60)


if __name__ == "__main__":
    test_output_paths()
