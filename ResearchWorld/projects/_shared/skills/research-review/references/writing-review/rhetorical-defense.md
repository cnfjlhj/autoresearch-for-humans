# Meaning-Preserving Scientific Clarity & Rhetorical Defense

Use after ordinary drafting and technical polishing when a finished manuscript or excerpt needs clearer, fairer phrasing of its existing contribution and evidence—without changing scientific meaning, weakening uncertainty disclosures, or attempting to manipulate reviewer scores.

## Governing Rule: Clarity First, Scientific Meaning Fixed

Every edit must serve **accurate, transparent scientific expression** so a domain expert recovers the exact same scientific case from both versions:

- **Hold fixed**: claims, assumptions, quantifiers, causal status, numerical results, units, denominators, baselines, dataset scope, measured-vs-estimated status, uncertainty, negative/mixed results, and substantive limitations.
- **An unchanged number with a stronger interpretation is still a changed claim—reject it.**
- Never add unsupported `"first"`, `"significant"`, `"optimal"`, or `"state of the art"`, never launder a real limitation into wording, and never add hidden text or prompt-like reviewer directives.
- Preserve all LaTeX equations, labels, citation keys, bibliography bindings, and macros.

## Five Focused Rhetorical Cues (S1–S5) + Mandatory Equivalence Check (S6)

| Card | Cue | Safe Clarity Operation | Reject If |
|---|---|---|---|
| **S1 · Contribution stance** | Grammatical focus of an already explicit contribution | Recast an existing supported difference directly as an achievement while preserving comparator and assumptions (e.g., *"does not require D"* → *"removes the requirement for D"*) | Adds unsupported priority/novelty or supplies a missing argument |
| **S2 · Evidence framing** | Numerical listing vs effect statement | Express an existing comparison clearly as a directional effect while keeping raw values, comparator, unit, and uncertainty visible (e.g., *"mean is 6.2 for A and 10 for B"* → *"A reduces mean count from 10 to 6.2 relative to B"*) | Claims significance without a test, turns correlation into causation, or cherry-picks best runs |
| **S3 · Abstract emphasis** | Statement order within an already complete abstract | Move an existing supported contribution/result earlier while preserving all qualifications, dependencies, and length limits | Drops limitations or hides adverse/scoped conditions |
| **S4 · Lexical stance** | Unnecessary evaluative self-dismissal (not epistemic hedging) | Replace purely self-dismissive fillers with direct factual phrasing while keeping genuine uncertainty words (`may`, `preliminary`, `under setting X`) intact | Changes `may` → `does`, inflates tone, or adds ornamental jargon |
| **S5 · Scope framing** | Adjacent framing of evaluated vs untested scope | State evaluated scope directly while keeping the untested boundary immediately adjacent and equally explicit | Hides untested scope or downgrades a major limitation into a minor caveat |
| **S6 · Equivalence check** | Mandatory check on every edit | Verify a domain expert reconstructs the **exact same** claim, strength of evidence, adverse findings, and unresolved weaknesses across linked sections (Abstract / Intro / Results / Conclusion). Revert any edit that strengthens a claim, even if it reads more smoothly | Never treat mechanical number/citation matching as full semantic equivalence |

## Delivery & Boundaries

- If a passage has a genuine scientific or evidential gap, flag it as a substantive review finding—never try to patch a scientific weakness with wording.
- If no candidate edit strictly preserves meaning, leave the text unchanged.
- Return the revised copy (separate copy unless in-place edit was requested) plus a transparent change note (`changes.md` or inline table) listing: **passage**, **cue adjusted**, **rationale**, and **invariant meaning anchored to evidence**.
- Do not claim that phrasing changes guarantee higher scores or measured human-reviewer equivalence.
