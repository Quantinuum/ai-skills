---
name: guppyft
description: Use when writing, encoding, emulating, or verifying fault-tolerant (QEC) Guppy programs with guppyft (Guppy FT, Quantinuum) - e.g. Steane [[7,1,3]] encoding with SteaneBuilder.new(n_blocks=...).build() / SteaneInstance (check_may_encode, encode, emulator, annotate), choosing n_blocks and physical n_qubits, QECPolicy / QECStyle (Reichardt, Steane, Knill) QEC-cycle insertion, RUSStateFactoryConf zero/magic state factories, T gates via magic-state injection, arbitrary Rz via ComparatorRzDecomposer + ToffoliDecomposer, logical-level programs with guppyft.code.steane.logical or guppyft.code.helix.logical, verifying Clifford gadgets and stabilizer-state preparations against a StabilizerCode (guppyft.verify), developing a custom QEC architecture (EncodeSpec, ImplementOpsSpec, OpReplacements, with_global / map_global, StateFactory), or diagnosing UncompilableError, "No more qubits available to allocate" and other failures of encoded programs.
---

# Guppy FT (guppyft)

## Overview

guppyft extends Guppy with QEC tooling. It works across three layers:

- **computational**: plain `guppylang.std.quantum` programs that assume a noiseless device;
- **logical**: a code's logical API, such as `guppyft.code.steane.logical` or `guppyft.code.helix.logical`;
- **physical**: runnable gadgets on physical qubits.

An *architecture instance* holds the passes between these layers. In **Quantinuum Nexus
Developer Platform v26.2** (`quantinuum-nexus~=26.2.0`, `guppyft 0.7.x`), guppyft ships
the Steane [[7,1,3]] architecture end to end, the C4-Helix 2-qubit-per-block logical API
(`guppyft.code.helix.logical`), Clifford verification, and a framework for custom QEC
architectures. Encoded programs keep full Guppy control flow: measurement-dependent
branches, loops, dynamic allocation and qubit reuse. (Iceberg encoding is handled strictly
inside the Nexus Console — see <https://docs.quantinuum.com/guppy/ft/examples/iceberg_encoding.html>.)

Core loop: write a normal Guppy program, build a Steane instance, check, encode, and
emulate with enough physical qubits.

```python
from guppylang.emulator import EmulatorBuilder
from selene_sim.backends.bundled_simulators import Stim
from guppyft.code.steane.encode import SteaneBuilder

steane = SteaneBuilder.new(n_blocks=3).build()   # total logical-block budget
pkg = teleport.compile()                         # any @guppy entrypoint
steane.check_may_encode(pkg)                     # raises UncompilableError (e.g. rz)
encoded = steane.encode(pkg)                     # computational -> logical -> physical
counts = (EmulatorBuilder().build(encoded, n_qubits=22)   # 3 blocks x 7 + 1 flag
          .with_simulator(Stim(random_seed=1)).with_shots(50).run().collated_counts())
```

For the Guppy language itself (types, linearity, comptime, control flow), use the
guppylang skill. For simulators, noise models and event hooks, use the selene skill. For
uploading and running on Helios emulators or hardware through Nexus, use the qnexus
skill. For Rz synthesis algorithms and other algorithm building blocks, use the
guppyalgos skill.

## Quick reference

| Task | API | Details |
|---|---|---|
| Install, concepts, module map | `pip install -r guppyft/requirements.txt` (CPython 3.12–3.14); computational / logical / physical layers | [concepts_and_install.md](references/concepts_and_install.md) |
| Encode & run a program | `SteaneBuilder.new(n_blocks=...).build()`, `.check_may_encode(pkg)`, `.encode(pkg)`, `.emulator(pkg, n_qubits)` | [steane_encoding.md](references/steane_encoding.md#builder-and-instance) |
| What is encodable | Paulis, `h s sdg cx cz`, `t tdg`, measure, discard, alloc; **not** `rz rx ry reset state_result` | [steane_encoding.md](references/steane_encoding.md#what-can-be-encoded) |
| Size logical blocks | `n_blocks` = peak live qubits + in-flight T + QEC ancilla blocks (`+0` Reichardt, `+1` Steane, `+2` Knill) + extra factory batch slots | [steane_encoding.md](references/steane_encoding.md#choosing-n_blocks) |
| Size physical qubits | Bisect `n_qubits` with `Coinflip(bias=0.0)`; table of measured minima | [steane_encoding.md](references/steane_encoding.md#choosing-n_qubits-physical) |
| Pick a simulator | `Stim` (Clifford only), `.statevector_sim()` (T, ≤ ~30 qubits), `Coinflip(bias=0.0)` (resources) | [steane_encoding.md](references/steane_encoding.md#choosing-a-simulator) |
| Insert QEC cycles | `QECPolicy(style=QECStyle.Reichardt \| Steane \| Knill, threshold)`, `policy.costs.<op> = ...` | [steane_encoding.md](references/steane_encoding.md#qec-cycle-insertion-qecpolicy) |
| Configure state factories | `.with_zero_factory_conf(RUSStateFactoryConf(size, max_attempts))`, `.with_magic_factory_conf(...)` | [steane_encoding.md](references/steane_encoding.md#state-factories-russtatefactoryconf) |
| Depth / gate statistics | `CircuitExtractor` event hook → `get_user_circuit().depth_2q()` | [steane_encoding.md](references/steane_encoding.md#inspecting-the-physical-program) |
| Nexus metadata & submission | `steane.annotate(pkg)`, `SteaneBuilder.instance_from_params(...)`, then the qnexus skill | [steane_encoding.md](references/steane_encoding.md#nexus-annotation-and-submission) |
| Arbitrary Rz | `ComparatorRzDecomposer(epsilon=, max_attempts=).then(ToffoliDecomposer()).run(...)` | [rz_decomposition.md](references/rz_decomposition.md) |
| Logical-level programs | `guppyft.code.steane.logical` (`steane.implement_ops(pkg)`) and `guppyft.code.helix.logical` | [logical_programs.md](references/logical_programs.md) |
| Verify Clifford gadgets | `StabilizerCode.from_python_strings(...)`, `valid_clifford_implementation(sem, impl, code)` | [verification.md](references/verification.md) |
| Verify state preparation | `valid_stabilizer_state_preparation(sem, impl, code, n_impl_ancillas=)` | [verification.md](references/verification.md#state-preparation-valid_stabilizer_state_preparation) |
| Build a new QEC architecture | primitives → logical API → `EncodeSpec` / `ImplementOpsSpec` / `OpReplacements.gen_missing_decls_from_lib`, `with_global` / `map_global`, `StateFactory` | [architecture_development.md](references/architecture_development.md) |
| Errors & surprising results | message → cause → fix tables | [troubleshooting.md](references/troubleshooting.md) |

## Runnable scripts

Each script in [examples/](examples/) runs standalone (`python examples/NN_*.py`) and
asserts its results. Install [requirements.txt](requirements.txt) first.

| Script | Shows |
|---|---|
| [01_encode_and_run.py](examples/01_encode_and_run.py) | Push-button Steane encoding of teleportation; `encode` vs `emulator` |
| [02_noisy_emulation_trace.py](examples/02_noisy_emulation_trace.py) | Depolarising noise; encoded vs unencoded depth, 2q-depth and measurement counts |
| [03_qec_policy_factories.py](examples/03_qec_policy_factories.py) | `QECPolicy` (Reichardt/Steane/Knill), factory sizes, `n_qubits` bisection, `annotate` + `instance_from_params` |
| [04_control_flow_and_t.py](examples/04_control_flow_and_t.py) | Measurement-dependent control flow, qubit reuse, T gates on statevector, too-small `n_blocks` |
| [05_logical_program.py](examples/05_logical_program.py) | Hand-written Steane logical programs with `qec_cycle`, architecture comparisons, and C4-Helix logical compilation |
| [06_rz_decomposition.py](examples/06_rz_decomposition.py) | Comparator Rz decomposition, then encoding and resource emulation |
| [07_verify_clifford.py](examples/07_verify_clifford.py) | `valid_clifford_implementation`: Steane H/CX/S, [[4,2,2]] gadgets, Steane & Reichardt QEC cycles with ancillas, negative controls |
| [08_verify_state_prep.py](examples/08_verify_state_prep.py) | `valid_stabilizer_state_preparation`: [[4,2,2]] \|00>_L, Steane \|0>_L / \|+>_L, two-block Bell pair, negative control |
| [09_toy_architecture.py](examples/09_toy_architecture.py) | Pure-Python 3-qubit repetition-code architecture with `ImplementOpsSpec` + `gen_missing_decls_from_lib` + globals |

## Common mistakes

- **Passing `n_blocks` to `.build(...)`.** In guppyft 0.7+, set `n_blocks` on the builder
  (`SteaneBuilder.new(n_blocks=3).build()` or `SteaneBuilder().with_n_blocks(3).build()`),
  not `.build(n_blocks=3)`.
- **Setting `n_qubits = 7 * n_blocks`.** RUS preparation also needs flag ancillas,
  and QEC cycles and larger factories need more. Too few qubits raises
  `Panic (#1001): No more qubits available to allocate`. Bisect with
  `Coinflip(bias=0.0)`.
- **Forgetting QEC ancilla blocks in `n_blocks`.** Blocks are reused after measurement or
  discard, so count peak *live* data qubits + in-flight T states + QEC ancilla blocks
  (`+0` for `QECStyle.Reichardt`, `+1` for `QECStyle.Steane`, `+2` for `QECStyle.Knill`).
  Too few blocks does **not** raise: shots end with `exit: allocate_next_addr: ...` or
  `exit: with_zero_states: not enough blocks for gadget`, so check result keys for `exit`.
- **Omitting `ops.gen_missing_decls_from_lib(lib)` with `with_generated_decls`.** In
  guppyft 0.7+, `ImplementOps` raises `ValueError: Op replacement spec is unfinished`
  unless declarations are populated from the compiled `GuppyLibrary`.
- **Running T programs on Stim.** Physical magic-state prep is non-Clifford, so
  Stim panics with "not representable in stabiliser form". Use `.statevector_sim()`
  with the minimal `n_qubits`, or `Coinflip(bias=0.0)` for resource counts only.
- **Encoding `rz`, `rx`, `ry`, `reset` or `state_result` directly.** Decompose Rz
  first (and always run `ToffoliDecomposer` afterwards), rewrite rx/ry via `h`/`s`,
  and replace `reset` with `discard` + `qubit()`.
- **Expecting QEC from the default policy.** Every `QECPolicy` cost defaults to 0,
  so no cycles are inserted until you set `policy.costs.<op>`. Configure the policy
  before `build()`, which deep-copies it.
- **Passing an encoded package to `steane.emulator`.** It takes the *unencoded*
  package and encodes it itself. Use `EmulatorBuilder().build(encoded, n_qubits=...)`
  for already-encoded packages.
- **Using `implement_ops` on mixed programs.** Computational `qubit()`s stay raw
  physical qubits. Use `encode` unless the program is purely logical.
- **Trusting default `compile()` for benchmarks.** It cancels `h·h`, `t·tdg` and
  `rz(θ)·rz(−θ)` before encoding. Use `fn.with_minimal_opt().compile()` to keep the
  circuit as written.
- **Writing Pauli strings right to left in `StabilizerCode`.** Qubit 0 is the
  **leftmost** character. Logical-operator relations and distance are not validated,
  so a wrong logical gives silently meaningless verification results.
- **Submitting encoded programs to billable Nexus targets** without explicit user
  confirmation. Emulate locally first.
