"""Compatibility exports for existing audio-file imports."""

import subprocess
from datetime import datetime
from pathlib import Path

from .ingest.discover import AUDIO_EXTENSIONS


def last_updated_file_from_duplicate(path_list: list[str | Path]) -> Path | None:
    files = [Path(path) for path in path_list if Path(path).is_file()]
    if not files:
        return None
    latest = max(files, key=lambda path: path.stat().st_mtime)
    modified = datetime.fromtimestamp(latest.stat().st_mtime)
    print(f"Latest file: {latest.resolve()}")
    print(f"Last updated: {modified.strftime('%Y-%m-%d %H:%M:%S')}")
    return latest.resolve()


def ffmpeg_decode_to_raw_float32(path: Path) -> list[str]:
    return ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(path),
            "-map", "0:a:0", "-f", "f32le", "-acodec", "pcm_f32le", "pipe:1"]


def is_decodable_audio(path: Path) -> bool:
    try:
        result = subprocess.run(ffmpeg_decode_to_raw_float32(path), stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL, check=False)
    except FileNotFoundError:
        raise RuntimeError("FFmpeg is required to validate audio files.") from None
    return result.returncode == 0
