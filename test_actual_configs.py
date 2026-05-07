#!/usr/bin/env python3
"""
Test with actual config files to verify the fix works in practice.
"""
import os
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from main import get_output_paths, load_config


def test_actual_configs():
    """Test with actual config files."""
    print("=" * 70)
    print("Testing with Actual Config Files")
    print("=" * 70)

    # Test configs that exist
    test_configs = [
        "config.yaml",  # Series 7 (with explicit output)
        "config_series1.yaml",  # Series 1 (auto-detect)
        "config_series2.yaml",  # Series 2 (auto-detect)
    ]

    results = []

    for config_path in test_configs:
        if not os.path.exists(config_path):
            print(f"\n⚠️  Skipping {config_path} (not found)")
            continue

        print(f"\n[Config] {config_path}")
        print("-" * 70)

        try:
            config = load_config(config_path)
            output_dir, out_video, out_final = get_output_paths(config_path, config)

            print(f"  Output dir: {output_dir}")
            print(f"  Video: {out_video}")
            print(f"  Final: {out_final}")

            # Check if directory exists
            if os.path.exists(output_dir):
                print(f"  ✅ Directory exists")
            else:
                print(f"  ⚠️  Directory will be created on render")

            results.append({
                "config": config_path,
                "output_dir": output_dir,
                "video": out_video,
                "final": out_final,
                "success": True
            })

        except Exception as e:
            print(f"  ❌ Error: {e}")
            results.append({
                "config": config_path,
                "error": str(e),
                "success": False
            })

    # Verify no conflicts
    print("\n" + "=" * 70)
    print("Conflict Detection")
    print("=" * 70)

    successful_results = [r for r in results if r["success"]]
    video_paths = [r["video"] for r in successful_results]
    final_paths = [r["final"] for r in successful_results]

    # Check for duplicates
    video_duplicates = [p for p in video_paths if video_paths.count(p) > 1]
    final_duplicates = [p for p in final_paths if final_paths.count(p) > 1]

    if video_duplicates:
        print(f"❌ OVERWRITE RISK: Duplicate video paths: {video_duplicates}")
    else:
        print("✅ No duplicate video paths")

    if final_duplicates:
        print(f"❌ OVERWRITE RISK: Duplicate final paths: {final_duplicates}")
    else:
        print("✅ No duplicate final paths")

    # Summary
    print("\n" + "=" * 70)
    print("Summary")
    print("=" * 70)
    print(f"Total configs tested: {len(results)}")
    print(f"Successful: {len(successful_results)}")
    print(f"Failed: {len(results) - len(successful_results)}")
    print(f"Unique video paths: {len(set(video_paths))}")
    print(f"Unique final paths: {len(set(final_paths))}")

    if len(set(video_paths)) == len(video_paths) and len(set(final_paths)) == len(final_paths):
        print("\n✅ ALL TESTS PASSED - No conflicts detected!")
    else:
        print("\n❌ CONFLICTS DETECTED - Review output paths above")


if __name__ == "__main__":
    test_actual_configs()
