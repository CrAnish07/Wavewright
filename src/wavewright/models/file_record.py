"""Shared file inventory record contract."""

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class FileRecord:
    file_id: str
    source_path: str
    source_size_bytes: int
    source_mtime: str
    probe: dict[str, Any] | None
    ingest_status: str
