# Wavewright

An open-source toolkit for cleaning, reviewing, and preparing audio datasets for AI training.

Wavewright aims to help teams turn raw recordings into organized, quality-checked datasets while keeping source files and processing history traceable.

## Planned features

- Audio format and quality checks
- Optional noise reduction
- Transcription and transcript review
- Duplicate detection
- Dataset export with source metadata

Wavewright is under active development. Features and workflows may change.

## Status

The implemented workflow currently performs Ingest and basic read-only Analyze checks. Decide, Transform, and Record are reserved package stages and are not implemented yet.



## Requirements

Ubuntu/Debian:

```bash
sudo apt update
sudo apt install ffmpeg libchromaprint-tools python3-venv
```

Python dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

## Run

Pass either a directory or a ZIP archive:

```bash
wavewright --input ./audio_dataset --output ./dataset_report
```

The legacy `python main.py --input ...` command remains available. The current
scanner accepts a directory; ZIP input is planned but is not implemented yet.

## Project layout

```text
src/wavewright/
├── cli.py           # command-line arguments
├── config.py        # bounded worker and I/O settings
├── pipeline/        # stage orchestration
├── ingest/          # discovery, FFprobe, initial manifest
├── analyze/         # read-only checks and per-file findings
├── duplicates/      # exact hashes and acoustic matching
├── decide/          # policy and action planning (planned)
├── transform/       # derived-file processing (planned)
├── record/          # provenance and reports (planned)
├── models/          # shared stage data contracts
└── cli.py           # command-line entry point
tests/               # automated tests
```

For a diagram, import map, and function-by-function walkthrough, see
[docs/architecture.md](docs/architecture.md).

Optional `metadata.csv` can be placed anywhere inside the dataset. It should contain a `filename` or `path` column. Optional columns include `transcript`, `speaker_id`, and `language`.

Example:

```csv
filename,transcript,speaker_id,language
clip001.wav,Hello there,speaker_1,en
clip002.wav,How are you?,speaker_2,en
```

## What it checks

- Whether FFmpeg can read and decode the file
- Duration, codec, sample rate, channels, and channel layout
- Approximate silent-frame ratio
- Approximate clipped-frame ratio
- Exact duplicates using SHA-256 and cross-format duplicates using Chromaprint (`fpcalc`)
- Optional metadata row and transcript presence

Ingest writes one record for every discovered audio file to `<output>/manifest.json`.
Each record includes a SHA-256 file ID, source path relative to the input directory,
file size and UTC modification time, plus FFprobe metadata. Probe failures are
recorded on that file as `probe_failed`; they do not remove it from the inventory.
The current Analyze stage writes decode and duplicate findings to
`<output>/findings.json`; it does not filter or modify the ingest manifest.

Duplicate scanning first groups byte-identical files by SHA-256, then uses
`fpcalc` fingerprints to compare one representative from every SHA-256 group,
including groups that already contain exact duplicates. Acoustic matches require
at least 0.80 Chromaprint similarity and durations within 20% of each other.
When Chromaprint produces no fingerprint (common for silence, very short clips,
and synthetic tones), normalized decoded-audio features shortlist candidates
and an aligned signal comparison verifies them. Install `fpcalc` (provided by
`libchromaprint-tools` on Ubuntu/Debian) for cross-format matching. A warning is
reported only if both `fpcalc` and the decoded-audio fallback fail for a file;
exact SHA-256 duplicate detection still completes.

`PASS`, `REVIEW`, and `FAIL` are simple heuristics. They do not prove that a transcript is correct or that a recording is suitable for a particular model. Keep the original dataset unchanged.

## Tests

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

The tests generate a small WAV in a temporary directory and verify the CLI
arguments and FFmpeg command construction without launching FFmpeg or FFprobe.

## Benchmark the CLI

The benchmark harness creates synthetic, distinct WAV files in a temporary
directory, runs the full CLI in a separate Python process, and reports median
elapsed time and files per second. FFmpeg and the other scanner dependencies
must be installed, and the project must be importable (for example, with
`pip install -e .`).

```bash
python scripts/benchmark_cli.py
python scripts/benchmark_cli.py --sizes 25,100,250 --repeats 5 --json benchmark-results.json
```

Use the same machine, Python environment, and options when comparing changes.
The generated WAVs are short mono PCM files; adjust `--duration` and
`--sample-rate` to approximate your expected dataset. The harness removes its
temporary datasets and per-run reports when it exits. It measures end-to-end
CLI time, including process startup, duplicate checks, decoding, and manifest
creation; it does not measure memory usage.

