"""Run the implemented stages in pipeline order."""

from pathlib import Path

from ..analyze.findings import run_basic_analysis
from ..config import RuntimeConfig
from ..ingest.discover import discover_audio_files
from ..ingest.manifest import create_initial_manifest


def run_pipeline(input_path: Path, output_path: Path,
                 config: RuntimeConfig | None = None) -> tuple[Path, Path]:
    """Create the inclusive ingest inventory, then read-only analysis findings."""
    config = config or RuntimeConfig()
    paths = discover_audio_files(input_path)
    manifest = create_initial_manifest(paths, input_path.resolve(), output_path, config)
    findings = run_basic_analysis(input_path, output_path, config)
    return manifest, findings
