# Template: Method Comparison Pseudocode Grid

## Shared Notation

Define notation once and reuse it in every method box.

```text
x_i    current input / problem
ŷ_i    predicted answer
M_i    memory / context / cheatsheet after step i
R_i    retrieved rules / examples / evidence
E_i    evaluator or verifier feedback
Gen    generator / solver model
Ret    retriever
Cur    curator / updater
Gate   acceptance or regression gate
```

## Box 1: Baseline

```text
for i in [1,...,n] do
    ŷ_i = Gen(x_i)                    ▷ Solution generation
end for
```

## Box 2: Static Context

```text
M = fixed_context
for i in [1,...,n] do
    ŷ_i = Gen(x_i, M)                 ▷ Solution generation with fixed context
end for
```

## Box 3: Full History

```text
for i in [1,...,n] do
    M_i = Concat({(x_j, ŷ_j)}_{j<i})   ▷ Append full history
    ŷ_i = Gen(x_i, M_i)               ▷ Solution generation
end for
```

## Box 4: Dynamic Retrieval

```text
for i in [1,...,n] do
    R_i = Ret(x_i, {(x_j, ŷ_j)}_{j<i}, k) ▷ Retrieval
    M_i = R_i                             ▷ Memory contains selected examples
    ŷ_i = Gen(x_i, M_i)                   ▷ Solution generation
end for
```

## Box 5: Curated Memory

```text
M_0 <- empty
for i in [1,...,n] do
    ŷ_i = Gen(x_i, M_{i-1})           ▷ Solution generation
    M_i = Cur(M_{i-1}, x_i, ŷ_i)      ▷ Memory curation
end for
```

## Box 6: Verifier-Gated Curated Memory

```text
M_0 <- typed seed memory
for i in [1,...,n] do
    R_i = Ret(x_i, M_{i-1}, k)        ▷ Retrieval
    ŷ_i = Gen(x_i, R_i)              ▷ Solution generation
    E_i = Verify(x_i, ŷ_i)           ▷ Verification
    Δ_i = Cur(M_{i-1}, x_i, ŷ_i, E_i)▷ Patch proposal
    M_i = Gate(M_{i-1}, Δ_i, E_i)    ▷ Acceptance / rollback
end for
```

## Caption Template

```text
Algorithmic comparison of {METHOD_FAMILY}. All methods solve a sequence of
queries x_i using the same generator/solver interface, but differ in how they
construct, retrieve, curate, and validate memory M_i. Gray annotations mark the
semantic role of each line. Our method adds {KEY_MODULES}, making the difference
from {BASELINES} explicit at the algorithmic level.
```
