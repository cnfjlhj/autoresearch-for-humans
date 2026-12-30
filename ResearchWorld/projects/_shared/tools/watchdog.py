#!/usr/bin/env python3
"""
watchdog.py — Server-side unified monitoring daemon for ARIS.

One process per host observes registered sessions/devices/paths, not worker identity.
Use a private --base-dir. Cached samples are never current liveness or exit receipts.
Only samples from the current registration are eligible for the summary.

Usage:
    # Start the daemon (runs in foreground, use tmux/screen to persist)
    python3 watchdog.py [--base-dir /tmp/aris-watchdog] [--interval 60]

    # Register a training task
    python3 watchdog.py --register '{"name":"exp01","type":"training","session":"exp01","session_type":"screen","gpus":[0,1,2,3]}'

    # Register a download task
    python3 watchdog.py --register '{"name":"dl01","type":"download","session":"dl01","session_type":"tmux","target_path":"/path/to/file"}'

    # Unregister a task
    python3 watchdog.py --unregister exp01

    # Check current summary
    python3 watchdog.py --status

Directory structure:
    /tmp/aris-watchdog/
    ├── watchdog.pid
    ├── tasks.json          # [{name, type, session, session_type, ...}, ...]
    ├── alerts.log          # observation alerts; not a worker lifecycle log
    └── status/
        ├── <task-name>.json   # per-task status
        └── summary.txt        # one-line-per-task summary for CronCreate polling
"""

import argparse
import json
import os
import re
import signal
import subprocess
import sys
import time
import uuid
from pathlib import Path

DEFAULT_BASE = "/tmp/aris-watchdog"
DEFAULT_INTERVAL = 60
SLOW_SPEED_THRESHOLD = 1 * 1024 * 1024  # 1 MB/s
GPU_IDLE_THRESHOLD = 5  # percent


def get_paths(base_dir):
    base = Path(base_dir)
    return {
        "base": base,
        "pid": base / "watchdog.pid",
        "tasks": base / "tasks.json",
        "status": base / "status",
        "alerts": base / "alerts.log",
    }


# ── Task registration ────────────────────────────────────────────


def valid_name(name):
    return isinstance(name, str) and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,127}", name)


def register_task(base_dir, task_json):
    paths = get_paths(base_dir)
    paths["base"].mkdir(parents=True, exist_ok=True)
    paths["status"].mkdir(parents=True, exist_ok=True)

    task = json.loads(task_json)
    required = {"name", "type", "session"}
    allowed = required | {"session_type", "gpus", "target_path"}
    if not isinstance(task, dict) or not valid_name(task.get("name")) or set(task) - allowed:
        raise SystemExit("error: invalid task name or unsupported fields; observations only")
    missing = required - set(task.keys())
    if missing:
        print(f"error: missing required fields: {missing}", file=sys.stderr)
        sys.exit(1)

    if task["type"] not in ("training", "download"):
        print(f"error: type must be 'training' or 'download', got '{task['type']}'", file=sys.stderr)
        sys.exit(1)

    # Legacy screen registrations remain observation-only.
    if "session_type" not in task:
        task["session_type"] = "screen"

    tasks = []
    if paths["tasks"].exists():
        try:
            tasks = json.loads(paths["tasks"].read_text())
        except (json.JSONDecodeError, OSError):
            raise SystemExit("error: unreadable task list; refusing to overwrite registrations")

    # Deduplicate: replace existing task with same name
    tasks = [t for t in tasks if t["name"] != task["name"]]
    task["registered_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    # Names and even identical registrations may be reused. An old daemon
    # sample can arrive after re-registration, so deletion alone is not enough.
    task["registration_id"] = uuid.uuid4().hex
    tasks.append(task)

    paths["tasks"].write_text(json.dumps(tasks, indent=2))
    write_summary(paths['status'])
    print(f"registered: {task['name']} ({task['type']}, {task['session_type']})")


def unregister_task(base_dir, name):
    if not valid_name(name):
        raise SystemExit("error: invalid task name")
    paths = get_paths(base_dir)
    if not paths["tasks"].exists():
        print(f"no tasks file found")
        return
    try:
        tasks = json.loads(paths["tasks"].read_text())
    except (json.JSONDecodeError, OSError):
        return
    tasks = [t for t in tasks if t["name"] != name]
    paths["tasks"].write_text(json.dumps(tasks, indent=2))
    status_file = paths["status"] / f"{name}.json"
    if status_file.exists():
        status_file.unlink()
    if paths['status'].is_dir():
        write_summary(paths['status'])
    print(f"unregistered: {name}")


# ── Session checks (tmux + screen) ──────────────────────────────


def session_alive(session_name, session_type="screen"):
    """True/False is a session observation; None means the probe failed."""
    commands = {"screen": ["screen", "-list"],
                "tmux": ["tmux", "list-sessions", "-F", "#{session_name}"]}
    if session_type not in commands:
        return None
    try:
        r = subprocess.run(commands[session_type], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0:
        return None
    if session_type == "tmux":
        return session_name in r.stdout.splitlines()
    # screen -list: PID.name [optional date] (Attached|Detached).
    names = re.findall(r"^\s*\d+\.(\S+)[ \t]+(?:\([^\n()]*\)[ \t]+)?"
                       r"\((?:Multi, )?(?:Attached|Detached)\)[ \t]*$", r.stdout, re.I | re.M)
    return session_name in names


def get_gpu_util():
    """Aggregate NVIDIA device samples by actual index; not per-job telemetry."""
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=index,utilization.gpu",
                            "--format=csv,noheader,nounits"],
                           capture_output=True, text=True, timeout=10, check=True)
        samples = {}
        for row in r.stdout.splitlines():
            idx, util = map(int, row.split(","))
            if idx < 0 or idx in samples or not 0 <= util <= 100:
                return None
            samples[idx] = util
        return samples or None
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def registration_identity(task):
    """Bind an observation to a registration, never to a worker identity."""
    if task.get("registration_id"):
        return {"id": task["registration_id"]}
    # Existing task files remain usable; old observations without this binding
    # are unknown until the daemon samples the legacy registration again.
    return {"legacy": task}


def observation(task, kind):
    present = session_alive(task["session"], task.get("session_type", "screen"))
    return {"task": task["name"], "type": kind,
            "registration": registration_identity(task),
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "session_present": present,
            "status": "PARTIAL" if present is not None else "UNKNOWN",
            "msg": "session observed" if present else "session absent or probe unavailable"}


def check_download(task, status_dir, interval):
    status_file = status_dir / f"{task['name']}.json"
    data = observation(task, "download")
    target = task.get("target_path")
    if target:
        try:
            r = subprocess.run(["du", "-sb", "--", target], check=True, capture_output=True,
                               text=True, timeout=30)
            size = int(r.stdout.split()[0])
            data.update(size=size, status="PARTIAL", msg="target size observed", target_path=target)
        except (OSError, subprocess.SubprocessError, ValueError, IndexError):
            data.update(status="UNKNOWN", msg="target size unavailable")
        else:
            try:
                prior = json.loads(status_file.read_text())
                if (prior.get("registration") == data["registration"] and
                        prior.get("target_path") == target and type(prior.get("size")) is int):
                    delta = size - prior["size"]
                    if delta == 0:
                        data.update(alert="STALLED", msg="target size unchanged; worker unverified")
                    elif delta > 0:
                        speed = delta / max(interval, 1)
                        data["speed_mbps"] = round(speed / 1024**2, 2)
                        if speed < SLOW_SPEED_THRESHOLD:
                            data.update(alert="SLOW", msg="slow observed size growth; worker unverified")
            except (OSError, ValueError, AttributeError):
                pass
    return write_status(status_file, data)


def check_training(task, status_dir):
    data = observation(task, "training")
    gpus = task.get("gpus")
    if gpus:
        utils = get_gpu_util()
        if (not utils or not isinstance(gpus, list) or
                not all(type(i) is int and i in utils for i in gpus)):
            data.update(status="UNKNOWN", gpu_util=None, msg="requested GPU sample unavailable")
        else:
            sample = {str(i): utils[i] for i in gpus}
            data.update(status="PARTIAL", gpu_util=sample, msg="device utilization, not worker activity")
            if max(sample.values()) < GPU_IDLE_THRESHOLD:
                data.update(alert="IDLE", msg="requested devices idle; worker unverified")
    return write_status(status_dir / f"{task['name']}.json", data)


# ── Status output ────────────────────────────────────────────────


def current_registration(path, data):
    """Recheck after the potentially slow probe, before updating either output."""
    try:
        tasks = json.loads((path.parent.parent / 'tasks.json').read_text())
    except FileNotFoundError:
        # Direct, unregistered legacy probes have no registry to consult.
        return 'legacy' in data.get('registration', {})
    except (OSError, ValueError):
        return False
    if not isinstance(tasks, list):
        return False
    matches = [t for t in tasks if isinstance(t, dict) and t.get('name') == data.get('task')]
    return len(matches) == 1 and registration_identity(matches[0]) == data.get('registration')


def write_status(path, data):
    """Write observations, never evidence of worker identity or completion."""
    data.update(ownership="UNKNOWN", outcome="UNKNOWN")
    if not current_registration(path, data):
        data.pop('alert', None)
        return {**data, 'status': 'UNKNOWN', 'msg': 'registration changed or unavailable', 'published': False}
    path.write_text(json.dumps(data))

    if data.get("alert") or data["status"] == "ERROR":
        status = data.get("alert", data["status"])
        alert_file = path.parent.parent / "alerts.log"
        ts = data.get("ts", time.strftime("%Y-%m-%dT%H:%M:%S"))
        task = data.get("task", "?")
        msg = data.get("msg", "")
        registration = data['registration'].get('id', 'legacy')
        alert_line = f"[{ts}] {task}: {status} registration={registration} — {msg}\n"
        with open(alert_file, "a") as f:
            f.write(alert_line)

    return data


def render_summary(status_dir):
    """Show only samples bound to currently registered tasks; never infer liveness."""
    try:
        tasks = json.loads((status_dir.parent / "tasks.json").read_text())
    except FileNotFoundError:
        return "no registrations"
    except (OSError, ValueError):
        return "UNKNOWN (unreadable registrations)"
    if not isinstance(tasks, list):
        return "UNKNOWN (invalid registrations)"

    lines = []
    for task in sorted((t for t in tasks if isinstance(t, dict) and valid_name(t.get("name"))),
                       key=lambda t: t["name"]):
        prefix = f"{task['name']}({task.get('type', '?')})"
        f = status_dir / f"{task['name']}.json"
        try:
            d = json.loads(f.read_text())
            if d.get("registration") != registration_identity(task):
                lines.append(f"{prefix}: UNKNOWN ownership=UNKNOWN outcome=UNKNOWN "
                             "(awaiting observation for current registration)")
                continue
            status = d.get("status") if d.get("ownership") == "UNKNOWN" else None
            status = status if status in ("PARTIAL", "UNKNOWN", "ERROR") else "UNKNOWN"
            lines.append(f"{prefix}: {status} ownership=UNKNOWN "
                         f"outcome=UNKNOWN as_of={d.get('ts', '?')} {d.get('msg', '') if status == 'PARTIAL' else ''}".rstrip())
        except FileNotFoundError:
            lines.append(f"{prefix}: UNKNOWN ownership=UNKNOWN outcome=UNKNOWN "
                         "(awaiting observation for current registration)")
        except (OSError, ValueError, AttributeError):
            lines.append(f"{prefix}: UNKNOWN ownership=UNKNOWN outcome=UNKNOWN (unreadable observation)")
    return "\n".join(lines) if lines else "no registrations"


def write_summary(status_dir):
    # A registration change can race a daemon rendering the preceding sample.
    cache = status_dir / 'summary.txt'
    summary = render_summary(status_dir)
    cache.write_text(summary)
    latest = render_summary(status_dir)
    if latest != summary:
        summary = latest
        cache.write_text(summary)
    return summary


# ── Main loop ────────────────────────────────────────────────────


def run_watchdog(base_dir, interval):
    paths = get_paths(base_dir)
    paths["base"].mkdir(parents=True, exist_ok=True)
    paths["status"].mkdir(parents=True, exist_ok=True)

    # Write PID for liveness checks
    paths["pid"].write_text(str(os.getpid()))

    def handle_signal(sig, frame):
        paths["pid"].unlink(missing_ok=True)
        sys.exit(0)

    signal.signal(signal.SIGTERM, handle_signal)
    signal.signal(signal.SIGINT, handle_signal)

    print(f"watchdog started (pid={os.getpid()}, base={base_dir}, interval={interval}s)")

    while True:
        if not paths["tasks"].exists():
            time.sleep(interval)
            continue

        try:
            tasks = json.loads(paths["tasks"].read_text())
        except (json.JSONDecodeError, OSError):
            time.sleep(interval)
            continue

        for task in tasks:
            if not isinstance(task, dict) or not valid_name(task.get("name")):
                print("ignoring invalid registration name", file=sys.stderr)
                continue
            try:
                if task["type"] == "download":
                    check_download(task, paths["status"], interval)
                elif task["type"] == "training":
                    check_training(task, paths["status"])
            except Exception as e:
                write_status(
                    paths["status"] / f"{task['name']}.json",
                    {"status": "ERROR", "task": task["name"], "msg": str(e),
                     "registration": registration_identity(task),
                     "ts": time.strftime("%Y-%m-%dT%H:%M:%S")},
                )

        write_summary(paths["status"])
        time.sleep(interval)


# ── CLI ──────────────────────────────────────────────────────────


def main():
    parser = argparse.ArgumentParser(
        description="ARIS Watchdog — server-side task monitoring daemon",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Start daemon
  python3 watchdog.py

  # Register a training task (screen session)
  python3 watchdog.py --register '{"name":"exp01","type":"training","session":"exp01","gpus":[0,1]}'

  # Register a download task (tmux session)
  python3 watchdog.py --register '{"name":"dl01","type":"download","session":"dl01","session_type":"tmux","target_path":"/data/imagenet"}'

  # Check summary
  python3 watchdog.py --status
        """,
    )
    parser.add_argument("--base-dir", default=DEFAULT_BASE,
                        help=f"Working directory (default: {DEFAULT_BASE})")
    parser.add_argument("--interval", type=int, default=DEFAULT_INTERVAL,
                        help=f"Check interval in seconds (default: {DEFAULT_INTERVAL})")
    parser.add_argument("--register", metavar="JSON",
                        help="Register a task (JSON with name, type, session)")
    parser.add_argument("--unregister", metavar="NAME",
                        help="Unregister a task by name")
    parser.add_argument("--status", action="store_true",
                        help="Print current summary and exit")
    args = parser.parse_args()

    if args.register:
        register_task(args.base_dir, args.register)
    elif args.unregister:
        unregister_task(args.base_dir, args.unregister)
    elif args.status:
        paths = get_paths(args.base_dir)
        print(render_summary(paths["status"]))
    else:
        run_watchdog(args.base_dir, args.interval)


if __name__ == "__main__":
    main()
