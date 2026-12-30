#!/usr/bin/env python3
"""Validate experiment-queue manifests without launching or terminating jobs.

The legacy screen scheduler is disabled because it cannot verify task ownership,
process exit, output provenance, or exclusive GPU allocation. Existing state and
remote processes are not modified. Use ``--validate-only`` for an offline schema
check; it does not grant approval or perform preflight checks.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import shlex
import time
from datetime import datetime
from pathlib import Path
from typing import NoReturn


OOM_RE = re.compile(r"(CUDA out of memory|torch\.OutOfMemoryError)")
DEFAULT_GPU_FREE_THRESHOLD_MIB = 500
POLL_INTERVAL_SEC = 60



def _refuse_execution() -> NoReturn:
    raise RuntimeError(
        "Queue execution is disabled: task ownership, process exit and GPU "
        "exclusivity cannot be verified. Use --validate-only or an authorized "
        "project-specific scheduler."
    )


def _unique_json_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key: {key}")
        result[key] = value
    return result

def resolve_conda_hook(manifest_hook=None):
    """Resolve conda hook command via (1) manifest, (2) env var, (3) auto-detect, (4) PATH.

    manifest_hook: value of `conda_hook` field in manifest (full hook command, e.g.
        `eval "$(/custom/path/conda shell.bash hook)"`), or a bare conda binary path
        which will be wrapped automatically.
    """
    def wrap(path_or_cmd):
        if path_or_cmd.startswith("eval"):
            return path_or_cmd
        return f'eval "$({path_or_cmd} shell.bash hook)"'

    # 1. Manifest override
    if manifest_hook:
        return wrap(manifest_hook)
    # 2. Env var override
    env_hook = os.environ.get("ARIS_CONDA_HOOK")
    if env_hook:
        return wrap(env_hook)
    # 3. Auto-detect common install paths
    for p in (
        os.path.expanduser("~/anaconda3/bin/conda"),
        os.path.expanduser("~/miniconda3/bin/conda"),
        os.path.expanduser("~/miniforge3/bin/conda"),
        "/opt/anaconda3/bin/conda",
        "/opt/miniconda3/bin/conda",
        "/opt/miniforge3/bin/conda",
        "/usr/local/anaconda3/bin/conda",
        "/opt/homebrew/anaconda3/bin/conda",
    ):
        if os.path.exists(p):
            return wrap(p)
    # 4. Fall back to PATH
    out, rc = run("command -v conda 2>/dev/null")
    if rc == 0 and out.strip():
        return wrap(out.strip())
    # 5. Last resort
    return 'eval "$(conda shell.bash hook)"'


def now():
    return datetime.utcnow().isoformat() + "Z"


def run(cmd, check=False, capture=True) -> tuple[str, int]:
    """Legacy shell execution is disabled."""
    _refuse_execution()


def gpu_memory_used():
    """Return list of used MiB per GPU index."""
    out, rc = run("nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits")
    if rc != 0:
        return []
    return [int(x.strip()) for x in out.strip().split("\n") if x.strip()]


def free_gpus(allowed, threshold_mib=DEFAULT_GPU_FREE_THRESHOLD_MIB):
    """Return list of GPU indices with memory.used < threshold."""
    used = gpu_memory_used()
    return [i for i in allowed if i < len(used) and used[i] < threshold_mib]


def screen_exists(name):
    """Check an exact screen name; command failure is not evidence of absence."""
    out, rc = run("screen -ls")
    if rc == 1 and "No Sockets found" in out:
        return False
    if rc != 0:
        raise RuntimeError(f"screen -ls failed or gave an ambiguous result (exit {rc})")
    pattern = re.compile(r"^\s*\d+\." + re.escape(name) + r"(?=\s|$)", re.MULTILINE)
    return bool(pattern.search(out))


def kill_screen(name):
    _refuse_execution()


def detect_oom_in_log(log_path):
    if not log_path or not Path(log_path).exists():
        return False
    try:
        # Check tail of log for OOM marker
        out, _ = run(f"tail -c 10000 {shlex.quote(log_path)}")
        return bool(OOM_RE.search(out))
    except Exception:
        return False


def output_exists(path_pattern, cwd):
    """Check file matches without treating their existence as proof of success."""
    if not path_pattern:
        return False
    full = os.path.join(cwd, path_pattern) if not os.path.isabs(path_pattern) else path_pattern
    return any(Path(match).is_file() for match in glob.glob(full))


def load_state(state_file, manifest):
    """Load state from disk or initialize from manifest."""
    if Path(state_file).exists():
        with open(state_file) as f:
            return json.load(f)
    # Initialize from manifest
    state = {
        "meta": {
            "project": manifest.get("project", "unknown"),
            "started": now(),
            "manifest_path": str(manifest.get("_path", "")),
        },
        "phases": [
            {"name": p.get("name", f"phase_{i}"),
             "depends_on": p.get("depends_on", []),
             "status": "pending"}
            for i, p in enumerate(manifest.get("phases", []))
        ],
        "jobs": [],
    }
    return state


def save_state(state, state_file):
    _refuse_execution()


def phase_ready(phase_name, state):
    """Check if all depends_on phases are completed."""
    for p in state["phases"]:
        if p["name"] == phase_name:
            if not p["depends_on"]:
                return True
            for dep in p["depends_on"]:
                dep_phase = next((x for x in state["phases"] if x["name"] == dep), None)
                if not dep_phase or dep_phase["status"] != "completed":
                    return False
            return True
    return False


def phase_complete(phase_name, state):
    phase_jobs = [j for j in state["jobs"] if j.get("phase") == phase_name]
    if not phase_jobs:
        return False
    return all(j["status"] == "completed" for j in phase_jobs)


def assign_jobs_to_phases(manifest, state):
    """Ensure state.jobs contains all manifest jobs; idempotent."""
    for phase in manifest.get("phases", []):
        phase_name = phase.get("name")
        for job in phase.get("jobs", []):
            existing = next((j for j in state["jobs"] if j["id"] == job["id"]), None)
            if not existing:
                state["jobs"].append({
                    "id": job["id"],
                    "phase": phase_name,
                    "cmd": job["cmd"],
                    "expected_output": job.get("expected_output"),
                    "status": "pending",
                    "gpu": None,
                    "screen_name": None,
                    "pid": None,
                    "attempts": 0,
                    "started": None,
                    "completed": None,
                    "error": None,
                })


def launch_job(job, gpu, conda_env, cwd, log_dir, conda_hook):
    """Launch job in a detached screen, return (screen_name, pid)."""
    _refuse_execution()
    screen_name = f"EQ_{job['id']}"
    if screen_exists(screen_name):
        # Shouldn't happen; clean up
        kill_screen(screen_name)
        time.sleep(2)
    log_file = os.path.join(log_dir, f"{job['id']}.log")
    cmd = job["cmd"]
    # Substitute GPU placeholder if present
    cmd_with_gpu = cmd.replace("${GPU}", str(gpu))
    full = (
        f'cd {shlex.quote(cwd)} && '
        f'{conda_hook} && '
        f'conda activate {conda_env} && '
        f'CUDA_VISIBLE_DEVICES={gpu} {cmd_with_gpu} 2>&1 | tee {shlex.quote(log_file)}'
    )
    screen_cmd = f'screen -dmS {screen_name} bash -c {shlex.quote(full)}'
    run(screen_cmd)
    time.sleep(2)
    # Get pid (find python process for this CUDA_VISIBLE_DEVICES)
    pid_out, _ = run(
        f"ps -ef | grep 'CUDA_VISIBLE_DEVICES={gpu} ' | grep -v grep | "
        f"grep python | awk '{{print $2}}' | head -1")
    pid = pid_out.strip()
    return screen_name, (int(pid) if pid.isdigit() else None)


def job_status_check(job, log_dir, cwd):
    """Do not infer success or ownership from a file or a vanished screen."""
    screen_name = job.get("screen_name")
    if screen_name and screen_exists(screen_name):
        return "running", None
    return "stuck", "Screen absent; exit status and output ownership cannot be verified."


def pending_jobs_in_active_phases(state, manifest):
    active_phases = []
    for phase in manifest.get("phases", []):
        phase_name = phase.get("name")
        if phase_ready(phase_name, state) and not phase_complete(phase_name, state):
            active_phases.append(phase_name)
    return [
        j for j in state["jobs"]
        if j["status"] == "pending" and j["phase"] in active_phases
    ]


def step(manifest, state, state_file, log_dir):
    """Run one scheduler step: poll, launch, update state."""
    _refuse_execution()
    cwd = manifest.get("cwd", ".")
    conda_env = manifest.get("conda", "base")
    conda_hook = resolve_conda_hook(manifest.get("conda_hook"))
    allowed_gpus = manifest.get("gpus", list(range(8)))
    max_parallel = manifest.get("max_parallel", len(allowed_gpus))
    gpu_free_threshold = manifest.get("gpu_free_threshold_mib",
                                       DEFAULT_GPU_FREE_THRESHOLD_MIB)
    oom_delay = manifest.get("oom_retry", {}).get("delay", 120)
    max_oom_attempts = manifest.get("oom_retry", {}).get("max_attempts", 3)

    # 1. Check running jobs
    for job in state["jobs"]:
        if job["status"] != "running":
            continue
        new_status, err = job_status_check(job, log_dir, cwd)
        if new_status == "completed":
            job["status"] = "completed"
            job["completed"] = now()
            # Clean up screen
            if job["screen_name"]:
                kill_screen(job["screen_name"])
        elif new_status == "failed_oom":
            job["status"] = "failed_oom"
            job["error"] = err
            job["completed"] = now()
            if job["screen_name"]:
                kill_screen(job["screen_name"])
        elif new_status == "failed_other":
            job["status"] = "failed_other"
            job["error"] = err
            job["completed"] = now()
            if job["screen_name"]:
                kill_screen(job["screen_name"])

    # 2. Retry OOM jobs that have waited long enough
    current_time = time.time()
    for job in state["jobs"]:
        if job["status"] != "failed_oom":
            continue
        if job["attempts"] >= max_oom_attempts:
            job["status"] = "stuck"
            continue
        # Wait oom_delay after failure before retry
        if job["completed"]:
            last = datetime.fromisoformat(job["completed"].rstrip("Z"))
            elapsed = (datetime.utcnow() - last).total_seconds()
            if elapsed >= oom_delay:
                job["status"] = "pending"  # Requeue

    # 3. Launch new jobs up to max_parallel
    running = [j for j in state["jobs"] if j["status"] == "running"]
    pending = pending_jobs_in_active_phases(state, manifest)
    free = free_gpus(allowed_gpus, gpu_free_threshold)
    # Exclude GPUs already assigned to running jobs
    taken = {j["gpu"] for j in running if j.get("gpu") is not None}
    free = [g for g in free if g not in taken]

    slots = min(max_parallel - len(running), len(free), len(pending))
    for i in range(slots):
        job = pending[i]
        gpu = free[i]
        screen_name, pid = launch_job(job, gpu, conda_env, cwd, log_dir, conda_hook)
        job["status"] = "running"
        job["gpu"] = gpu
        job["screen_name"] = screen_name
        job["pid"] = pid
        job["attempts"] += 1
        job["started"] = now()
        job["error"] = None

    # 4. Update phase status
    for phase in state["phases"]:
        if phase_complete(phase["name"], state):
            phase["status"] = "completed"
        elif any(j["status"] == "running"
                 for j in state["jobs"] if j.get("phase") == phase["name"]):
            phase["status"] = "running"

    save_state(state, state_file)


def all_done(state):
    jobs = state.get("jobs", [])
    return bool(jobs) and all(j["status"] in ("completed", "stuck") for j in jobs)


def validate_manifest(manifest):
    """Validate the expanded manifest structure without executing its contents."""
    if not isinstance(manifest, dict):
        raise ValueError("manifest must be a JSON object")
    allowed = {
        "project", "cwd", "conda", "gpus", "max_parallel", "oom_retry", "phases",
        "ssh", "remote_run_dir", "remote_state_path", "remote_log_path",
        "queue_manager_log_path", "conda_hook", "gpu_free_threshold_mib", "dry_run",
        "approval_required", "approval_gate", "approval_env", "preflight_required", "notes",
    }
    unknown = sorted(set(manifest) - allowed - {"jobs", "default_cmd", "preconditions"})
    if unknown:
        raise ValueError(f"unsupported manifest fields: {', '.join(unknown)}")
    for name in ("dry_run", "approval_required"):
        if name in manifest and not isinstance(manifest[name], bool):
            raise ValueError(f"{name} must be a boolean")
    for name in ("approval_gate", "approval_env"):
        if name in manifest and (not isinstance(manifest[name], str) or not manifest[name].strip()):
            raise ValueError(f"{name} must be a non-empty string")
    if "preflight_required" in manifest and (
        not isinstance(manifest["preflight_required"], list)
        or any(not isinstance(item, str) for item in manifest["preflight_required"])
    ):
        raise ValueError("preflight_required must be a list of strings")
    unsupported = sorted(set(manifest) & {"jobs", "default_cmd", "preconditions"})
    if unsupported:
        raise ValueError(f"unsupported top-level fields: {', '.join(unsupported)}; use phases")
    phases = manifest.get("phases")
    if not isinstance(phases, list) or not phases:
        raise ValueError("manifest must contain a non-empty phases list")

    phase_names = set()
    job_ids = set()
    dependencies = {}
    for phase in phases:
        if not isinstance(phase, dict):
            raise ValueError("each phase must be an object")
        unknown = set(phase) - {"name", "depends_on", "jobs"}
        if unknown:
            raise ValueError(f"unsupported phase fields: {', '.join(sorted(unknown))}")
        name = phase.get("name")
        if not isinstance(name, str) or not name.strip() or name in phase_names:
            raise ValueError("phase names must be non-empty and unique")
        phase_names.add(name)
        depends = phase.get("depends_on", [])
        if not isinstance(depends, list) or any(not isinstance(dep, str) or not dep for dep in depends):
            raise ValueError(f"phase {name}: depends_on must be a list of names")
        if len(depends) != len(set(depends)):
            raise ValueError(f"phase {name}: duplicate dependency")
        dependencies[name] = depends
        jobs = phase.get("jobs")
        if not isinstance(jobs, list) or not jobs:
            raise ValueError(f"phase {name}: jobs must be a non-empty list")
        for job in jobs:
            if not isinstance(job, dict):
                raise ValueError(f"phase {name}: each job must be an object")
            unknown = set(job) - {"id", "cmd", "expected_output"}
            if unknown:
                raise ValueError(f"phase {name}: unsupported job fields: {', '.join(sorted(unknown))}")
            job_id = job.get("id")
            if not isinstance(job_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", job_id):
                raise ValueError(f"phase {name}: job id must contain only safe characters")
            if job_id in job_ids:
                raise ValueError(f"duplicate job id: {job_id}")
            job_ids.add(job_id)
            for field in ("cmd", "expected_output"):
                if not isinstance(job.get(field), str) or not job[field].strip():
                    raise ValueError(f"job {job_id}: {field} must be a non-empty string")

    for name, depends in dependencies.items():
        if any(dep not in phase_names for dep in depends):
            raise ValueError(f"phase {name}: unknown dependency")
    visiting = set()
    visited = set()

    def visit(name):
        if name in visiting:
            raise ValueError(f"dependency cycle at phase {name}")
        if name in visited:
            return
        visiting.add(name)
        for dep in dependencies[name]:
            visit(dep)
        visiting.remove(name)
        visited.add(name)

    for name in dependencies:
        visit(name)
    gpus = manifest.get("gpus", list(range(8)))
    if not isinstance(gpus, list) or not gpus or any(type(gpu) is not int or gpu < 0 for gpu in gpus):
        raise ValueError("gpus must be a non-empty list of non-negative integer indices")
    if len(set(gpus)) != len(gpus):
        raise ValueError("gpus must not contain duplicates")
    max_parallel = manifest.get("max_parallel", len(gpus))
    if type(max_parallel) is not int or max_parallel < 1:
        raise ValueError("max_parallel must be a positive integer")
    return {"phases": len(phases), "jobs": len(job_ids)}


def main():
    ap = argparse.ArgumentParser(description="Offline manifest validation; queue execution is disabled.")
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--state", help="Accepted for compatibility; never written by validation")
    ap.add_argument("--log", help="Accepted for compatibility; never written by validation")
    ap.add_argument("--log-dir", help="Accepted for compatibility; never written by validation")
    ap.add_argument("--poll", type=int, default=POLL_INTERVAL_SEC)
    ap.add_argument("--validate-only", action="store_true", help="Check manifest structure without launching")
    args = ap.parse_args()
    if not args.validate_only:
        ap.error("queue execution is disabled; use --validate-only or an authorized project-specific scheduler")
    try:
        with open(args.manifest, encoding="utf-8") as f:
            manifest = json.load(f, object_pairs_hook=_unique_json_object)
        summary = validate_manifest(manifest)
    except (OSError, ValueError) as exc:
        ap.error(str(exc))
    controls = [name for name in ("dry_run", "approval_required", "approval_gate", "approval_env", "preflight_required") if name in manifest]
    print(f"Manifest structure checked: {summary['phases']} phases, {summary['jobs']} jobs.")
    print("No jobs were launched; authorization, preflight, GPU availability and output ownership are not verified.")
    if controls:
        print(f"Control fields not evaluated: {', '.join(controls)}")
if __name__ == "__main__":
    main()
