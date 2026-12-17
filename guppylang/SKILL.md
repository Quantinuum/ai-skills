---
name: guppylang
description: Write, debug, optimize, and review Guppy quantum-classical programs and reusable libraries, including ownership, generics, modifiers, and local emulation through Guppy. Use for guppylang code, @guppy decorators, and Guppy compiler or emulator workflows.
---

# Guppy development

This skill targets **guppylang 1.2.5** as shipped in the
[Quantinuum Nexus Developer Platform v26.2](https://docs.quantinuum.com/platform/releases/)
(`quantinuum-nexus~=26.2.0`, CPython `>=3.12, <3.15`; Python 3.14 is not supported
on Intel macOS). Check the project's dependency constraints before changing
packages: install `"quantinuum-nexus~=26.2.0"` rather than unpinned `guppylang`
so PyPI `guppylang 1.3+` does not drift ahead of the platform runtime.
`quantinuum-nexus` is a dependency metapackage with no `quantinuum_nexus` Python
module — import `guppylang` directly. Guppy compiles annotated Python-shaped
functions into HUGR; ordinary Python handles host-side setup, compilation, and
result processing.

## Development workflow

1. Establish the entrypoint, runtime inputs, owned resources, and target platform.
   Separate Python configuration from values that change during device execution.
2. Write typed Guppy helpers and check the relevant functions with `.check()`.
   Use `.compile_function()` for reusable functions and `.compile()` for executable
   entrypoints with no arguments. A separately compiled library needs its
   declarations linked.
3. Test observable outcomes through Guppy's emulator against the project's
   compiler version.
   Check both branches, resource ownership, generic sizes, and inverse/control
   semantics where relevant. Python mypy does not model every Guppy construct;
   `.check()` remains the authority for Guppy typing and ownership.
4. Choose optimization and simulation deliberately. The default statevector
   simulator supports general circuits. Use `.stabilizer_sim()` only when the
   emitted operations are Clifford; controlling a Clifford gate can make it
   non-Clifford. Use minimal optimization with `debug_mode=True` for panic traces.

Read only the references needed for the task. Prefer their runnable counterparts
when adapting a pattern; validate changes against the actual supported version.

## Ownership and measurement

- Annotate Guppy functions and decorate with `@guppy` (or the appropriate Guppy
  variant). Host Python helpers do not need the decorator.
- Gates such as `h(q)` and `cx(a, b)` borrow and mutate qubits. Parameters are
  borrowed by default. `q: qubit @owned` transfers ownership to the callee.
- Consume or return every owned qubit. `measure(q)` and `discard(q)` consume it;
  neither permits later reuse. Do not alias a qubit in a call such as `cx(q, q)`.
- `measure(q)` and `project_z(q)` return `Measurement`. Read with `.read()` when a
  classical result is needed. Defer reads when independent quantum work can
  proceed. `project_z` borrows and retains the qubit; destructive `measure` does not.
- `std.quantum.reset(q)` borrows a live qubit and returns `None`: write `reset(q)`.
  `std.quantum.functional.reset(q)` consumes and returns a qubit. Neither revives a
  previously consumed variable. Use `project_z` or a target's measure-and-reset
  operation when a measured qubit must remain available.
- Use `output(tag, value)` for classical results and `state_output` for emulator
  state inspection. Convert measurements to supported classical values before
  output; `collect_measurements(measure_array(qs))` handles arrays.

See [ownership](references/ownership_and_linearity.md) and
[quantum operations](references/quantum_operations.md).

## Data and generic APIs

- `array[T, n]` is mutable with a static size. Iteration moves the container; index
  it when it must remain borrowed. Runtime arrays do not support negative indices
  or slicing. Copying needs `array.copy()` and copyable elements.
- For linear registers, `take(i)` transfers an element out and leaves a hole;
  `put(value, i)` fills a hole. `empty_array[T, n]()` starts with every slot taken,
  not with allocated elements. Consume emptied containers with
  `discard_all_taken()` after transferring their contents.
- Captured Python lists become immutable `frozenarray` lookup tables. Use
  `comptime(...)` for Python computation, rather than for every captured name.
- Mutable structs move on assignment, **including structs with only scalar fields**.
  Repeated borrowing is allowed. Use `@guppy.struct(frozen=True)` for immutable
  value types; copyability still depends on the fields.
- Use Python 3.12 generics, for example `def f[n: nat](xs: array[int, n])`.
  Type-level arithmetic uses `comptime(n + 1)` in an annotation, with postponed
  evaluation or a quoted annotation. Declare your own generic parameters.
- Protocols constrain generic APIs structurally. Use `Function` for function
  values and `Controllable`, `Daggerable`, or `Unitary` for modifier capabilities.
  Use `Copy`/`Drop` bounds when generic code copies/drops values.
- Use `Option`, `Either`, or `Result` for inspectable runtime alternatives. Custom
  enums support typed variants and library interfaces, but 1.2 does not provide
  general pattern matching or payload extraction.

See [types](references/types_and_data.md), [advanced data](references/advanced_data.md),
[functions](references/functions_and_control_flow.md), and
[protocols](references/protocols.md).

## Circuit generation, modifiers, and libraries

- Use `@guppy.comptime` for Python-driven circuit generation. It supports generic
  sizes, slicing and host libraries; its Python control flow cannot inspect a
  dynamic Guppy argument. Large unrolled circuits cost compile time and code size.
- Prefer automatic `with control(c):` and `with dagger:` for supported operations.
  `@guppy(unitary=True)` advertises both capabilities; the compiler checks the body.
  Dagger blocks cannot contain ordinary runtime branches or loops. `power` remains
  experimental and requires explicit feature enablement.
- Use `@guppy.unitary` classes when a custom inverse or controlled synthesis is
  useful. The class is callable and may define `__call__`, `daggered`, `controlled`,
  and `ctrl_daggered`. Preserve coherent control phases; test against a reference
  circuit, since type checking cannot prove semantic equivalence.
- Use `GuppyLibrary` for multi-entrypoint interfaces and separate compilation.
  Register members, publish matching `@guppy.declare` stubs, give both sides stable
  `@link_name`s, and link implementation packages with emulator `libs=[package]`.
  Local helpers need no separate compilation boundary.

See [comptime](references/comptime.md), [modifiers](references/modifiers.md),
[custom modifier synthesis](references/custom_modifiers.md), and
[libraries](references/libraries.md).

## Runtime, debugging, and performance

Use the dedicated Selene skill for simulator plugins, noise/error models, forced
outcomes, detailed event analysis, or direct `selene-sim` APIs. This skill covers
the public Guppy emulator facade.

- Compile an emulator once and pass supported classical inputs by name to
  `.run(...)`, or use `.run_per_shot(...)` for varying inputs. Specify `n_qubits`
  unless an `@expected_qubits` hint supplies it.
- Enable `.with_trace()`/`.with_metrics()` before running, then inspect
  `.traces()`, `.circuits()`, and `.metrics()` on the result. These are executed,
  per-shot records; dynamic branches and target decomposition affect them.
- Panic debugging requires `f.with_minimal_opt().emulator(..., debug_mode=True)`.
  `panic` aborts execution; `exit` ends a shot. Neither is catchable inside Guppy.
- Default optimization includes classical simplification and quantum cleanup.
  Chain `.with_opt_level(...).with_optimization(...)` with `tket.passes` such as
  `PauliGraphResynthesis()` (including `t_optimization=True` on unitary
  Clifford + T subroutines) or `PytketHugrPass(...)` when compile-time circuit
  reduction is needed. `with_minimal_opt` removes optional passes, not downstream
  platform lowering. Avoid treating historical pass lists or serialized sizes as
  stable contracts.
- Select native operations from `std.qsystem.helios` or `std.qsystem.sol` and use
  the intended emulator platform. For hardware, expose independent work, delay
  measurement reads and ancilla initialization, and measure improvements on the
  target. Example speedups are workload-dependent.
- Runtime math comes from `std.math`; host Python `math` belongs in comptime when
  inputs are static. Local random state is in `std.random`; platform RNG is in
  `std.qsystem.random`. Seeding these is distinct from emulator seeding.

See [emulator](references/emulator.md), [optimizer](references/optimizer.md),
[Helios performance](references/helios_performance.md), and
[advanced data](references/advanced_data.md).

## Runnable patterns and sources

For advanced development start with:

- [19_data_and_ownership.py](examples/19_data_and_ownership.py): linear array assembly,
  retained measurement, struct moves, immutable values, enums, and lookup tables.
- [20_library_linking.py](examples/20_library_linking.py): registration, declarations,
  link names, and a separately compiled consumer.
- [21_custom_modifiers.py](examples/21_custom_modifiers.py): optimized coherent
  control of a parity phase and comparison with automatic synthesis.
- [22_emulator_analysis.py](examples/22_emulator_analysis.py): branch traces,
  metrics, extracted circuits, and panic debugging.

Consult [imports/setup](references/imports_and_setup.md) for API locations,
[interop](references/interop_pytket_qiskit.md) for circuit conversion, and
[patterns](references/patterns.md) for algorithms. Use
[migration_v1.md](references/migration_v1.md) specifically for old code migration.

Authoritative references: [getting started](https://docs.quantinuum.com/guppy/getting_started.html),
[language guide](https://docs.quantinuum.com/guppy/language_guide/language_guide_index.html),
[API](https://docs.quantinuum.com/guppy/api/decorator.html), and
[release notes](https://docs.quantinuum.com/guppy/release_notes.html).

For setup, validation, and source provenance, read
[the Guppy 1.2 guide](references/guppy_1_2.md). For projects constrained to the old
release, retain [the historical 1.1 guide](references/guppy_1_1.md).

Other runnable patterns:

- [GHZ and graph states](examples/01_ghz_and_graph_state.py)
- [teleportation](examples/02_quantum_teleportation.py)
- [repeat until success](examples/03_repeat_until_success.py)
- [control flow](examples/04_control_flow.py)
- [postselection](examples/05_postselection.py)
- [state snapshots](examples/06_state_output_debugging.py)
- [comptime generation](examples/07_comptime_metaprogramming.py)
- [ownership](examples/08_ownership_and_linearity.py)
- [repetition-code QEC](examples/09_repetition_code_qec.py)
- [parameterized native gates](examples/10_parameterized_angle_TQ.py)
- [Helios performance](examples/11_helios_performance.py)
- [pytket and Qiskit interop](examples/12_pytket_qiskit_interop.py)
- [automatic modifiers](examples/13_modifiers.py)
- [protocols](examples/14_protocols.py)
- [optimization](examples/15_optimizer.py)
- [custom modifier basics](examples/16_custom_modifiers.py)
- [static methods and arrays](examples/17_static_methods_and_arrays.py)
- [emulator diagnostics](examples/18_emulator_diagnostics.py)

Validation resources: [runtime requirements](requirements.txt),
[advanced regression tests](tests/test_advanced_examples.py), and
[current-feature regression tests](tests/test_current_features.py).
