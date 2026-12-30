# Cross-Family / Optional DeepSeek Reviewer Routing

Use an optional second-opinion adversarial proof review only when the user explicitly requests it in `proof-orchestrator`. The main controller gathers context, writes the brief, invokes an authorized cross-family reviewer route, validates the response, and produces the final audit.

## Preferred Route: Host-Configured Cross-Family Reviewer

Resolve an available cross-family reviewer through [`../../shared-references/reviewer-routing.md`](../../shared-references/reviewer-routing.md) (for example, a configured DeepSeek or non-executor cross-family model/CLI/MCP bridge on the active host). Note that legacy ARIS `llm-chat` MCP setups are retired and not installed by default on this workspace.

**Fail-closed model verification (critical):**
- Before recording any external response as cross-family or DeepSeek evidence, **verify the actual provider and model returned** by the bridge or CLI.
- If a generic bridge silently falls back to a same-family model or returns `unknown`, mark the run `EXTERNAL_REVIEW_BLOCKED` (or `DEEPSEEK_REVIEW_BLOCKED` when DeepSeek was specifically requested) and record what actually answered — never mislabel a same-family fallback as cross-family evidence.
- Never expose, prompt for, or write API keys inside the repository. If the requested external route is unavailable or unconfigured, report it as blocked or use the local fallback below.

## Fallback Route: Local Audit

If no cross-family reviewer route is available, do not improvise credentials, install unrequested software, or run an undeclared wrapper. Report the external route as blocked. A local audit may still identify issues, but it must be labeled `local-executor-fallback` (or `local-codex-fallback`) with `review_independence: none`, and cannot satisfy an independent cross-family acceptance gate.

## Reviewer Prompt Template

```text
ROLE:
You are an adversarial mathematical proof reviewer. Find false statements,
hidden assumptions, missing side conditions, illegal interchanges, quantifier
errors, and counterexamples. Prefer an honest blocker over a plausible repair.

TASK:
Audit the target proof below. Do not edit source files. Return a structured
proof audit.

OUTPUT FORMAT:
- Verdict: PASS | WARN | FAIL | BLOCKED | NOT_APPLICABLE
- Claim status: PROVABLE AS STATED | PROVABLE AFTER WEAKENING / EXTRA ASSUMPTION | NOT CURRENTLY JUSTIFIED
- Claim restatement
- Obligation ledger
- Issues, each with severity, category, location, claimed step, problem,
  counterexample status, downstream effect, and minimal repair
- Counterexample pass
- Remaining risks

MANDATORY CHECKS:
Use the taxonomy and side-condition checklist from
references/proof-audit-rubric.md.

TARGET PROOF:
<insert exact proof content and source locations>
```

## Response Validation

After the external reviewer returns:

1. Confirm the output follows the requested issue schema.
2. Check that every fatal or critical issue cites an exact source location or a clearly identifiable proof step.
3. Verify any claimed counterexample algebraically (e.g., via `sympy`) before calling it found; otherwise relabel it as a candidate.
4. Preserve substantive critiques, correct output-format errors, and attach local source line numbers when available.
5. If the response is empty, truncated, or generic, retry once in a fresh reviewer session; if still unusable, mark the audit `ERROR` or `BLOCKED`.
