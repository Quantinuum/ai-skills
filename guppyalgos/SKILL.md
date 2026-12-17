---
name: guppyalgos
description: Write, debug, and validate Guppy quantum programs by composing guppyalgos (Quantinuum/guppyalgos) primitives. Use for library-based LCU/block encoding, Hamiltonian simulation, QROM/SELECT, state preparation, phase estimation, arithmetic, rotations, and measurement workflows. Pair with the guppylang skill for language and ownership rules.
---

# Quantum algorithms with guppyalgos

Compose existing library primitives into executable Guppy programs. The repository
is `guppyalgos`; the distribution and import package are **`guppyalgos`**.
Use the **guppylang** skill alongside this one when available; it owns language,
linear types, modifiers, compilation, and general emulator guidance. This skill
adds library-specific choices, contracts, and verified compositions. If that
companion is unavailable, the essentials below and executable examples still apply.

## Start with the requested algorithm

1. Identify the mathematical operation, input state, register layout, precision,
   and requested outputs. For molecular Hamiltonians, obtain the Pauli terms or
   the geometry, basis, mapping, and tapering convention needed to derive them.
   A named molecule alone does not define a unique qubit Hamiltonian. The H₂
   example uses explicitly illustrative coefficients and is a composition template.
2. This skill targets released **guppyalgos 0.2.0** as shipped in the
   [Quantinuum Nexus Developer Platform v26.2](https://docs.quantinuum.com/platform/releases/)
   (`quantinuum-nexus~=26.2.0`, with `guppylang==1.2.5` on CPython `>=3.12, <3.15`;
   the older PyPI `0.1.0` wheel is incompatible). Check the installed version and
   imports before generating a large program, and note that `quantinuum-nexus` has
   no `quantinuum_nexus` Python module — import `guppyalgos` directly. Follow the
   installation guidance in [setup and provenance](references/setup.md).
3. Read the one relevant reference below and adapt its runnable example. Select
   interchangeable implementations by their signature, ancilla requirements,
   measurement use, approximation, and ordering conventions.
4. Build classical data and factory-generated Guppy oracles in ordinary Python;
   compose them inside annotated `@guppy` functions. Prefer the existing library
   struct or higher-order function over reimplementing its algorithm.
5. Check, compile, and where practical emulate the complete program against a
   mathematical invariant. Report which stages actually ran and any unsupported
   path. Compilation alone does not establish numerical correctness.

## Composition rules that prevent expensive mistakes

- **Factories run in Python.** A factory such as `uniform_state(4)` returns a
  Guppy function; call that returned function on a register inside `@guppy`.
  NumPy, zixy Hamiltonian construction, angle synthesis, and coefficient
  preprocessing stay on the Python side (or in an explicit comptime helper).
- **Match the whole register type.** A component's `Function[[...], None]`
  signature may expect a qubit, fixed array, tuple, or struct of registers.
  Specialize generic functions, e.g. `operation[3]`, before storing them as
  higher-order values. See [composition](references/composition.md).
- **Keep inverse oracles explicit.** Use a primitive's supported inverse argument,
  inverse factory, or supplied uncompute function. Many library functions use
  measurement, loops, or ordinary `Function` types and cannot be wrapped in
  Guppy's `with dagger` or `with control` automatically.
- **Preserve ancilla contracts.** Temporary ANDs, fanout, alias preparation,
  QROM, and rotation strategies have distinct cleanup obligations. Returning a
  borrowed register does not mean it was restored to zero. Never discard
  entangled workspace to imitate coherent uncomputation.
- **Track units and order explicitly.** Guppy `angle` uses half-turns:
  `angle(t / pi)` for a radian angle `t`. Confirm each API's sign/factor and
  register endianness. In particular, Pauli strings, integer bit lists, QFT
  outputs, and phase-gradient registers need their documented conversions.
- **LCU is a block encoding.** PREPARE uses `sqrt(abs(c_j)/alpha)`, with
  `alpha=sum(abs(c_j))`; SELECT must retain coefficient signs/phases.
  UNPREPARE does not deterministically leave the selection register zero after
  SELECT. Its zero projection yields `H/alpha`, not an unconditional application
  of `H`. See [block encoding](references/block_encoding.md).
- **Use executable Guppy conventions.** Quantum arguments borrow by default;
  consuming them needs `@owned`. Allocate fixed arrays with `qarray(n)` and
  consume or return them. Read lazy measurements with `.read()` or
  `collect_measurements`. Emit values with `output`. Save code to a `.py` file
  before checking it so Guppy can inspect the source.

## Read only the relevant resources

| User task | Resource |
|---|---|
| Setup, version mismatch, reproduce validation | [setup.md](references/setup.md) |
| Adapt function signatures, register bundles, classical factories | [composition.md](references/composition.md) |
| LCU for H₂, controlled block encoding, qubitization, QSVT, THC | [block_encoding.md](references/block_encoding.md) |
| SELECT/QROM, preparation, QPE/QAE, Trotter | [algorithm guide](references/algorithms_composition.md) |
| Arithmetic, gates, Pauli exponentials, rotations, subroutines, measurement, utilities | [primitive guide](references/primitives_composition.md) |
| Find every API symbol, including deep-module APIs | [API coverage](references/api_coverage.md) |
| Choose and run complete programs | [example index](references/examples.md) |

The API inventory is an on-demand lookup, not required reading. Search it by
symbol or module, then open that family's reference. Do not load all catalogs
for a single programming task.

## Minimal factory-to-program pattern

```python
from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.quantum import collect_measurements, measure_array
from guppyalgos.primitives.state_preparation import uniform_state
from guppyalgos.utils import qarray

prepare = uniform_state(4)  # Python factory: four basis states, two qubits

@guppy
def main() -> None:
    q = qarray(2)
    prepare(q)
    output("bits", collect_measurements(measure_array(q)))

main.check()
main.compile()
print(main.emulator(n_qubits=2).with_seed(7).with_shots(100).run().collated_counts())
```

For non-Clifford algorithms use the default statevector simulator; a stabilizer
backend cannot verify arbitrary rotations. Include hidden workspace in the
emulator qubit budget. The example index distinguishes numerical validation
from compile-only and optional-dependency coverage.

## Supporting resources

Open only the family needed for the request; signatures are source-derived
lookups, not standalone runnable programs.

- Algorithm details: [SELECT/QROM](references/algorithms_select.md),
  [preparation](references/algorithms_preparation.md),
  [estimation/evolution](references/algorithms_estimation_evolution.md).
- Primitive catalogs: [overview](references/primitives_api.md),
  [arithmetic](references/primitives_arithmetic_api.md),
  [gate decompositions](references/primitives_gate_decompositions_api.md),
  [measurement](references/primitives_measurement_api.md),
  [Pauli operations](references/primitives_pauli_api.md),
  [rotations](references/primitives_rotations_api.md),
  [state preparation](references/primitives_state_preparation_api.md),
  [subroutines](references/primitives_subroutines_api.md),
  [utilities](references/primitives_utilities_api.md).
- Maintenance: [API inventory](references/api_inventory.json),
  [inventory generator](scripts/inventory_api.py),
  [example runner](scripts/run_examples.py),
  [helper tests](scripts/test_helpers.py), [dependencies](requirements.txt),
  [attribution](references/UPSTREAM_NOTICE.md),
  [upstream license](references/UPSTREAM_LICENSE.txt).
- Block-encoding examples: [signed LCU](examples/block_h2_lcu.py),
  [walk/QSVT](examples/block_walk_qsvt.py),
  [polynomial synthesis](examples/polynomial_synthesis.py),
  [THC preprocessing](examples/block_thc_preprocessing.py),
  [THC SELECT (compile only)](examples/block_thc_select.py).
- Algorithm examples: [SELECT](examples/algorithms_select.py),
  [coherent QROM](examples/coherent_qrom.py),
  [preparation](examples/algorithms_preparation.py),
  [alias preparation](examples/algorithms_alias.py),
  [estimation](examples/algorithms_estimation.py),
  [Trotter](examples/algorithms_trotter.py),
  [controlled Trotter](examples/controlled_trotter.py).
- Primitive examples: [arithmetic](examples/primitives_arithmetic.py),
  [logic](examples/primitives_logic.py),
  [states](examples/primitives_state_preparation.py),
  [Fourier](examples/primitives_fourier.py),
  [rotations](examples/primitives_rotations.py),
  [Pauli/statistics](examples/primitives_pauli_and_statistics.py),
  [observables](examples/measurement_observables.py).

For upstream numerical test utilities, read [testing helpers](references/testing.md).
Runnable checks: [helper contracts](examples/testing_helpers.py) and
[THC loader](examples/block_thc_loader.py).
