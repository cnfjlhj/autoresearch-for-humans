# Compute Environment Contract

> One declarative spec for the intended environment; per-provider knowledge for
> how it gets built HERE; a content-hash ledger so "did the intended recipe change?" has a
> mechanical answer; and a three-tier validation ladder whose top tier is a
> fresh agent following the skill's own doc verbatim. Adapted from Anthropic's
> Claude Science `compute-env-setup` skill (Apache-2.0); de-coupled from its
> proprietary `host.*` runtime — everything here runs on plain bash + SSH +
> subagents.

Verify the software stack, model or data location and resource allocation that
matter to this run. An import alone may miss a kernel or loader failure.

Use the project's authoritative environment and validation records when they
already exist. This is a reference for environment setup or a material runtime
uncertainty, not a mandatory new ledger or preflight on every experiment.

## 1. Provider shapes — recognize, don't choose

You are rarely choosing a shape; you are recognizing which one this provider
already is. The shape determines what "build", "register", and "resolve" mean.

| Shape | ARIS examples | Build = | Env name resolves to |
|---|---|---|---|
| **Direct SSH host** (conda/venv) | personal GPU boxes, lab servers | YOU are the renderer: `conda create -n <name> python=<X>`, then run `pip_phases` in order | the conda env name itself (`conda run -n <name> …`) |
| **Scheduler cluster** (Slurm/PBS; Qizhi-like platforms) | `/qzcli` targets | `module load` or a container image built OFF-cluster and pulled (compute nodes often have **no internet** — pre-stage everything) | scheduler directives + container path in shared scratch (mind purge windows) |
| **Managed API** (serverless) | `/serverless-modal`, Vast.ai templates | the provider's image definition (Modal `Image`, Vast template) — render the same spec into it | the provider's opaque image ref, recorded in the ledger |

## 2. The declarative spec (write WHAT once; render per provider)

```yaml
# Example NVIDIA/CUDA env-spec; use the actual backend (including NPU/CPU)
base:        "cuda12.8 + python3.10"      # FROM-image / conda create versions
system_pkgs: [git, tmux]                  # apt in a container; conda-forge subset on no-root hosts
pip_phases:                               # ORDERED list of lists — each inner list = ONE pip call
  - [torch==2.8.0]                        #   phase 1 first, so later packages
  - [flash-attn --no-build-isolation]     #   can't drag torch to a wrong wheel
  - [transformers, peft, accelerate]
env:         {HF_ENDPOINT: "...", OMP_NUM_THREADS: "<tier.cpus>"}
run_commands: []                          # escape-hatch shell (RUN / %post / plain SSH)
weight_dirs: {chai: {path: /scratch/weights/chai, source: "tool's own loader", gated: false}}
smoke:                                    # probes inside the resolved backend
  import_names: [torch, flash_attn]
  gpu_tests:                              # each = {cmd, expect}; expect is the witness regex
    - cmd: "python -c 'import torch;torch.manual_seed(0);x=torch.randn(8,8,device=\"cuda\");print(\"WITNESS\", (x@x).shape, torch.cuda.get_device_name())'"
      expect: "^WITNESS torch.Size"
  cli_checks:   [nvidia-smi]
```

- **`pip_phases` ordering IS the fix** for every "package A drags B to the
  wrong version" problem: each phase is its own pip invocation, and pip leaves
  an already-satisfied requirement alone unless asked to upgrade. Pin the
  fought-over package in an EARLIER phase than the fighter.
- A clean spec renders unchanged through every renderer. If you find yourself
  adding a field only one backend understands, that field belongs in the
  provider's ledger entry, not the spec.
- **Weights**: small (<~500 MB) and read by every job → bake into the env at
  build time. Large with a cache env var → persistent scratch + point the var
  there. Populate with the **tool's own loader** (hand-curled layouts miss
  marker files), then verify from the tool's perspective: run the real
  entrypoint once against the staged dir and `du -sh` every subdir — 0 B means
  a swallowed download error.

## 3. The environment ledger (content-hash = recipe identity)

For providers using this ledger, reuse `.aris/compute/<provider>.md` or the
project's existing server-notes file. One block per env, keyed by a content
hash of the spec, computed over an EXACT canonical form so two agents can
never hash the same spec differently: parse the spec file, re-serialize as
JSON with sorted keys and no whitespace, sha256, first 8 hex chars —

```bash
# spec stored as YAML (env-spec.yaml); requires PyYAML. If PyYAML is absent,
# store the spec as JSON instead and drop the yaml import — same pipeline.
python3 -c 'import sys,json,hashlib,yaml; \
s=json.dumps(yaml.safe_load(open(sys.argv[1])),sort_keys=True,separators=(",",":")); \
print(hashlib.sha256(s.encode()).hexdigest()[:8])' env-spec.yaml
```

Key order, comments, indentation, and trailing whitespace in the source file
do NOT affect the hash — only the parsed content does:

```
### env: dllm@a3f9c2e1
how: conda env "dllm" on <host>            # or: modal image ref / .sif path + partition
tier: {cpus: 8, mem_gib: 64, gpus: 1}
weights: HF_HOME=/scratch/hf (24 GB; purge-window 30d)
validated: 2026-07-02 (witness + agent-follows-doc clean)
gotcha: <any diagnosis-table row hit on THIS provider>
```

**A spec hash identifies the recipe, not the installed environment.** In
particular, another run can change packages in a mutable environment while the
spec stays unchanged. A matching hash is a candidate for warm reuse; reuse
existing runtime evidence only when the actual resolved interpreter or image,
relevant dependencies, hardware and validation scope still match. If identity
or freshness is uncertain, check only the dependency or real execution path
that matters (prefer the project's native check). If evidence is unavailable,
state the gap rather than declaring readiness. A changed hash means the old
record alone cannot establish the new recipe; compare with existing environments
and reconcile the difference before deciding whether an authorized rebuild is
needed. Neither a hash mismatch nor a missing ledger authorizes environment
changes. Do not add auxiliary hash gates where project policy prohibits them.

Note `.aris/` is
gitignored by convention — the ledger is **project-local and uncommitted** by
default (like `.aris/traces/`). If you want committed, git-blameable history,
keep the ledger blocks in the project's tracked server-notes file instead;
the block format is the contract, not the path.

## 4. Validation — three tiers; the gap between them is where debugging lives

1. **Import works** — `python -c "import <pkg>"` exits 0. Necessary, cheap,
   catches almost nothing interesting.
2. **Kernel-dispatch witness** — a tiny SEEDED forward pass that prints a
   sentinel line (output shape + device name + non-emptiness). Catches "torch
   sees the GPU but the kernel was compiled for an older SM", "the compiled
   extension's `.so` isn't on the loader path", "inference writes to a
   read-only cache". Use the project's backend-appropriate witness (e.g.,
   CUDA, Ascend NPU or CPU as applicable); record the command and expected
   observation when the contract is used. Reuse verified equivalent evidence
   on an unchanged, verified environment; run a relevant witness for a new or
   materially changed environment before asserting readiness.
3. **Agent-follows-doc** — for a consequential environment or invocation
   change, an independent check can expose missing flags, weights or setup
   steps. When warranted and authorized, have a fresh agent follow the
   documented invocation without hidden fixes and report discrepancies.
   Use only an approved, safe test command. Do not replay a live operation.
   A prose edit alone does not require this check. Report it as untested if
   unavailable.

## 5. Diagnosis table (symptom → layer → fix)

When a documented invocation fails, don't patch reflexively — ask which LAYER
is wrong: spec, build, weights, resolution, or doc. Grep-able rows (container
rows apply only to container shapes):

| Symptom | Layer | Fix |
|---|---|---|
| `no kernel image is available for execution` | build/spec | torch compiled for older SM than this GPU — record `sm_range` in the ledger and route jobs; rebuild only if no compatible hardware |
| `ModuleNotFoundError` for a package not in the spec | spec | a `--no-deps` install skipped a runtime dep — read the package's `pyproject.toml` and add an explicit phase |
| Wrong torch/numpy version after install | spec | a later package's pin won — add a `force-reinstall --no-deps` snap-back phase after it |
| `ImportError: libfoo.so: cannot open shared object` | build | compiled `.so` not on loader path — `find` it, add its dir to `LD_LIBRARY_PATH` |
| Tool re-downloads despite populated weights | weights | `du -sh $CACHE_VAR` first: 0 B = swallowed error; non-zero = tool checks a marker file, stage that too |
| `OSError: Read-only file system` under cache var | weights (container) | tool writes locks next to weights on an RO mount — symlink blobs into writable `/tmp` cache |
| 80-way thread storm on a 4-CPU allocation | exec | `os.cpu_count()` returns the HOST's cores — export `OMP/MKL/OPENBLAS_NUM_THREADS=<tier.cpus>` on every backend |
| First job slow, every later job equally slow | build | expensive precompute runs at job time in a non-persistent workdir — run it once at build time |
| Job COMPLETED but output dir empty | exec | the wrapper writing the completion marker never ran — often `#!/bin/bash` on a runtime that only ships `/bin/sh` |

Treat these as hypotheses. Confirm the cause before changing a working
installation. When authorized, record a reusable fix in the existing project
or provider notes; do not open a second ledger.

Attribution: the spec/ledger/three-tier-validation design is adapted from
Anthropic's Claude Science `compute-env-setup` skill ([Apache-2.0](../../../../../LICENSES/Apache-2.0.txt), re-hosted by
HughYau/AcademicForge); this document ports it off the proprietary `host.*`
runtime onto plain bash + SSH + fresh reviewer subagents.
