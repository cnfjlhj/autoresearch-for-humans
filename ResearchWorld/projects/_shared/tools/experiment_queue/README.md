# Shared Experiment Queue Manifest Tools (`projects/_shared/tools/experiment_queue/`)

Offline batch experiment manifest preparation and schema validation tools.

- **`build_manifest.py`**: convert a YAML grid specification into a `manifest.json`.
- **`queue_manager.py`**: inspect/validate manifests (`--validate-only`).

> **Safety notice**: The bundled `screen` queue executor and job killer are **intentionally disabled** (fail-closed) because they cannot verify process ownership, GPU exclusivity, or output provenance. Use `run-experiment` or an authorized project-native scheduler for actual execution. `--validate-only` performs offline schema validation only and is not execution authorization.
