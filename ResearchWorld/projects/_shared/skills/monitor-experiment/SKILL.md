---
name: "monitor-experiment"
description: "Use for experiment progress, liveness, stalls and result collection. 在跑了吗、跑到哪了、还在跑吗、卡住了吗、看看结果。A status check does not authorize intervention."
---

# Monitor Experiment Results

**Status is read-only, even on failure.** Do not register a watcher, change a job or start recovery for a status request. For results already available locally, check the bound artifacts directly; no live probe is needed unless current liveness matters.

## Is this run advancing?

Use the project's `AGENTS.md` and designated run or launch record to identify the active segment and its native monitor. For remote checks follow the matching host policy (`~/.codex/ops/hosts/`) and active `ssh-skill` (Pi v4 by default). Inspect the backend actually used: standalone processes, Slurm job/step accounting, Ascend `npu-smi` plus process identity, or provider status.

Bind observations to the receipt's host and run ID first. Verify PID + start ticks + UID plus a run-specific command/output binding, or the scheduler job/step identity and owner. A screen name, device utilization, fresh log or latest JSON file is not worker ownership. Missing/failed probes mean **UNKNOWN**, not completion or permission to kill, restart or reuse resources. `watchdog.py --status` reports cached observations with timestamps and UNKNOWN ownership/outcome, not verified liveness.

**Observe first.** Compare a fresh read-only observation with the last reliable one. Separate controller health, worker liveness, committed work and successor progress. Reject regressing timestamps or conflicting identities as evidence of progress. On UNKNOWN or conflict, cross-check a different authorized source (scheduler/accounting, bound process, output or receipt); do not just echo stale status. Distinguish slow compute, CPU/I/O, a clean segment boundary and a true stall or exit. If unresolved, state the attempted checks, gap and next trigger.

A waiting successor is not an executing worker. Compare committed units, not just dispatches: if 64 samples were verified but no update was committed, report both. No new alerts can mean an old issue persists; check outstanding issues and the observation time.

For Vast.ai, also check instance state, SSH reachability, hourly cost, and whether `auto_destroy` is pending. For Modal, check the Modal run/app logs, function status, timeout, volume outputs, and cloud cost exposure.

For a progress-only request on a healthy, verified run with sufficient evidence, give the progress delta, current phase and required cost/risk notes in one line and **stop**. Continue below for requested results, incomplete or contradictory evidence, failure or unusual delay. Start with the affected log interval and last valid output; expand only as needed.

With a separate ongoing execution mandate, route confirmed failure or a missing approved successor to `run-experiment` only if not paused. Verify new progress there. A blocked branch need not stall independent authorized work.

## Diagnose a gap or collect results

Read the affected interval of the run's own log. Missing logs do not prove failure. Do not capture arbitrary screen sessions or write shared hardcopies. A hardcopy requires separate authorization, verified session identity and a new private path.

Use the result path from the run's launch/evaluation receipt, not the newest file. Check run ID, input/config/code identity, expected counts, exit or terminal evidence and metric schema. A `complete` label conflicting with an abnormal exit or missing rounds needs reconciliation before acceptance.

### W&B only when authorized

Use W&B only within the user's authorized scope for this exact entity/project/run ID; a `wandb: true` flag alone is not permission. Prefer its available curves for that bound run, while independently checking worker receipts/logs and matching config/code identity. Do not substitute a recent run with a similar name or interpret dashboard state alone as valid scientific output.

Pull recent history for a specific run:

```bash
python3 - <<'PY'
import wandb
api = wandb.Api()
run = api.run("<entity>/<project>/<run_id>")
for row in run.history(samples=50, keys=["train/loss", "eval/loss", "eval/accuracy", "train/lr"]):
    print(row)
print("summary:", dict(run.summary))
PY
```

If W&B is configured but unavailable, report the connectivity problem and fall back to screen/log/json evidence. Do not interpret missing W&B data as experiment failure by itself.

Include `run.url` when available and authorized for the audience.

## Report what the evidence establishes

Report worker state (submitted, session observed, verified active, exited with code, or **UNKNOWN**) separately from artifact validity. Only mark a run complete after checking its terminal evidence and expected outputs. Give raw numbers and matched baselines before interpreting. Keep missing or incomparable results separate from zero. For NaN, divergence, plateaus or broken runs, check logs and [training diagnostics](references/training-diagnostics.md).

Keep results in this conversation unless the user authorized the exact destination and payload. A notification configuration is not permission. Only send `experiment_done` for a verified completed run.
