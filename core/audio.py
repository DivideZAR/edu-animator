"""
Audio pipeline — TTS generation, concat, padding.
Supports text-to-speech via hermes text_to_speech tool, with manual
audio file concatenation for final output.
"""
import os, subprocess


def concat_audio(audio_files, output_path, sample_rate=44100):
    """Concatenate WAV files into a single MP3.

    Args:
        audio_files: list of (path, duration_s) tuples or just paths
        output_path: path for output MP3
    """
    # Convert to raw PCM, concatenate, re-encode
    raw_parts = []
    for af in audio_files:
        if isinstance(af, (list, tuple)):
            af_path, _ = af
        else:
            af_path = af
        raw = af_path.rsplit(".", 1)[0] + ".raw"
        subprocess.run([
            "ffmpeg", "-y", "-i", af_path,
            "-f", "s16le", "-acodec", "pcm_s16le",
            "-ar", str(sample_rate), "-ac", "1",
            raw
        ], capture_output=True, check=True)
        raw_parts.append(raw)

    # Concatenate raw
    concat_raw = os.path.join(os.path.dirname(output_path) or ".", "_concat_raw.tmp")
    with open(concat_raw, "wb") as out:
        for rp in raw_parts:
            with open(rp, "rb") as f:
                out.write(f.read())

    # Encode to MP3
    subprocess.run([
        "ffmpeg", "-y",
        "-f", "s16le", "-ar", str(sample_rate), "-ac", "1",
        "-i", concat_raw,
        "-c:a", "libmp3lame", "-b:a", "128k",
        output_path
    ], capture_output=True, check=True)

    # Cleanup raw files
    for rp in raw_parts:
        try:
            os.remove(rp)
        except OSError:
            pass
    try:
        os.remove(concat_raw)
    except OSError:
        pass

    # Verify output
    result = subprocess.run([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration", "-of", "csv=p=0", output_path
    ], capture_output=True, text=True)
    if result.returncode == 0 and result.stdout.strip():
        dur = float(result.stdout.strip())
        print(f"  Audio duration: {dur:.2f}s", flush=True)
    return output_path


def compose_multi_scene_audio(scene_audio, output_path, total_duration=120):
    """Composite multiple audio segments into their respective scene time windows.

    Args:
        scene_audio: list of (wav_path, start_ms) tuples.
                     audio plays at start_ms and continues naturally.
                     no padding, no trailing silence.
        output_path: output MP3 path
        total_duration: video length (used for trim)
    """
    if not scene_audio:
        return

    # Build filter_complex for adelay + amix
    # Each audio track delayed to its start position, then mixed
    inputs = []
    filter_parts = []
    for i, (wav_path, start_ms) in enumerate(scene_audio):
        inputs.extend(["-i", wav_path])
        # adelay expects milliseconds (with '|ms' suffix) or just ms
        delay_ms = int(start_ms)
        filter_parts.append(f"[{i}:a]adelay={delay_ms}|{delay_ms}[d{i}]")

    filter_str = ";".join(filter_parts) + ";" + \
                 "".join(f"[d{i}]" for i in range(len(scene_audio))) + \
                 f"amix=inputs={len(scene_audio)}:duration=longest:normalize=0[outa]"

    concat_raw = os.path.join(os.path.dirname(output_path) or ".", "_multiscene_raw.tmp")
    cmd = [
        "ffmpeg", "-y",
        *inputs,
        "-filter_complex", filter_str,
        "-map", "[outa]",
        "-t", str(total_duration),
        "-c:a", "libmp3lame", "-b:a", "192k",
        output_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"FFmpeg error: {result.stderr[-500:]}", flush=True)
    else:
        dur_result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", output_path],
            capture_output=True, text=True
        )
        dur = float(dur_result.stdout.strip()) if dur_result.stdout.strip() else 0
        print(f"  Multi-scene audio: {dur:.2f}s (no padding)", flush=True)
    return output_path


def compose_video_audio(video_path, audio_path, output_path, total_duration=120):
    """Composite video with a single audio track, padding to total_duration."""
    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-i", audio_path,
        "-filter_complex",
        f"[1:a]apad=whole_dur={total_duration}[outa]",
        "-map", "0:v",
        "-map", "[outa]",
        "-c:v", "copy",
        "-c:a", "aac",
        "-shortest",
        output_path,
    ]
    subprocess.run(cmd, capture_output=True, text=True, check=True)
    size_mb = os.path.getsize(output_path) / 1024 / 1024
    print(f"Final video: {output_path} ({size_mb:.1f} MB)", flush=True)
    return output_path
