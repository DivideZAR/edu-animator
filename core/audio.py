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


def compose_video_audio(video_path, audio_path, output_path, total_duration=120):
    """Composite video with audio, padding/shortening to match duration."""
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
