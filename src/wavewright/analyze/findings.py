"""Read-only decode and duplicate checks recorded as per-file findings."""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ..config import RuntimeConfig
from ..duplicates import check_duplicate_waves
from ..ingest.discover import discover_audio_files
from ..audio_files import is_decodable_audio


def run_basic_analysis(input_path: Path, output_path: Path,
                       config: RuntimeConfig | None = None) -> Path:
    """Run the existing decode and duplicate checks without excluding inventory files."""
    config = config or RuntimeConfig()
    paths = list(discover_audio_files(input_path))
    with ThreadPoolExecutor(max_workers=max(1, config.analysis_workers)) as executor:
        decodable = list(executor.map(is_decodable_audio, paths))
    duplicate_groups = check_duplicate_waves(input_path)
    resolved_groups = {
        group: {member.resolve() for member in members}
        for group, members in duplicate_groups.items()
    }
    resolved_root = input_path.resolve()
    findings = []
    for path, is_valid in zip(paths, decodable):
        file_findings = [{
            "check": "decode", "status": "pass" if is_valid else "fail",
            "details": "FFmpeg decoded the first audio stream" if is_valid else "FFmpeg could not fully decode the first audio stream",
        }]
        matched_groups = [group for group, members in resolved_groups.items() if path.resolve() in members]
        if matched_groups:
            file_findings.append({"check": "duplicate", "status": "review", "groups": matched_groups})
        try:
            source_path = path.relative_to(resolved_root).as_posix()
        except ValueError:
            source_path = path.as_posix()
        findings.append({"source_path": source_path, "findings": file_findings})
    output_path.mkdir(parents=True, exist_ok=True)
    findings_path = output_path / "findings.json"
    findings_path.write_text(json.dumps(findings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return findings_path
