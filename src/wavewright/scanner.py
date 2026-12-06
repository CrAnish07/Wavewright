"""Compatibility wrapper for the pipeline runner."""

from pathlib import Path

from .pipeline.runner import run_pipeline


def scan_dataset(input_path: Path, output_path: Path) -> None:
    manifest, findings = run_pipeline(input_path, output_path)
    print(f"Initial inventory written to: {manifest.resolve()}")
    print(f"Read-only analysis findings written to: {findings.resolve()}")
