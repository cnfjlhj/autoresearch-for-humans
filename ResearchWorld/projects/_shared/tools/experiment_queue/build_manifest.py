#!/usr/bin/env python3
"""build_manifest.py — Convert grid specs into queue_manager manifest.json.

Usage:
    python3 build_manifest.py \\
        --config grid_spec.yaml \\
        --output manifest.json

Grid spec YAML format:

project: dllm_distill
cwd: /path/to/your/research-project
conda: dllm
gpus: [0, 1, 2, 3, 4, 5, 6, 7]
max_parallel: 8
oom_retry:
  delay: 120
  max_attempts: 3

phases:
  - name: train_teachers
    grid:
      N: [384, 512]
    template:
      id: "teacher_N${N}"
      cmd: "python run_pc_exp.py --direction c --backbone softmax --n_hidden ${N} --L 96 --K 500 --window_size 16 --n_steps 30000 --batch_size 128 --seed 42"
      expected_output: "checkpoints/transformer/pcc_softmax_L96_K500_N${N}_wikitext103.pt"

  - name: distill
    depends_on: [train_teachers]
    grid:
      N: [384, 512]
      seed: [42, 200, 201]
      n_train_subset: [50000, 150000, 500000, 652000]
    template:
      id: "s${seed}_N${N}_n${n_train_subset}"
      cmd: >
        python run_pc_distill_exp.py --backbone softmax --lam 0.5 --t_max_distill 0
        --K 500 --L 96 --W 16 --n_steps 30000 --batch_size 128 --lr 1e-4
        --seed ${seed} --subset_seed 2024 --n_hidden ${N}
        --n_train_subset ${n_train_subset}
      expected_output: "figures/pcdistill_sw_N${N}_n*_lam0.5_W16_L96_K500_seed${seed}.json"
"""

import argparse
import importlib.util
import itertools
import json
import re
from pathlib import Path



def _load_queue_validation():
    path = Path(__file__).with_name("queue_manager.py")
    spec = importlib.util.spec_from_file_location("research_queue_validation", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load queue validator at {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def substitute(template, values):
    """Substitute ${var} placeholders in a string or nested dict."""
    if isinstance(template, str):
        def replace(match):
            key = match.group(1)
            return str(values[key]) if key in values else match.group(0)
        return re.sub(r'\$\{([^}]+)\}', replace, template)
    elif isinstance(template, dict):
        return {k: substitute(v, values) for k, v in template.items()}
    elif isinstance(template, list):
        return [substitute(v, values) for v in template]
    return template


def expand_grid(grid):
    """Cartesian product over grid dict values."""
    keys = list(grid.keys())
    vals = [grid[k] for k in keys]
    for combo in itertools.product(*vals):
        yield dict(zip(keys, combo))


def build(config):
    if not isinstance(config, dict):
        raise ValueError("grid specification must be an object with phases")
    passthrough_keys = [
        "ssh",
        "remote_run_dir",
        "remote_state_path",
        "remote_log_path",
        "queue_manager_log_path",
        "conda_hook",
        "gpu_free_threshold_mib",
        "dry_run",
        "approval_required",
        "approval_gate",
        "approval_env",
        "preflight_required",
        "notes",
    ]
    allowed = set(passthrough_keys) | {
        "project", "cwd", "conda", "gpus", "max_parallel", "oom_retry", "phases"
    }
    unsupported = sorted(set(config) - allowed)
    if unsupported:
        raise ValueError(f"unsupported grid fields: {', '.join(unsupported)}; use phases")
    if not isinstance(config.get("phases"), list) or not config["phases"]:
        raise ValueError("grid specification must contain non-empty phases")
    out = {
        "project": config.get("project", "unknown"),
        "cwd": config.get("cwd", "."),
        "conda": config.get("conda", "base"),
        "gpus": config.get("gpus", list(range(8))),
        "max_parallel": config.get("max_parallel", 8),
        "oom_retry": config.get("oom_retry", {"delay": 120, "max_attempts": 3}),
        "phases": [],
    }
    for key in passthrough_keys:
        if key in config:
            out[key] = config[key]
    for phase in config.get("phases", []):
        if not isinstance(phase, dict):
            raise ValueError("each phase must be an object")
        unknown = set(phase) - {"name", "depends_on", "grid", "template"}
        if unknown:
            raise ValueError(f"unsupported phase fields: {', '.join(sorted(unknown))}")
        if not isinstance(phase.get("name"), str) or not phase["name"].strip():
            raise ValueError("each phase needs a non-empty name")
        phase_out = {
            "name": phase["name"],
            "depends_on": phase.get("depends_on", []),
            "jobs": [],
        }
        grid = phase.get("grid", {})
        template = phase.get("template", {})
        if not isinstance(grid, dict) or any(
            not isinstance(key, str) or not isinstance(values, list) or not values
            for key, values in grid.items()
        ):
            raise ValueError(f"phase {phase['name']}: grid values must be non-empty lists")
        if not isinstance(template, dict):
            raise ValueError(f"phase {phase['name']}: template must be an object")
        unknown = set(template) - {"id", "cmd", "expected_output"}
        if unknown:
            raise ValueError(f"phase {phase['name']}: unsupported template fields: {', '.join(sorted(unknown))}")
        for field in ("cmd", "expected_output"):
            if not isinstance(template.get(field), str) or not template[field].strip():
                raise ValueError(f"phase {phase['name']}: template {field} must be a non-empty string")
        if grid and (not isinstance(template.get("id"), str) or not template["id"].strip()):
            raise ValueError(f"phase {phase['name']}: grid template needs an id")
        if not grid:
            # Single job in this phase
            phase_out["jobs"].append({
                "id": template.get("id", phase["name"]),
                "cmd": template["cmd"],
                "expected_output": template.get("expected_output"),
            })
        else:
            for values in expand_grid(grid):
                job = {
                    "id": substitute(template["id"], values),
                    "cmd": substitute(template["cmd"], values),
                }
                if "expected_output" in template:
                    job["expected_output"] = substitute(
                        template["expected_output"], values)
                phase_out["jobs"].append(job)
        out["phases"].append(phase_out)
        if not phase_out["jobs"]:
            raise ValueError(f"phase {phase['name']}: grid produced no jobs")
        for job in phase_out["jobs"]:
            if not isinstance(job["id"], str) or "${" in job["id"] or "${" in job["expected_output"]:
                raise ValueError(f"phase {phase['name']}: unresolved id or output placeholder")
    _load_queue_validation().validate_manifest(out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True,
                    help="Grid-spec YAML or JSON file")
    ap.add_argument("--output", required=True,
                    help="Output manifest.json path")
    args = ap.parse_args()

    p = Path(args.config)
    if p.suffix in (".yaml", ".yml"):
        try:
            import yaml
        except ImportError:
            print("PyYAML not available; install with: pip install pyyaml")
            raise SystemExit(1)
        unique_object = _load_queue_validation()._unique_json_object

        class UniqueKeyLoader(yaml.SafeLoader):
            pass

        def construct_unique_mapping(loader, node):
            loader.flatten_mapping(node)
            return unique_object(loader.construct_pairs(node))

        UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construct_unique_mapping)
        config = yaml.load(p.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)
    else:
        config = json.loads(p.read_text(encoding="utf-8"), object_pairs_hook=_load_queue_validation()._unique_json_object)

    manifest = build(config)
    with Path(args.output).open("x", encoding="utf-8") as output:
        json.dump(manifest, output, indent=2)

    total_jobs = sum(len(ph["jobs"]) for ph in manifest["phases"])
    print(f"Built manifest with {len(manifest['phases'])} phases, "
          f"{total_jobs} total jobs")
    print(f"Saved to {args.output}")
    print("Run queue_manager.py --manifest <path> --validate-only for an offline schema check.")


if __name__ == "__main__":
    main()
