# Steane [[7,1,3]] architecture: encoding, configuration and emulation

Applies to guppyft 0.7.2 (`quantinuum-nexus~=26.2.0`). Examples: [01](../examples/01_encode_and_run.py),
[02](../examples/02_noisy_emulation_trace.py), [03](../examples/03_qec_policy_factories.py),
[04](../examples/04_control_flow_and_t.py).

## Contents
- [Builder and instance](#builder-and-instance)
- [What can be encoded](#what-can-be-encoded)
- [Choosing n_blocks](#choosing-n_blocks)
- [Choosing n_qubits (physical)](#choosing-n_qubits-physical)
- [Choosing a simulator](#choosing-a-simulator)
- [QEC-cycle insertion: QECPolicy](#qec-cycle-insertion-qecpolicy)
- [State factories: RUSStateFactoryConf](#state-factories-russtatefactoryconf)
- [Inspecting the physical program](#inspecting-the-physical-program)
- [Nexus annotation and submission](#nexus-annotation-and-submission)

## Builder and instance

```python
from guppyft.code.steane.encode import (
    QECPolicy, QECStyle, RUSStateFactoryConf, SteaneBuilder,
)

steane = (
    SteaneBuilder.new(n_blocks=3)                     # frozen; each with_* returns a copy
    .with_qec_policy(QECPolicy())                     # default: no QEC cycles
    .with_zero_factory_conf(RUSStateFactoryConf(size=1, max_attempts=5))   # default
    .with_magic_factory_conf(RUSStateFactoryConf(size=1, max_attempts=5))  # default
    .build()                                          # -> SteaneInstance (no args!)
)
```

`SteaneBuilder.new(*, n_blocks: int)` (or `SteaneBuilder().with_n_blocks(n_blocks)`) sets
the required block limit; calling `.build()` before `n_blocks` is set raises
`ValueError: Option 'n_blocks' is required but not set!`. Use
`SteaneBuilder.from_params(params)` or `SteaneBuilder.instance_from_params(params)` to
reconstruct a builder/instance from `annotate()` JSON metadata.

`SteaneInstance` methods. Every `pkg` is a `hugr.package.Package`, such as `fn.compile()`.
Neither `encode` nor `implement_ops` mutates the input `pkg`.

| Method | Purpose |
|---|---|
| `check_may_encode(pkg)` | Raises `guppyft.encode.UncompilableError` on unsupported ops or extensions. Passing is not a guarantee that encoding will succeed. |
| `encode(pkg, *, as_bytes=False)` | Computational → physical. Runs `check_may_encode`, tket `Normalize()` (structural clean-up), `compile`, then `implement_ops`. |
| `compile(pkg)` | Computational → logical (Steane logical ops plus runtime QEC/factory management). |
| `implement_ops(pkg, *, as_bytes=False)` | Logical → physical. Use it for programs written with `guppyft.code.steane.logical`. |
| `emulator(pkg, n_qubits, builder=None)` | Encodes the **unencoded** `pkg` and returns a guppylang `EmulatorInstance`. |
| `annotate(pkg_or_hugr)` | Writes the encoding parameters into HUGR metadata for Nexus (see below). |

Run the encoded package with `guppylang.emulator.EmulatorBuilder().build(pkg, n_qubits=...)`,
or use `steane.emulator(...)`. Then chain `.with_simulator(...)`, `.with_error_model(...)`,
`.with_shots(...)`, `.with_seed(...)` and `.with_event_hook(...)`, and finish with
`.run()`. Read results with `.collated_counts()` or `.collated_shots()`. For the full
emulator API, use the selene skill.

## What can be encoded

Steane encoding accepts these `guppylang.std.quantum` ops:

| Supported | Lowered to |
|---|---|
| `qubit()` | `prep_zero` (fault-tolerant RUS \|0>_L from the zero factory) |
| `measure(q)`, `measure_array`, `project_z(q)`, `.read()` | transversal Z measurement + classical decode |
| `discard(q)` | free the logical block |
| `x y z h s sdg cx cz` | transversal gates (logical S = physical Sdg on all 7) |
| `t tdg` | magic-state injection (needs one extra block per in-flight T) |

The following are **not** encodable in 0.7.2 and raise `UncompilableError` (`"Error encoding
`tket.quantum.Rz` at node ... Operation not yet supported during encoding."`):

- `rz`, `rx`, `ry`, `crz`, `toffoli`, `reset` and anything else not listed above;
- `tket.debug` ops such as `state_result` (`"Unsupported extensions found: frozenset({'tket.debug'})"`).

For `rz`, run the comparator decomposition first; see
[rz_decomposition.md](rz_decomposition.md). Rewrite `reset(q)` as
`discard(q); q = qubit()`.

**Guppy's default `fn.compile()` optimises gates before guppyft sees them.** Adjacent
`h(q); h(q)`, `t(q); tdg(q)` and `rz(q, θ); rz(q, -θ)` are cancelled, so a program
can encode (or pass `check_may_encode`) only because an op was optimised away. Use
`fn.with_minimal_opt().compile()` to keep every gate as written, for example when
benchmarking a specific circuit. The tket `Normalize()` pass that `encode` runs first
is structural only (CFG simplification, inlining, constant folding). It does not cancel
these gates.

## Choosing n_blocks

In guppyft 0.7+, `n_blocks` limits the **total** logical Steane blocks alive at once
across program data blocks, in-flight magic states, QEC ancilla blocks, and parallel
factory candidates. Blocks are reused after measurement or discard. Count:

- the peak number of simultaneously live data qubits;
- **+1 per in-flight T/Tdg** (the magic state occupies a block until injected);
- **QEC ancilla blocks** when QEC cycles run while peak data/magic blocks are live:
  - **`+0` for `QECStyle.Reichardt`** (uses 3 physical ancilla qubits directly, no extra block);
  - **`+1` for `QECStyle.Steane`** (each X/Z sub-cycle acquires one \|0>_L block via `with_zero_states`);
  - **`+2` for `QECStyle.Knill`** (acquires two \|0>_L blocks simultaneously);
- optional extra headroom for parallel factory batches (`size > 1`): `StateFactory`
  dynamically caps each batch at `free_blocks + len(batch)`, so larger batches only run
  in parallel when `n_blocks` leaves free block slots;
- Rz decomposition needs `n_ancillas + 2` (plus QEC ancilla blocks if a Steane/Knill
  QEC policy is active; see [rz_decomposition.md](rz_decomposition.md)).

With too few blocks, the run does **not** raise. Each shot ends early with a result
entry such as `'exit: allocate_next_addr: No more logical qubits to allocate'` or
`'exit: with_zero_states: not enough blocks for gadget'`. Always check the result keys
for entries beginning with `exit`.

## Choosing n_qubits (physical)

Physical qubits are allocated on demand: 7 per live block, plus flag ancillas during
RUS preparation (zero prep is a `PreBlock[7,1]`, magic prep a `PreBlock[7,8]`), plus
ancilla qubits/blocks for QEC cycles and parallel factory batches. If `n_qubits` is too
small, the emulator raises
`EmulatorError: Panic (#1001): No more qubits available to allocate`.

Measured minima for guppyft 0.7.2 (Coinflip/Stim bisection):

| Program | Configuration | `n_blocks` | min `n_qubits` |
|---|---|---|---|
| Bell pair / 2-qubit H·CX·H | default | 2 | 15 |
| 2-qubit H·CX·H | Reichardt QEC (h=cx=1, threshold 2) | 2 | 17 |
| 2-qubit H·CX·H | Steane-style QEC (h=cx=1, threshold 2) | 3 | 22 |
| 2-qubit H·CX·H | Knill QEC (+ optional zero factory(2)) | 4 | 29 |
| teleport (3 qubits) | default | 3 (or 5) | 22 |
| teleport | zero factory size 2 | 4 | 29 |
| teleport | Reichardt QEC | 3 | 24 |
| teleport | Steane-style QEC | 4 | 29 |
| teleport | Knill QEC (+ optional zero factory(2)) | 5 | 36 |
| H·T·H (1 qubit) | default | 2 | 17 |
| H·T·H | magic factory size 2 / 3 | 3 / 4 | 24 / 31 |
| comparator Rz, ε=0.1 | default | 10 | 73 |

Procedure:

1. Start from a generous bound for **stabiliser/Coinflip** runs, e.g. `7*n_blocks + 16`.
2. For the exact minimum, build once with `EmulatorBuilder().build(pkg, n_qubits=hi)`
   and bisect using `.with_n_qubits(mid)` and `Coinflip(bias=0.0)`. It forces every RUS
   preparation to succeed and simulates no state, so it is cheap. Example 03's
   `min_n_qubits()` does this; it treats both the panic and `exit` result keys as
   failure.
3. Use the minimum for **statevector** runs (memory is 2^n_qubits × 16 bytes: 17
   qubits is 2 MiB, 30 qubits is 16 GiB).

## Choosing a simulator

| Program contents | Simulator | Why |
|---|---|---|
| Clifford only (no T/Tdg) | `Stim(random_seed=...)` | Fast at any `n_qubits`; supports full depolarizing noise |
| Small T/Tdg gadgets (`<= ~25` physical qubits, or unencoded Rz synthesis) | `.statevector_sim()` (QuEST) with minimal `n_qubits` | Physical magic-state prep uses non-Clifford `ry(±π/4)`. Stim panics with `"... not representable in stabiliser form"` |
| Encoded Rz decomposition (~73+ physical qubits) or resource/depth checks | `Coinflip(bias=0.0)` | Exceeds local statevector RAM; forces RUS successes. Note: `Coinflip` holds no state, so `DepolarizingErrorModel` `p_1q`/`p_2q`/`p_init` do not flip outcomes (only `p_meas` applies) |

Imports: `from selene_sim.backends.bundled_simulators import Stim, Coinflip` and
`from selene_sim.backends.bundled_error_models import DepolarizingErrorModel`. Example noise:
`DepolarizingErrorModel(random_seed=42, p_1q=1e-4, p_2q=1e-3, p_meas=0.0, p_init=0.0)`.

## QEC-cycle insertion: QECPolicy

```python
policy = QECPolicy(style=QECStyle.Reichardt, threshold=2)   # or Steane / Knill
policy.costs.h = 1.0
policy.costs.cx = 1.0
steane = SteaneBuilder.new(n_blocks=2).with_qec_policy(policy).build()
```

- Each logical block accumulates the cost of every operation that touches it. When its
  counter reaches `threshold`, a QEC cycle of the chosen `style` runs **on that block
  at runtime**, and the counter resets.
- Cost keys are `prep_zero, prep_t, x, y, z, h, s, sdg, inject_t, inject_tdg, cx, cz`.
  An unknown key raises `KeyError` and a negative value raises `ValueError`.
- **Every cost defaults to 0, so the default policy inserts no QEC cycles.** Set costs
  explicitly, as **floats**: `policy.costs.h = 1` fails at `encode` with a Guppy
  ``GuppyTypeError ... Expected expression of type `float`, got `int` ``.
- Three syndrome-extraction styles (`QECStyle`):
  - `QECStyle.Reichardt`: dense flag-based extraction (Reichardt, arXiv:1804.06995 Fig. 5)
    using **3 physical ancilla qubits** and **0 extra logical blocks** (6 physical
    measurements per cycle).
  - `QECStyle.Steane`: separate X and Z syndrome extractions, each consuming a fresh
    \|0>_L ancilla block (`+1` block in `n_blocks`, 16 physical measurements per cycle).
  - `QECStyle.Knill`: teleportation-based extraction using two \|0>_L ancilla blocks at
    once (`+2` blocks in `n_blocks`).
- `build()` deep-copies the options. Finish configuring the policy before calling
  `build()`.

## State factories: RUSStateFactoryConf

`RUSStateFactoryConf(size, max_attempts)`:

- `size` is the maximum number of states prepared in parallel per batch (dynamically
  bounded at runtime by `free_blocks + len(batch)` and remaining attempts).
- `max_attempts` is the number of repeat-until-success attempts per state.

Configure \|0>_L with `with_zero_factory_conf` and T\|+>_L with `with_magic_factory_conf`.
Larger batches trade physical qubits (and `n_blocks` slots) for lower shot time.
Measurement reads are deferred, which lets preparations run in parallel; this is most
valuable on emulators with memory noise such as Helios-1E. If a factory exhausts its
attempts, the shot ends with an `exit` entry `"StateFactory ran out of attempts!"`.

## Inspecting the physical program

```python
from selene_sim.event_hooks.instruction_log import CircuitExtractor
logger = CircuitExtractor()
EmulatorBuilder().build(pkg, n_qubits=22).with_simulator(Stim()).with_event_hook(logger).run()
circ = logger.shots[0].get_user_circuit()       # pytket Circuit
circ.depth(), circ.depth_2q(), sum("Measure" in str(c) for c in circ.get_commands())
```

Reuse one logger across runs and index `logger.shots[i]` for the i-th run, or create a
new logger per run.

## Nexus annotation and submission

`steane.annotate(pkg)` stores the encoding parameters on the module root for the Nexus
Console. It mutates the package metadata and returns `None`;
`SteaneBuilder.instance_from_params(params)` reconstructs the matching `SteaneInstance`:

```python
steane.annotate(pkg)
meta = pkg.modules[0][pkg.modules[0].module_root].metadata["qnt.nexus.compilation"]
rebuilt = SteaneBuilder.instance_from_params(meta["ft_encoding"]["params"])
```

For a custom architecture, use the general form
`guppyft.encode.annotate_encoding(hugr, name, params)`. To upload the encoded package
(`qnx.hugr.upload`) and run it on Helios emulators or hardware, use the qnexus skill.
Never submit to billable targets without explicit user confirmation.
