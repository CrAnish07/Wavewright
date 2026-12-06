"""Compatibility exports for the split ingest probe and manifest modules."""

from pathlib import Path

from .ingest.manifest import create_initial_manifest
from .ingest.probe import ffprobe_gen_json_metadata, probe_audio_metadata


def create_audio_manifest(audio_files: list[Path], source_root: Path, output_path: Path) -> Path:
    return create_initial_manifest(audio_files, source_root, output_path)


__all__ = ["create_audio_manifest", "ffprobe_gen_json_metadata", "probe_audio_metadata"]
