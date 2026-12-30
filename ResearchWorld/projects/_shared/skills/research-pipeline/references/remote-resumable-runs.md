# Remote & Long-Running Resumable Runs (ARIS Engineering Base)

Use this for an authorized asynchronous campaign or handoff, not a single progress query. The project owns execution and evidence. A short local `research_loop.py` is not a remote scheduler.

## Resume from evidence

1. **Observe.** Check the latest scope and pauses, project protocol and matching host policy. Use `monitor-experiment` to bind the run and segment to the actual worker or scheduler, last committed output, outstanding operations and cumulative charges. A prior session, heartbeat or phase label is not live evidence.
2. **Reconcile.** If the transport failed, look up the original operation before retrying. If a result was committed, accept it once; if ownership or outcome is unknown, cross-check read-only and hold the affected action. Never regenerate work just to fix a missing report.
3. **Continue.** Leave healthy work alone. Check whether a successor is queued, waiting or executing. With authority and verified capacity, use `run-experiment` or the native scheduler for the first confirmed missing action. Never use the disabled bundled `experiment-queue` executor. Keep independent approved work moving.
4. **Verify.** Look for new committed work from the successor, or a matching terminal receipt and expected artifacts. A controller exit, handoff message or alert acknowledgment alone is not recovery. Recheck outstanding issues even if no new alert fired.

For maintenance handoffs protect active work and unique data. Keep one research dispatcher; after handback recheck machine identity, occupancy and checkpoint. Reuse the existing handoff for unresolved issues, who owns them and what triggers the next check. Prefer native completion events to recurring polls.

## Optional compatibility tools

No registration or parallel state is required. Only consult `projects/_shared/tools/` for a specific gap. **Projects that forbid locks**, including substitute mutexes: use its native lock-free entry and receipts, not the state, iteration or local loop helpers.

- `run_state.py resume` reports a workflow phase, not a training checkpoint. `done` is not `accepted`; the legacy acceptance check assumes a Claude executor. Do not use it to certify a different executor.
- `iteration_log.py` counts reported findings, not worker progress. Neither a counter nor an external timer determines scientific merit or justifies interrupting a run.
- `watchdog.py` can observe sessions, NVIDIA devices or download sizes. Registering a name does not start a worker. `--status` returns cached observations, not liveness or completion. Unregister only your own authorized observation after reconciling exit and outputs.
- `evidence_check.py` can pre-check metric sources; verify the comparison and its scientific meaning separately.
