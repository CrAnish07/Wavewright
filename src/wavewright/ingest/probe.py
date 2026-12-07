"""FFprobe command construction and parsing."""

import json
import subprocess
from pathlib import Path


def ffprobe_gen_json_metadata(path: Path) -> list[str]:
    return [
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-show_entries",
        "stream=index,codec_type,codec_name,codec_long_name,profile,sample_fmt,sample_rate,channels,channel_layout,bits_per_raw_sample,bit_rate,duration:stream_disposition=default,dub,original,comment,lyrics,karaoke,forced,hearing_impaired,visual_impaired,clean_effects,attached_pic,timed_thumbnails,captions,descriptions,metadata,dependent,still_image:stream_tags:format=format_name,format_long_name,duration,size,bit_rate:format_tags",
        "-of", "json", str(path),
    ]


def probe_audio_metadata(path: Path) -> dict:
    """Probe a file; raise a clear error which the ingest layer records per file."""
    try:
        result = subprocess.run(ffprobe_gen_json_metadata(path), capture_output=True, text=True, check=False)
    except FileNotFoundError:
        raise RuntimeError("FFprobe is required to collect audio metadata.") from None
    if result.returncode:
        raise RuntimeError(f"FFprobe failed for {path}: {result.stderr.strip()}")
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise RuntimeError(f"FFprobe returned invalid JSON for {path}: {error}") from error
    streams = data.get("streams", [])
    fmt = data.get("format", {})
    audio_streams = [stream for stream in streams if stream.get("codec_type") == "audio"]
    selected = ("index", "codec_type", "codec_name", "codec_long_name", "profile", "sample_fmt", "sample_rate", "channels", "channel_layout", "bits_per_raw_sample", "bit_rate", "duration", "disposition", "tags")
    return {
        "format": {
            **{key: fmt.get(key) for key in ("format_name", "format_long_name", "duration", "size", "bit_rate")},
            "tags": fmt.get("tags", {}),
        },
        "format_tags": fmt.get("tags", {}),
        "audio_streams": [{key: stream.get(key, {}) if key in ("disposition", "tags") else stream.get(key) for key in selected} for stream in audio_streams],
        "audio_stream_count": len(audio_streams),
        "video_stream_count": sum(stream.get("codec_type") == "video" for stream in streams),
    }
