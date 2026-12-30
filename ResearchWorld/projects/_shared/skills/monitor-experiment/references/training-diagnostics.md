> Migrated from standalone `training-check` into `monitor-experiment/references/training-diagnostics.md`.

# Training Check

A status or quality question is one read-only check. Start no watcher, scheduled task, retry or intervention. Continue monitoring only under an active mandate, using its existing cadence and reporting channel.

This skill checks training **quality**, not basic process health. Process health checks such as whether a tmux session exists or whether the GPU is idle can be handled by watchdog-style tooling; this skill focuses on whether the run is still worth continuing.

## Inputs To Establish First

Before the first check, identify or ask for the minimum monitoring context:

- WandB run path or URL, if available.
- Fallback log path, SSH command, or local command for reading recent training logs.
- Training target, expected baseline, and key metrics that define success.
- How the training was launched, so it can be stopped if needed.
- Project notes path for recording decisions and evidence.

If no authorized evidence is reachable, report `WAIT` and the missing evidence. A failed observation is not a failed training run.

## Per-Round Check

Use the project's authoritative receipts and logs. Read W&B only if authorized; configuration alone is not permission. Assess available signals and mark missing ones unassessed:

- Training loss trend over recent checkpoints or steps.
- Eval metrics and whether they improve, flatten, or degrade against baseline.
- NaN or Inf in loss, gradients, activations, or logged metrics.
- Sudden loss spikes, divergence, or repeated failed evaluations.
- Learning rate schedule behavior.
- Gradient norm, if logged.
- Plateau patterns that suggest the run is no longer useful.

For a requested detailed report, adapt this example. Respect quiet monitoring and exception-only reporting:

```text
## Training Check - <local timestamp>

- Data source: native_receipt | log | authorized_wandb | unreachable
- Run: <wandb run or training identifier>
- Recent metrics: <loss/eval/lr/grad summary>
- Anomalies: <NaN/Inf/spike/divergence/plateau findings>
- Evidence: <WandB URL, log lines, metric values, or files inspected>
- Decision: CONTINUE | WAIT | STOP
- Reason: <why this decision is justified>
- Next check: <only if actually scheduled; otherwise omit>
```

Use the decisions as follows:

| Decision | Meaning | Action |
|----------|---------|--------|
| `CONTINUE` | Training looks healthy. | Leave it running. |
| `WAIT` | Evidence is inconclusive or unreachable. | Name the missing evidence; don't infer failure. |
| `STOP` | Sustained evidence suggests stopping. | Recommendation only; apply the authorization check below. |

## Stop Behavior

Distinguish **recommending `STOP`** from **executing `STOP`**:

- Only terminate a running process/job when stopping has been explicitly authorized by the user or by an active enclosing run contract (`stop_command` / approved autonomous stop policy). Otherwise, report `Decision: STOP` with exact evidence and the ready-to-run stop command, and wait for confirmation.
- When authorized to stop:
  - Run `stop_command` if provided, or use the host/project's appropriate stop action (honoring `~/.codex/ops/hosts/` and never killing unattributed processes).
  - Save evidence: WandB URL, key metrics, relevant log snippets, files inspected, and the reason for stopping.
  - Append a project note for debugging and future analysis.
  - Output `FINAL_SUMMARY` and end the monitoring loop.

Never stop on the first sign of ordinary metric noise. Look for sustained trends, hard failures, or clear divergence. Always preserve enough evidence for a later agent or human to understand why the run was stopped.

## Authorized ongoing monitoring only

Use the existing monitor. Time observations to the next informative checkpoint within the agreed cadence. Confirm recovery against fresh, run-bound evidence. Do not promise a future check without a working trigger.
