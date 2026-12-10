# Wavewright pipeline architecture

Wavewright is organized as a sequence of stages. The CLI parses options and calls
`pipeline/runner.py`; stage modules own the work and exchange records and findings.

```text
src/wavewright/
├── cli.py
├── config.py
├── pipeline/runner.py
├── ingest/{discover,probe,manifest}.py
├── analyze/findings.py
├── decide/                  # planned
├── transform/               # planned
├── record/                  # planned
├── duplicates/{exact,acoustic}.py
├── models/{file_record,finding,action}.py
└── audio_files.py, metadata.py, fingerprints.py, scanner.py
    # temporary compatibility exports for existing imports
```

## Implemented flow

1. `ingest.discover.discover_audio_files()` recursively yields supported files
   in stable path order and rejects a missing or non-directory input.
2. `ingest.manifest.create_initial_manifest()` hashes in fixed-size chunks,
   probes files using a bounded FFprobe thread pool, and records every discovered
   file. Probe failures are recorded per file. The manifest is written to a
   temporary file and renamed after completion.
3. `analyze.findings.run_basic_analysis()` runs FFmpeg decode checks and duplicate
   analysis read-only, then writes per-file results to `findings.json`.
4. `pipeline.runner.run_pipeline()` coordinates those stages. The existing CLI,
   `python -m wavewright`, and legacy `main.py` entry point remain available.

The current basic Analyze stage is an initial extraction of existing checks.
Signal quality, parameter thresholds, timing rules, content checks, and sidecar
metadata analysis still need defined policies before implementation.

## Resource limits

`config.RuntimeConfig` centralizes the probe and decode analysis worker counts,
the hash chunk size, and the maximum queued probe multiplier. These worker
settings control probe and decode concurrency; inventory hashing is not governed
by them. Duplicate analysis in `duplicates/exact.py` uses a separate worker
limit, unaffected by `hash_workers` and `analysis_workers`. Ingest keeps only a
bounded set of probe jobs in flight and reads each source file in chunks. The
external audio tools are subprocesses, so their concurrency should be bounded
separately from any future CPU-heavy Python processing. Defaults are conservative
starting points; benchmark with representative storage and datasets before
raising them.

Acoustic duplicate matching currently uses the existing fallback decoder and
similarity implementation. Its decoded-sample memory use should be profiled and
reduced before enabling large-scale acoustic analysis by default.

## Future stages

- **Decide** will combine findings with explicit policy thresholds and dataset
  statistics to produce a per-file action plan. It will not perform changes.
- **Transform** will execute planned actions into a separate derived output tree,
  then re-probe the results and retain links to source file IDs.
- **Record** will create provenance logs, dataset summaries, review queues, and
  exports from the outputs of prior stages.

Compatibility modules at the package root re-export existing names during the
migration. Once downstream imports and tests use the stage packages, those shims
can be deprecated and removed in a separate change.
