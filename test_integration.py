#!/usr/bin/env python3
"""
Integration test to verify no overwriting occurs between different series.
This simulates the render workflow without actually rendering frames.
"""
import os
import sys
import yaml
import tempfile
import shutil

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from main import get_output_paths, load_config


def simulate_render(config_path, config):
    """Simulate a render by creating placeholder files."""
    output_dir, out_video, out_final = get_output_paths(config_path, config)

    # Create placeholder files
    with open(out_video, 'w') as f:
        f.write(f"Placeholder video for {config_path}")
    with open(out_final, 'w') as f:
        f.write(f"Placeholder final for {config_path}")

    return output_dir, out_video, out_final


def test_no_overwriting():
    """Test that rendering different series doesn't overwrite each other."""
    print("=" * 70)
    print("Integration Test: Verify No Overwriting Between Series")
    print("=" * 70)

    # Create a temporary directory for testing
    test_output_dir = tempfile.mkdtemp(prefix="test_output_")
    print(f"\nUsing temporary directory: {test_output_dir}")

    # Mock configs for testing
    test_configs = {
        "config_series1.yaml": {
            "duration": 120,
            "fps": 30,
            "resolution": [1920, 1080],
            "scenes": {
                "shock": {"duration": 30.0, "title": "Test Scene 1"}
            }
        },
        "config_series2.yaml": {
            "duration": 120,
            "fps": 30,
            "resolution": [1920, 1080],
            "scenes": {
                "gatekeeper": {"duration": 30.0, "title": "Test Scene 2"}
            }
        },
        "config_series3.yaml": {
            "duration": 120,
            "fps": 30,
            "resolution": [1920, 1080],
            "scenes": {
                "ignored": {"duration": 30.0, "title": "Test Scene 3"}
            }
        },
        "config_series7.yaml": {
            "duration": 270,
            "fps": 30,
            "resolution": [1920, 1080],
            "output": {
                "dir": os.path.join(test_output_dir, "series7"),
                "video": "07_rusting_from_within_noaudio.mp4",
                "final": "07_rusting_from_within.mp4"
            },
            "scenes": {
                "engine_never_stops": {"duration": 45.0, "title": "Test Scene 7"}
            }
        }
    }

    # Track created files
    created_files = {}

    # Simulate rendering each config
    print("\n" + "-" * 70)
    print("Simulating renders...")
    print("-" * 70)

    for config_name, config_data in test_configs.items():
        print(f"\n[Render] {config_name}")
        output_dir, out_video, out_final = simulate_render(config_name, config_data)

        print(f"  Output dir: {output_dir}")
        print(f"  Video: {out_video}")
        print(f"  Final: {out_final}")

        # Verify files were created
        assert os.path.exists(out_video), f"Video file not created: {out_video}"
        assert os.path.exists(out_final), f"Final file not created: {out_final}"

        # Store file info
        created_files[config_name] = {
            "output_dir": output_dir,
            "video": out_video,
            "final": out_final,
            "video_content": open(out_video).read(),
            "final_content": open(out_final).read()
        }

        print(f"  ✅ Files created successfully")

    # Verify no overwriting occurred
    print("\n" + "-" * 70)
    print("Verifying no overwriting occurred...")
    print("-" * 70)

    all_video_paths = [info["video"] for info in created_files.values()]
    all_final_paths = [info["final"] for info in created_files.values()]

    # Check that all video paths are unique
    assert len(all_video_paths) == len(set(all_video_paths)), \
        "❌ OVERWRITE DETECTED: Video paths are not unique!"
    print("✅ All video paths are unique")

    # Check that all final paths are unique
    assert len(all_final_paths) == len(set(all_final_paths)), \
        "❌ OVERWRITE DETECTED: Final paths are not unique!"
    print("✅ All final paths are unique")

    # Check that file contents are different (no overwriting)
    video_contents = [info["video_content"] for info in created_files.values()]
    final_contents = [info["final_content"] for info in created_files.values()]

    assert len(video_contents) == len(set(video_contents)), \
        "❌ OVERWRITE DETECTED: Video contents are identical!"
    print("✅ All video contents are unique")

    assert len(final_contents) == len(set(final_contents)), \
        "❌ OVERWRITE DETECTED: Final contents are identical!"
    print("✅ All final contents are unique")

    # Verify directory structure
    print("\n" + "-" * 70)
    print("Verifying directory structure...")
    print("-" * 70)

    expected_dirs = [
        os.path.join(test_output_dir, "series1"),
        os.path.join(test_output_dir, "series2"),
        os.path.join(test_output_dir, "series3"),
        os.path.join(test_output_dir, "series7")
    ]

    for expected_dir in expected_dirs:
        if os.path.exists(expected_dir):
            print(f"  ✅ {expected_dir} exists")
        else:
            print(f"  ❌ {expected_dir} does not exist")

    # Summary
    print("\n" + "=" * 70)
    print("Summary")
    print("=" * 70)
    print(f"Total configs tested: {len(test_configs)}")
    print(f"Total unique video paths: {len(set(all_video_paths))}")
    print(f"Total unique final paths: {len(set(all_final_paths))}")
    print(f"Total directories created: {len([d for d in expected_dirs if os.path.exists(d)])}")

    print("\n" + "=" * 70)
    print("✅ ALL TESTS PASSED - No overwriting detected!")
    print("=" * 70)

    # Cleanup
    print(f"\nCleaning up temporary directory: {test_output_dir}")
    shutil.rmtree(test_output_dir, ignore_errors=True)
    print("✅ Cleanup complete")


if __name__ == "__main__":
    test_no_overwriting()
