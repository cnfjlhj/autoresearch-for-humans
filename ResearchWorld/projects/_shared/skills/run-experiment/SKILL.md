---
name: "run-experiment"
description: "Use for authorized local or remote experiment launch, deployment, recovery or continued execution. 安排实验、跑实验、部署训练、断点续跑、接着跑完已批矩阵、长程自主科研、按预算推进多轮实验。Progress only → monitor-experiment; planning only → experiment-plan."
---

# Run Experiment

Start from the requested action. For status alone use `monitor-experiment` read-only. Neither a plan nor a successful preflight grants launch authority.

## Choose the next action

Read the active project's `AGENTS.md` and the protocol or run record it names. Reuse the existing command, environment, output location and completion evidence. For a short local run, the approved command, its exit status and checked output may suffice. No registration, background watcher or extra ledger is required.

Use the project’s native launcher, receipts and handoff over generic examples below. If a project forbids file/mutex locks, including owner, queue or watcher substitutes; skip lock-dependent paths and auxiliary hash gates there. Follow the project’s minimal lock-free route, not the generic setup and launch templates. For explicitly authorized multi-stage, adaptive or autonomous campaigns, read [`research-pipeline`](../research-pipeline/SKILL.md) on demand (`projects/_shared/skills/research-pipeline/SKILL.md` under ResearchWorld if hidden); one launch does not authorize a campaign.

**Current scope controls every dispatch.** Honor pauses and stops over prior approvals until explicitly lifted. Reconcile live ownership, durable updates, pending outputs and cumulative charges (including failures). If the route, authorization or capacity is unclear, withhold that dispatch, check approved sources and ask only for unresolved decisions. Continue independent authorized work with separate capacity and sufficient verified allowance.

- **Unknown is not uncommitted.** Actively cross-check the bound scheduler/worker and project receipts read-only via `monitor-experiment`. While uncertain, do not retry, remap or reuse the affected resources. If blocked, give the checks made, missing evidence, responsible party and next trigger.
- **Committed**: do not repeat work or reset charges. **Unfinished, no live owner**: within recovery authority, isolate the cause, make the smallest necessary repair and resume the first unfinished action after pre-flight. Preserve scientific configuration, optimizer, sampler and other required state. Do not weaken the protocol or choose for the experimental Scientist to bypass a failure.

## Before dispatch

For remote work check `~/.codex/ops/hosts/README.md`, the matching host card and `~/.codex/resources/compute-route.md`. Resolve conflicts before dispatch. Follow the active `ssh-skill` for SSH and transfers (Pi defaults to v4; use legacy only for its documented compatibility cases). Never change transport to replay an uncertain operation.

Reuse verified runtime evidence when the interpreter/image, dependencies, hardware and scope still match. A spec hash identifies a recipe, not the installed state. For new, changed or uncertain environments, use the smallest relevant authorized backend check, not import alone. Consult [compute-env-contract](../shared-references/compute-env-contract.md) only then (canonical: `projects/_shared/skills/shared-references/compute-env-contract.md`). Missing notes, hash drift or prose edits do not require a new ledger, install or rebuild.

### Model API experiments: scheduling and recovery

Apply within the approved run and provider limits, not as authority to launch, spend, or resume. Before scaling, set per-stage deadlines, output limits, maximum attempts and a cumulative wall-time/token/cost budget including failed attempts. Check SDK retries so nested loops cannot multiply requests. Keep the following distinctions:

- **Throughput:** separate maximum in-flight calls from start rate and provider-wide quotas. Schedule independent requests concurrently where allowed; serialize dependent steps and keep the archive single-writer. Reuse a bounded, versioned embedding worker/cache for repeated queries when feasible. Verify actual overlap, queue vs service latency, throttling and valid results per hour on representative work before raising concurrency. Back off or isolate an unhealthy route; do not silently swap models.
- **Before dispatch:** persist a logical operation ID, input/version fingerprint and unique attempt ID. Bind response IDs and downstream side effects to the operation. Record timings, finish reason, usage (missing is unknown), and terminal status without secrets. A repeated response is not an independent sample.
- **Transient failures:** retry only an authorized, unambiguously retryable operation (e.g. confirmed no execution or documented end-to-end idempotency). Honor `Retry-After`, use bounded exponential backoff with jitter and stop on repeated failures or exhausted allowance. A timeout, disconnect, 429 or 5xx alone does not establish non-execution. Reconcile unknowns first; never replay an uncertain physical action or update.
- **Truncation / invalid output:** inspect the actual terminal reason even after HTTP 200. Preserve the original; never execute partial output, retry a valid poor result, or score a technical failure as model incapability. Only use a predeclared, bounded correction path. Changes to budgets, prompts or visible evidence that affect comparability need a separate protocol/version. Reuse confirmed receipts and resume only missing work under the authorization above.

### Resource checks for the selected backend

Check live device **and process** ownership before allocating accelerators. Parallel jobs need separate authorized capacity. Low HBM or an idle sample does not release a device during evaluation, CPU/I/O or handoff.

- Standalone NVIDIA: `nvidia-smi` plus worker identity. Ascend: `npu-smi info`, live owners, fixed groups and shared-volume writer isolation. Follow project fairness rules.
- Slurm: check the allocation and owner (`squeue`/`sinfo`); use `sbatch`/`srun`, never heavy work on login nodes.
- For long jobs use the host's recoverable mechanism and logs. Do not add a second scheduler or polling loop.

### Code transfer only if needed

Use an explicit allowlist of regular files relative to the project root, including nested modules and resolved non-secret configuration. Do not list directories, wildcards, absolute paths, parent traversal, symlinks, datasets, checkpoints or credentials. Adapt and review the file list; first preview into an existing empty **local** staging directory:

```bash
set -euo pipefail
cd -- "$PROJECT_DIR"
manifest=$(mktemp)
trap 'rm -f -- "$manifest"' EXIT
printf '%s\n' train.py pkg/model.py config/resolved.yaml > "$manifest"
rsync --dry-run --itemize-changes --times --files-from="$manifest" -- ./ "$LOCAL_STAGE/"
```

This preserves listed subpaths without selecting siblings. Only after the exact files, contents, hashes, approved host and destination are reviewed may the same manifest be used with an authorized transfer. A remote dry-run is still a remote operation; verify the transfer at the actual run directory using the project’s approved integrity checks (hashes where allowed).

If the project uses a Git sync workflow, follow the user's and repository's explicit Git approval rules: **never run `git add -A` or auto-push without explicit authorization**. Pull on remote only after the user-approved commit/push is confirmed.

### Optional tracking

Use W&B only for an authorized run and destination. Reuse existing instrumentation; add metrics only if requested. `wandb: true` does not authorize credentials or uploads. Never put keys in commands or project files.

### Standalone launch example — only without equivalent project receipts

Use the native launcher first. For a compatible standalone fallback, use an authorized SSH/screen/tmux route and the actual project entrypoint. Activate the approved environment and device allocation first. Run the following **Bash body on the execution host**, not on the controller in place of a remote worker. For Slurm, put equivalent receipts inside the job allocation. Adapt the script and input manifest to the project:

```bash
set -euo pipefail
[[ "$PROJECT_DIR" == /* && "$RUN_ID" =~ ^[A-Za-z0-9][A-Za-z0-9_.-]*$ ]] || exit 2
cd -- "$PROJECT_DIR"
umask 077
mkdir -p -- runs
d="runs/$RUN_ID"
mkdir -- "$d"                      # refuse stale/colliding runs
export RUN_ID WANDB_MODE=disabled    # explicit tracking opt-in is separate
printf 'run=%s\nhost=%s\ncwd=%s\n' "$RUN_ID" "$(hostname)" "$PWD" > "$d/launch.txt"
sha256sum -- train.py pkg/model.py config/resolved.yaml > "$d/input.sha256"
set +e
(
  # Linux: exec preserves the recorded PID and start ticks. This is a
  # pre-exec identity, not proof of successful startup or completion.
  pid=$BASHPID
  if [[ -r /proc/$pid/stat ]]; then
    IFS= read -r stat < "/proc/$pid/stat" || exit 1
    read -ra fields <<< "${stat##*) }"
    printf 'run=%s\npid=%s\nuid=%s\nstart_ticks=%s\n' \
      "$RUN_ID" "$pid" "$EUID" "${fields[19]}" > "$d/worker.tmp" || exit 1
    mv -- "$d/worker.tmp" "$d/worker.txt" || exit 1
  fi
  exec python3 train.py --config config/resolved.yaml
) 2>&1 | tee "$d/train.log"
rc=("${PIPESTATUS[@]}")            # capture BOTH statuses immediately
set -e
printf 'run=%s\nworker_exit=%d\ntee_exit=%d\n' "$RUN_ID" "${rc[0]}" "${rc[1]}" > "$d/exit.tmp"
mv -- "$d/exit.tmp" "$d/exit.txt"
(( rc[0] == 0 )) || exit "${rc[0]}"
exit "${rc[1]}"
```

An interrupted or missing worker receipt is UNKNOWN, not a successful launch or permission to retry. A scheduler submission exit code is not the worker's exit code.

For a compatible local run select the approved CPU/CUDA/MPS environment. Preserve the worker status independently of `tee`.

## Verify the requested outcome

Distinguish **submitted**, **session observed**, **verified worker active**, **worker exited (code)** and **artifacts verified**. Verify host + PID + start ticks + UID and this run's command/output binding, or the scheduler job identity, owner and run binding. Screen names, device activity, latest files and a watchdog PID are not worker ownership. `watchdog.py --status` exposes cached observations with timestamps and UNKNOWN ownership/outcome, not completion or a kill/retry authorization. Verify run-specific outputs and input/config identity (hashes where allowed) before treating a zero exit receipt as a valid measurement.

For authorized ongoing work, leave healthy workers alone. At a verified successful segment end, dispatch the next ready approved step promptly once pre-flight confirms no queued or active successor. Follow through to fresh evidence of actual progress (e.g. a new clean round or verified successor output) or a verified terminal receipt and artifacts. Neither submission nor a handoff message proves recovery. If still waiting, use an existing completion trigger or a bounded recheck. If blocked, report the pending check and its owner. Never imply unattended monitoring without a verified mechanism.

Report the command without secrets, allocation, run identity, progress or exit, and evidence location. Include timing if known. Keep results in the conversation unless the exact notification destination and payload are authorized. Send `experiment_done` only for verified completion.

## Only for the requested cloud backend

Do not silently switch providers. Resolve missing configuration or an unreachable instance before retrying.

- **Vast.ai:** confirm instance ID, reachability, workdir, mounted data/checkpoints, hourly cost, expected duration and cleanup owner before launching. For `auto_destroy`, prepare cleanup instructions. Destroy only the exact authorized instance after verified exit and successful durable preservation of results, logs and checkpoints. A flag alone is not permission; stop on any copy failure.
- **Modal:** verify app/function, image dependencies, required secrets, timeout, volumes and durable output path before `modal run <module_or_app>.py -- <args>`. Preserve configuration errors and resolve them before retrying.
