"""Create the initial, inclusive file inventory with bounded FFprobe work."""

import hashlib
import json
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from datetime import datetime, timezone
from pathlib import Path
from collections.abc import Iterable

from ..config import RuntimeConfig
from .probe import probe_audio_metadata


def _inventory_record(path: Path, root: Path, config: RuntimeConfig) -> dict:
    stat = path.stat()
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(config.chunk_size_bytes), b""):
            digest.update(chunk)
    try:
        source_path = path.relative_to(root).as_posix()
    except ValueError:
        source_path = path.as_posix()
    record = {
        "file_id": f"sha256:{digest.hexdigest()}",
        "source_path": source_path,
        "source_size_bytes": stat.st_size,
        "source_mtime": datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat().replace("+00:00", "Z"),
    }
    try:
        record["probe"] = probe_audio_metadata(path)
        record["ingest_status"] = "probed"
    except Exception as error:
        record["probe"] = None
        record["ingest_status"] = "probe_failed"
        record["probe_error"] = str(error)
    return record


def create_initial_manifest(paths: Iterable[Path], source_root: Path, output_path: Path,
                            config: RuntimeConfig | None = None) -> Path:
    """Write every discovered file record, including per-file probe failures."""
    config = config or RuntimeConfig()
    output_path.mkdir(parents=True, exist_ok=True)
    manifest_path = output_path / "manifest.json"
    temporary_path = manifest_path.with_suffix(".json.tmp")
    limit = max(1, config.probe_workers * config.max_in_flight_factor)
    iterator = iter(paths)
    with ThreadPoolExecutor(max_workers=max(1, config.probe_workers)) as executor, temporary_path.open("w", encoding="utf-8") as out:
        out.write("[\n")
        pending: set[Future] = set()
        exhausted = False
        first = True
        while pending or not exhausted:
            while not exhausted and len(pending) < limit:
                try:
                    path = next(iterator)
                except StopIteration:
                    exhausted = True
                    break
                pending.add(executor.submit(_inventory_record, path, source_root, config))
            if pending:
                completed, pending = wait(pending, return_when=FIRST_COMPLETED)
                for future in completed:
                    record = future.result()
                    if not first:
                        out.write(",\n")
                    json.dump(record, out, ensure_ascii=False)
                    first = False
        out.write("\n]\n")
    temporary_path.replace(manifest_path)
    return manifest_path
