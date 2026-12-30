# Usage Notes: Algorithmic Comparison Grid

## Practical Rules

1. Keep all boxes small. If one box needs more than 6-8 lines, abstract a helper.
2. Do not change variable names between methods unless the object is genuinely different.
3. Use line-level annotations for mechanism roles, not implementation details.
4. Use colors sparingly: one color family per conceptual method family.
5. If the proposed method has many modules, compare against 3-5 carefully chosen baselines rather than every possible method.
6. Put definitions and caveats in the caption, not inside the boxes.

## Common Mistakes

- Making the proposed method box much more detailed than baselines, creating unfair visual complexity.
- Using different notation for each method, which destroys comparability.
- Turning the figure into a result table; keep results separate.
- Overloading colors with too many meanings.
- Showing implementation functions instead of conceptual modules.

## ResearchWorld Reuse Notes

Good targets:

- paper method figures;
- proposal slides;
- related-work positioning diagrams;
- ablation setup diagrams;
- rebuttal figures explaining how a method differs from baselines.

For EquationalCheatsheet specifically, use this to show the transition:

```text
static cheatsheet -> dynamic memory -> ACE playbook -> MCE skill evolution -> verifier-gated typed equational memory
```
