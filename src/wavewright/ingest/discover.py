"""Supported media discovery."""

from pathlib import Path
from collections.abc import Iterator

AUDIO_EXTENSIONS = {
    ".aac", ".aiff", ".alac", ".flac", ".m4a", ".mp3", ".ogg", ".opus", ".wav", ".wma",
}


def discover_audio_files(input_path: Path) -> Iterator[Path]:
    """Yield supported audio files in stable path order; reject invalid input."""
    if not input_path.is_dir():
        raise NotADirectoryError(f"Not a directory: {input_path}")
    yield from (path.resolve() for path in sorted(
        (path for path in input_path.rglob("*") if path.is_file() and path.suffix.lower() in AUDIO_EXTENSIONS),
        key=lambda path: path.as_posix().casefold(),
    ))
