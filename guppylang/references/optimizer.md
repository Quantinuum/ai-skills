# Optimizer Reference

## Overview

Guppy runs a set of TKET compiler passes whenever you call `compile()`,
`compile_function()`, or `emulator()`. These clean up compiler artifacts and may
simplify both classical and quantum operations.

`with_opt_level()` (or the `with_minimal_opt()` shorthand) selects a different level,
and `with_optimization()` appends your own HUGR passes. Both return an
`OptimizerInstance` that you chain before the terminal `compile()` / `emulator()` call.

```python
from guppylang import guppy, OptimizationLevel

package = main.with_opt_level(OptimizationLevel.Classical).compile()
```

`OptimizationLevel` is exported from the top-level `guppylang` package;
`OptimizerInstance` lives in `guppylang.optimizer`.

## Quick Reference

| Call | Effect |
|------|--------|
| `f.compile()` | Compile an entrypoint at `Default` level |
| `f.with_opt_level(level)` | Returns `OptimizerInstance` at the given level |
| `f.with_minimal_opt()` | Shorthand for `with_opt_level(OptimizationLevel.Minimal)` |
| `.with_optimization(pass_)` | Append a HUGR `ComposablePass`; chainable |
| `.compile()` / `.compile_entrypoint()` | Compile an entrypoint with the configured passes |
| `.compile_function()` | Compile a (non-entrypoint) function |
| `.emulator(n_qubits=...)` | Build an emulator with the configured passes |
| `level.passes()` | Inspect the list of passes a level runs |

## Optimization levels

| Level | Runs | Use it when |
|-------|------|-------------|
| `OptimizationLevel.Default` | `Normalize` + `PytketHugrPass` wrapping `RemoveRedundancies` | Standard classical and quantum cleanup |
| `OptimizationLevel.Classical` | `Normalize` only | You need the **exact** quantum operations from your source, but don't mind simplified classical control flow |
| `OptimizationLevel.Minimal` | nothing (only structural rewrites needed for executable output) | Low-level program analysis, or you want full control over the pass pipeline |

`Default` is what `compile()` and `emulator()` use when you don't say otherwise. It
may apply both classical and quantum optimizations, but it **never changes the
program's gateset**.

You can inspect exactly what a level runs:

```python
>>> OptimizationLevel.Default.passes()
[Normalize, PytketHugrPass]
>>> OptimizationLevel.Classical.passes()
[Normalize]
>>> OptimizationLevel.Minimal.passes()
[]
```

The specific passes at each level are documented as current behaviour and **may change
in future versions** — don't depend on the exact list. Since `guppylang 1.2.3`,
Guppy also recomputes the set of used HUGR extensions after optimization passes
finish so eliminated extensions do not remain in package metadata.

## Seeing the difference

Take a program with a redundant self-inverse pair and a constant-foldable branch:

```python
@guppy
def main() -> None:
    q = qubit()
    h(q)
    h(q)                    # redundant with the line above
    if measure(q).read():
        output("result", 2 + 2)
    else:
        output("result", 3 + 3)
```

Run [example 15](../examples/15_optimizer.py) to compare serialized sizes in your
installed release. Package size is a diagnostic, not a performance estimate.
`Classical` preserves the quantum operations; `Default` can cancel `h; h`.
Do not rely on historical byte counts or fixed size ratios across releases.

## Custom passes

`with_optimization()` accepts any HUGR `ComposablePass`. Passes run **after** the ones
supplied by the selected level, in the order added:

```python
from tket.passes import InlineFunctions

package = main.with_minimal_opt().with_optimization(InlineFunctions()).compile()

package = (
    main.with_opt_level(OptimizationLevel.Classical)
    .with_optimization(first_pass)
    .with_optimization(second_pass)
    .compile()
)
```

Starting from `with_minimal_opt()` is the usual choice when you want the pipeline to
be exactly what you specified. Always call `.with_opt_level(...)` or
`.with_minimal_opt()` before `.with_optimization(...)` — `GuppyFunctionDefinition`
does not expose `.with_optimization` directly.

### PauliGraphResynthesis and TODD T-gate optimization (`tket 0.15.18`)

On **Nexus Developer Platform v26.2** (`guppylang==1.2.5`, `tket==0.15.18`),
`tket.passes.PauliGraphResynthesis` folds commuting Pauli rotations and
resynthesizes straight-line quantum regions (such as loops unrolled with
`@guppy.comptime`):

```python
from tket.passes import PauliGraphResynthesis

# Phase folding + greedy 2-qubit gate reduction across full entrypoints:
package = (
    main.with_opt_level(OptimizationLevel.Default)
    .with_optimization(PauliGraphResynthesis())
    .compile()
)
```

Optional keyword parameters include `window_size`, `pool_size`, `top_up_size`,
`seed`, `parallel_mode`, `t_optimization: bool = False`, and
`ancilla_budget: int | None = None`.

When `t_optimization=True`, `PauliGraphResynthesis` runs TODD-based T-count
reduction on Clifford + T regions:

```python
from guppylang.library import link_name

@guppy
@link_name("clifford_t_layer")
def clifford_t_layer(q0: qubit, q1: qubit, q2: qubit) -> None:
    h(q2)
    t(q0)
    cx(q0, q1)
    tdg(q1)
    cx(q0, q1)
    t(q1)
    cx(q1, q2)
    t(q2)
    cx(q1, q2)
    h(q2)

fn_pkg = (
    clifford_t_layer.with_opt_level(OptimizationLevel.Default)
    .with_optimization(PauliGraphResynthesis(t_optimization=True, ancilla_budget=0))
    .compile_function()
)
```

**Unitary / no-black-box constraint for `t_optimization=True`:** TODD
T-optimization raises `tket.PauliGraphResynthesisError` if the region contains
any black-box operations. Non-unitary ops (`qubit()`, `measure`, `output`) **and**
runtime Guppy array indexing (`qs[i]`, which emits array-borrow/panic nodes)
count as black boxes — apply `t_optimization=True` to a unitary Clifford + T
subroutine taking scalar `qubit` arguments (or unrolled in `@guppy.comptime`) and
compile with `.compile_function()`.

To **emulate** a `t_optimization=True` subroutine inside a full program, do not pass
a `.compile_function()` package to `emulator(libs=[...])` (which expects a module-root
`GuppyLibrary` package and raises `HugrLinkingError`). Instead, compile a
`GuppyLibrary`, run the pass in place on `lib_pkg.modules[0]`, and link via `libs=[lib_pkg]`:

```python
from guppylang.library import GuppyLibrary

lib = GuppyLibrary.from_members(clifford_t_layer)
lib_pkg = lib.compile()
PauliGraphResynthesis(t_optimization=True, ancilla_budget=0).run(
    lib_pkg.modules[0], inplace=True
)

@guppy.declare
@link_name("clifford_t_layer")
def clifford_t_decl(q0: qubit, q1: qubit, q2: qubit) -> None: ...
# Call clifford_t_decl(...) inside a @guppy entrypoint, then emulator(n_qubits=3, libs=[lib_pkg])
```

For direct entrypoint chaining (`.with_optimization(PauliGraphResynthesis()).emulator(n_qubits=...)`),
leave `t_optimization=False` — it still folds commuting `T`/`Tdg` and Pauli-gadget phases across
entrypoints that allocate and measure qubits.

### Wrapping `pytket` passes with `PytketHugrPass`

Wrap `pytket.passes` objects with `tket.passes.PytketHugrPass`:

```python
from pytket.passes import CliffordSimp, KAKDecomposition
from tket.passes import PytketHugrPass

package = (
    main.with_opt_level(OptimizationLevel.Default)
    .with_optimization(PytketHugrPass(KAKDecomposition(), CliffordSimp()))
    .compile()
)
```

## Emulating with a chosen level

`OptimizerInstance.emulator()` takes the same arguments as the normal
`GuppyFunctionDefinition.emulator()`:

```python
sim = (
    main.with_opt_level(OptimizationLevel.Classical)
    .emulator(n_qubits=1)
    .with_shots(100)
)
results = list(sim.run().results)
```

Useful when you want emulator results to reflect the literal gate sequence you wrote —
`Classical` guarantees the same quantum operations as the source.

See `./emulator.md` for the basic Guppy-facing emulator workflow.

## Caveats

- **Rebasing still happens downstream.** Choosing a low optimization level does not
  prevent gate rebasing or other transformations later in the pipeline. Emulators and
  hardware targets may require a specific gateset regardless of your level.
- **Not a substitute for writing efficient programs.** The optimizer will not defer
  your measurements or reorder your loops. For real Helios speedups see
  `./helios_performance.md`.
- **`Default` never changes the gateset**, so it will not undo a deliberate choice of
  native gates.

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| `from guppylang.optimizer import OptimizationLevel` | Works, but the documented import is `from guppylang import OptimizationLevel` |
| Calling `with_opt_level()` after `compile()` | It's a builder — chain it *before* the terminal call |
| Expecting `Classical` to cancel redundant gates | By design it only touches classical operations |
| Relying on the exact pass list of a level | Documented as subject to change; pin your own passes with `with_optimization()` instead |

## Inlining hints (Guppy 1.1)

Import `inline` from `guppylang.decorator`, and put it **below** `@guppy`:

```python
from guppylang.decorator import inline

@guppy
@inline("best_effort")
def helper(q: qubit) -> None:
    h(q)
```

Use `"best_effort"` to request inlining or `"never"` to retain a call. This is
compiler metadata interpreted by relevant passes; minimal optimization does not
run an inliner simply because the annotation is present.

## Platform configuration and debug mode (Guppy 1.1)

```python
emu = (
    main.with_opt_level(OptimizationLevel.Classical)
    .with_target_platform("sol")
    .emulator(n_qubits=1)
)
# An explicit emulator platform overrides the configured target.
emu = main.with_target_platform("sol").emulator(n_qubits=1, platform="helios")
```

The target is the default **emulation** platform, not a hardware submission or a
promise that `compile()` rebases the program. With neither option, emulation uses
`"helios"`. Configure optimization and platform in either order.

`compile(debug_mode=True)` and `compile_function(debug_mode=True)` attach debug
information. For **emulator panic stack traces**, use:

```python
emu = main.with_minimal_opt().emulator(n_qubits=1, debug_mode=True)
```

Debug emulation with any optimization passes raises `EmulatorBuildError` in 1.1.
Do not append custom passes after `with_minimal_opt()` in this workflow. Changing
levels with `with_opt_level()` / `with_minimal_opt()` replaces previously configured
passes; adding `with_optimization()` appends to the current pipeline.

Even with minimal optimization, downstream platform lowering can rebase the
emitted gates. Inspect [emulator traces](emulator.md#public-analysis-apis) when
the executed gate stream matters.
