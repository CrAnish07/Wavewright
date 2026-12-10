"""Shared runtime limits for Wavewright stages."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class RuntimeConfig:
    """Bounded worker and I/O settings; override per machine or CLI later."""

    probe_workers: int = min(4, os.cpu_count() or 1)
    hash_workers: int = min(4, os.cpu_count() or 1)
    analysis_workers: int = min(2, os.cpu_count() or 1)
    chunk_size_bytes: int = 1024 * 1024
    max_in_flight_factor: int = 2
