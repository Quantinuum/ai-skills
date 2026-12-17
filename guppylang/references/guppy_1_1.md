# Guppy 1.1 API guide

Historical guide for projects constrained to the 1.1 language line. For the
current skill target, see [guppy_1_2.md](guppy_1_2.md). The stable release used for
the original validation was
**guppylang 1.1.1**, released 2026-09-14; it includes the features announced in
1.1.0-rc0. Do not install that release candidate in preference to the stable patch.
Use Python 3.12 or later. For current Platform v26.2 environments, install via
`guppylang/requirements.txt` (`quantinuum-nexus~=26.2.0`) and record the
installed versions when validating or reproducing results.

## Choose the relevant reference

| Task | API and reference |
|---|---|
| Provide a better controlled or inverse implementation | `@guppy.unitary` with `__call__`, `daggered`, `controlled`, `ctrl_daggered`; [modifiers](modifiers.md) |
| Add constructors without custom `__init__` | `@guppy` above `@staticmethod`; [types and data](types_and_data.md) |
| Reverse arrays or extract classical elements | `reverse_in_place()`, `take()` / `put()`; [types and data](types_and_data.md) |
| Reverse a runtime range | `Range.__reversed__()` mutates the range; [control flow](functions_and_control_flow.md) |
| Guide inlining or select an emulation target | `@inline(...)`, `with_target_platform(...)`; [optimizer](optimizer.md) |
| Diagnose runtime panics | `with_minimal_opt().emulator(debug_mode=True)`; [emulator](emulator.md) |
| Collect local execution analysis | `with_trace()`, `with_metrics()`, result `traces()` / `circuits()` / `metrics()`; [emulator](emulator.md) |
| Reproduce older stochastic runs | `with_seed(seed, mode="legacy")`; [emulator](emulator.md) |
| Build from serialized HUGR | `EmulatorBuilder().build(package.to_bytes(), n_qubits=...)`, added in 1.1.1; [emulator](emulator.md) |

## Version boundaries and migration decisions

- The 1.0 ownership rules, lazy `Measurement.read()`, `output()`, protocol bounds,
  and automatic `control` / `dagger` modifiers still apply. Retain the
  [v0.x migration guide](migration_v1.md) for older programs.
- Custom implementations let a callable be used under modifiers even when its
  ordinary body cannot be transformed automatically. Guppy checks signatures and
  ownership; it does **not** prove that the custom inverse/control is mathematically
  correct. Test the action on superpositions as well as basis states.
- Static methods on structs and enums are supported. Static protocol requirements
  and `Self` return annotations on static methods are not supported in this release;
  name the concrete return type instead.
- `Range.__reversed__()` does not imply support for Python's `reversed(...)`
  builtin. `range(..., step=0)` now panics instead of silently producing a bad loop.
- Classical `array.take()` compilation is fixed in 1.1.1. It returns an element,
  not `Option`; use `try_take()` for the optional form.
- Classical true division is daggerable in this release; ordinary restrictions on
  branching and loops inside automatic dagger contexts still apply.
- The Selene QIS compiler baseline changed to 0.5.0 with new seeding behavior.
  A matching seed alone does not promise identical historical samples across
  compiler/runtime versions. Save those versions and the seed mode.
- Default optimization can construct its pass pipeline without importing Python
  `pytket` in 1.1. This does not make all interop APIs dependency-free: circuit
  loading/extraction still needs `pytket`, and Guppy 1.1.1 declares it as a dependency.
- Call-graph effect analysis can allow independent operations to reorder. Source
  line order is not a global scheduling barrier: use `std.platform.barrier` around
  state snapshots involving entangled qubits.

## Authoritative sources

Checked 2026-09-29 against tag `guppylang-v1.1.1`, commit
`7aa4c223d674b558b1853b2e54cdbc7ab2a75f0c`. Prefer this tag over development-branch
APIs when a request specifically targets 1.1.

- [Tagged release notes](https://github.com/Quantinuum/guppylang/blob/guppylang-v1.1.1/guppylang/CHANGELOG.md)
- [Decorator APIs](https://github.com/Quantinuum/guppylang/blob/guppylang-v1.1.1/guppylang/src/guppylang/decorator.py)
- [Optimizer and platform configuration](https://github.com/Quantinuum/guppylang/blob/guppylang-v1.1.1/guppylang/src/guppylang/optimizer.py)
- [Emulator instance API](https://github.com/Quantinuum/guppylang/blob/guppylang-v1.1.1/guppylang/src/guppylang/emulator/instance.py)
- [Emulator result API](https://github.com/Quantinuum/guppylang/blob/guppylang-v1.1.1/guppylang/src/guppylang/emulator/result.py)
- [Emulator builder API](https://github.com/Quantinuum/guppylang/blob/guppylang-v1.1.1/guppylang/src/guppylang/emulator/builder.py)
- [Static-method tests and limitations](https://github.com/Quantinuum/guppylang/blob/guppylang-v1.1.1/tests/integration/test_staticmethod.py)
- [Custom-modifier tests](https://github.com/Quantinuum/guppylang/blob/guppylang-v1.1.1/tests/integration/test_modifier.py)
- [Array operations](https://github.com/Quantinuum/guppylang/blob/guppylang-v1.1.1/guppylang/src/guppylang/std/array.py)
- [Range operations](https://github.com/Quantinuum/guppylang/blob/guppylang-v1.1.1/guppylang/src/guppylang/std/iter.py)
- [State-output scheduling](https://github.com/Quantinuum/guppylang/blob/guppylang-v1.1.1/guppylang/src/guppylang/std/debug.py)
- [Current language guide](https://docs.quantinuum.com/guppy/language_guide/language_guide_index.html)
