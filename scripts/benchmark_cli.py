#!/usr/bin/env python3
"""Benchmark Wavewright's end-to-end CLI using generated WAV datasets."""

from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import struct
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path


def parse_sizes(value: str) -> list[int]:
    try:
        sizes = [int(part.strip()) for part in value.split(",")]
    except ValueError:
        raise argparse.ArgumentTypeError("sizes must be comma-separated integers") from None
    if not sizes or any(size < 1 for size in sizes):
        raise argparse.ArgumentTypeError("each dataset size must be a positive integer")
    return sizes


def make_dataset(root: Path, count: int, duration: float, sample_rate: int) -> None:
    """Create distinct, valid mono PCM WAVs without external audio tools."""
    frames = int(duration * sample_rate)
    for file_index in range(count):
        path = root / f"clip_{file_index:06d}.wav"
        frequency = 220 + file_index
        with wave.open(str(path), "wb") as output:
            output.setnchannels(1)
            output.setsampwidth(2)
            output.setframerate(sample_rate)
            output.writeframes(b"".join(
                struct.pack("<h", int(8000 * math.sin(2 * math.pi * frequency * i / sample_rate)))
                for i in range(frames)
            ))


def run_once(dataset: Path, output: Path) -> tuple[float, str]:
    command = [sys.executable, "-m", "wavewright", "--input", str(dataset), "--output", str(output)]
    started = time.perf_counter()
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    elapsed = time.perf_counter() - started
    if result.returncode:
        raise RuntimeError(
            f"Benchmark command failed ({result.returncode}): {' '.join(command)}\n"
            f"{result.stderr.strip()}"
        )
    return elapsed, result.stdout


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sizes", type=parse_sizes, default=parse_sizes("10,100,500"),
                        help="audio file counts to benchmark (default: 10,100,500)")
    parser.add_argument("--repeats", type=int, default=3, help="runs per dataset size (default: 3)")
    parser.add_argument("--duration", type=float, default=1.0, help="seconds per generated WAV (default: 1)")
    parser.add_argument("--sample-rate", type=int, default=16000, help="WAV sample rate (default: 16000)")
    parser.add_argument("--json", dest="json_path", type=Path, help="also write results to this JSON file")
    args = parser.parse_args()
    if args.repeats < 1 or args.duration <= 0 or args.sample_rate < 1:
        parser.error("repeats, duration, and sample-rate must be positive")

    report = {"python": sys.version.split()[0], "platform": sys.platform, "results": []}
    with tempfile.TemporaryDirectory(prefix="wavewright-benchmark-") as temporary:
        work = Path(temporary)
        for entry_index, count in enumerate(args.sizes):
            dataset = work / f"dataset-{entry_index}-{count}"
            dataset.mkdir()
            make_dataset(dataset, count, args.duration, args.sample_rate)
            timings = []
            for run in range(args.repeats):
                output = work / f"output-{count}-{run}"
                elapsed, _ = run_once(dataset, output)
                timings.append(elapsed)
            median = statistics.median(timings)
            report["results"].append({
                "files": count,
                "repeats": args.repeats,
                "seconds": [round(value, 4) for value in timings],
                "median_seconds": round(median, 4),
                "files_per_second": round(count / median, 2),
                "audio_seconds": round(count * args.duration, 2),
            })
            print(f"{count:>6} files  median {median:>8.3f}s  {count / median:>8.2f} files/s")

    if args.json_path:
        args.json_path.parent.mkdir(parents=True, exist_ok=True)
        args.json_path.write_text(json.dumps(report, indent=2) + os.linesep, encoding="utf-8")
        print(f"Results written to {args.json_path}")


if __name__ == "__main__":
    main()
