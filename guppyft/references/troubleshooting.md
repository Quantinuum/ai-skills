# Troubleshooting guppyft

Messages below were reproduced with Quantinuum Nexus Developer Platform v26.2
(`guppyft 0.7.2`, `guppylang 1.2.5`, `selene-sim 0.3.8`). Node numbers and angles vary.
Guppy language errors (linearity, comptime, ownership) are covered by the guppylang
skill, and emulator usage by the selene skill.

**Check results for `exit` entries.** Several runtime failures do not raise. The
shot stops early and its results contain an entry whose key starts with `exit`
(for example `exit: allocate_next_addr: No more logical qubits to allocate`). Check
for these before trusting counts:

```python
shots = emulator.run().collated_shots()      # list of {key: [values]} per shot
bad = [k for shot in shots for k in shot if k.startswith("exit")]
assert not bad, bad
```

## Encoding time (`check_may_encode`, `encode`, `implement_ops`)

| Message | Cause | Fix |
|---|---|---|
| `TypeError: SteaneBuilder.build() got an unexpected keyword argument 'n_blocks'` / `ValueError: Option 'n_blocks' is required but not set!` | `n_blocks` moved from `.build(...)` to the builder in guppyft 0.7+ | `SteaneBuilder.new(n_blocks=...).build()` or `.with_n_blocks(...).build()` |
| `ValueError: Op replacement spec is unfinished: Function declarations are missing: ...` | `with_generated_decl(s)` used without populating declarations from the library | Call `ops.gen_missing_decls_from_lib(lib)` before `ImplementOpsSpec` |
| ``UncompilableError: Error encoding `tket.quantum.Rz` at node Node(N). Operation not yet supported during encoding.`` (also `Rx`, `Ry`, `CRz`, `Reset`, `Toffoli`, …) | The op has no Steane lowering in 0.7.2 | `Rz`: `ComparatorRzDecomposer(...).then(ToffoliDecomposer())` ([rz_decomposition.md](rz_decomposition.md)). `rx`/`ry`: rewrite via `h`/`s` + `rz`. `reset(q)`: `discard(q); q = qubit()`. `Toffoli` left behind: you forgot `ToffoliDecomposer()`. |
| `UncompilableError: Unsupported extensions found: frozenset({'tket.debug'}).` | `state_result` or other debug ops | Remove them from the program you encode. Inspect states on the unencoded program instead. |
| Guppy error ``Values of type `Measurement` cannot be passed to `output` `` | `output("m", measure(q))` | `output("m", measure(q).read())` |
| `TypeError` from `ComparatorRzDecomposer(0.1, 15)` | Arguments are keyword-only | `ComparatorRzDecomposer(epsilon=0.1, max_attempts=15)` |
| Program encodes but a gate you wrote is missing (or an `rz` didn't need decomposing) | Guppy's default `compile()` cancelled `h·h`, `t·tdg` and `rz(θ)·rz(−θ)` | `fn.with_minimal_opt().compile()` |
| `RuntimeError ... guppyft.steane.ops.rz ... remains` (or `swap`) | `sl.rz` and `sl.swap` are declared but not implemented in 0.7.2 | Use a computational `rz` + comparator decomposition; write swap as three `sl.cx` |
| Logical + `qubit()` program needs fewer qubits than expected or shows no QEC benefit | `steane.implement_ops` leaves computational `qubit()`s as raw physical qubits | Use `steane.encode(pkg)` for mixed programs ([logical_programs.md](logical_programs.md)) |
| `AssertionError: Cannot process module-rooted HUGRs` / `...more than one module` | `encode` needs a single-module package with a function entrypoint | Pass `fn.compile()` (or the function itself), not a library package |
| ``GuppyTypeError: ... Expected expression of type `float`, got `int` `` from `encode`, inside guppyft source | An integer QEC cost, e.g. `policy.costs.h = 1` | Use floats: `policy.costs.h = 1.0` |
| `passes=[]` still normalises | `encode` uses `passes or [Normalize()]` | Pass an explicit, non-empty pass list |

Custom architectures (`ImplementOpsSpec`, `map_global`, link names, elimination
checks): see the pitfalls table in
[architecture_development.md](architecture_development.md#pitfalls).

## Emulation / runtime

| Symptom | Cause | Fix |
|---|---|---|
| `EmulatorError: Panic (#1001): No more qubits available to allocate.` | `n_qubits` too small for blocks + flags + QEC/factory ancillas | Size it with [steane_encoding.md](steane_encoding.md#choosing-n_qubits-physical); bisect with `Coinflip(bias=0.0)` (example 03) |
| Result entry `exit: allocate_next_addr: No more logical qubits to allocate` | `n_blocks` too small for live data + in-flight magic states | Increase `n_blocks` ([steane_encoding.md](steane_encoding.md#choosing-n_blocks)) |
| Result entry `exit: with_zero_states: not enough blocks for gadget` | `n_blocks` did not budget QEC ancilla blocks (`+1` Steane, `+2` Knill) | Increase `n_blocks` or switch to `QECStyle.Reichardt` (`+0` blocks) |
| Result entry containing `StateFactory ran out of attempts!` | RUS \|0>_L or magic preparation failed `max_attempts` times (noise too high) | Raise `max_attempts` in `RUSStateFactoryConf`, or lower noise |
| Result entry `exit: Comparator-based Rz decomposition ran out of attempts.` | A comparator Rz needed more than `max_attempts` tries | Raise `max_attempts` (success > 1 − 0.5^max_attempts per Rz) |
| `... is not representable in stabiliser form` panic from Stim | The encoded program contains T/Tdg (physical magic prep uses `ry(±π/4)`) | `.statevector_sim()` with minimal `n_qubits`, or `Coinflip(bias=0.0)` for resources only |
| Statevector run is very slow or out of memory | 2^n_qubits × 16 B (30 qubits is 16 GiB) | Use the bisected minimum `n_qubits`. Large T programs: `Coinflip` resources + unencoded statevector for correctness |
| Logical program with explicit `qec_cycle` panics on qubits or exits on blocks | Steane/Knill cycles acquire \|0>_L ancillas from the zero factory | Add `+1` (`Steane`) / `+2` (`Knill`) to `n_blocks` and `+7` / `+14` to `n_qubits` (example 05: `n_blocks=3`, `22` qubits) |
| `CircuitExtractor` shows `PhasedX`, `Rz`, `ZZPhase` instead of `H`/`CX` | Selene records the native gate set | Expected. Compare depths, not gate names |
| Wrong circuit when reusing a `CircuitExtractor` | It accumulates shots across runs | Index `logger.shots[i]` or create a new logger per run |

## Verification (`guppyft.verify`)

| Message | Cause | Fix |
|---|---|---|
| `SelenePanicError: ... RZ(...theta=0.785...) is not representable in stabiliser form` | The implementation contains T/Tdg or another non-Clifford gate | The verifiers are Clifford-only (Stim). Test non-Clifford gadgets by statevector emulation |
| `SelenePanicError: Panic (#1001): No more qubits available to allocate.` | `n_impl_ancillas` smaller than the ancillas the gadget allocates | Increase it. Over-estimating is harmless |
| `CodeDefinitionError` | Wrong number of generators or logical operators, or non-commuting generators | Fix the `StabilizerCode`. Note: logical-operator relations and distance are **not** checked |
| Every verification returns `False` (even identity), or `code.y_logicals` raises `ValueError` | Invalid logical operators, e.g. `x_logicals == z_logicals`. Not caught by `CodeDefinitionError` | Make each X_L/Z_L pair anticommute, and commute across pairs and with the generators |
| Unexpected `True`/`False` on multi-qubit codes | Pauli strings index qubit 0 as the **leftmost** character | Re-check string order ([verification.md](verification.md)) |
