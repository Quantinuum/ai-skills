# Executable composition examples

Run from the skill root using the environment in [setup](setup.md):

```sh
.venv/bin/python examples/block_h2_lcu.py
.venv/bin/python scripts/run_examples.py
```

Each script executes assertions when run directly. The suite runner gives each
script its own process, timeout and writable Zig caches, and writes JSON evidence.
Selene uses a local simulator socket; restricted environments may need permission
to bind localhost. These programs submit no QPU or Nexus jobs.

| Example | What it demonstrates and checks |
|---|---|
| [block_h2_lcu.py](../examples/block_h2_lcu.py) | Five signed H₂-form terms, LCUData, amplitude PREPARE, SELECT, UNPREPARE; all projected matrix columns compared coherently with an independent dense H/alpha. Coefficients are illustrative. |
| [block_walk_qsvt.py](../examples/block_walk_qsvt.py) | Controlled LCU off/on, qubitization power, controlled-walk interference and one-query zero-phase QSVT; projected dense block checks. |
| [polynomial_synthesis.py](../examples/polynomial_synthesis.py) | Chebyshev fitting, NumPy QSP synthesis, nonzero-phase QSVT against H/(2 alpha), Fourier/GQSP complementary polynomial. No general GQSP circuit driver is implied. |
| [block_thc_preprocessing.py](../examples/block_thc_preprocessing.py) | Synthetic THC coefficients, normalization, index/sign layout and encoded Givens data; classical assertions. |
| [block_thc_loader.py](../examples/block_thc_loader.py) | Current-main three-width THC loader: coherent records, unload and hidden workspace. |
| [testing_helpers.py](../examples/testing_helpers.py) | Upstream matrix/projection helpers: relative phase, coherent control, normalization, endianness and invalid inputs. |
| [block_thc_select.py](../examples/block_thc_select.py) | Actual THC SELECT with QROMs, Givens cascade and owned phase-gradient resource; **check and compile only**, no projected molecular-Hamiltonian validation. |
| [algorithms_select.py](../examples/algorithms_select.py) | QROM, controlled branches, coherent measurement uncompute, SelectSWAP inverse and guarded accumulator. |
| [algorithms_preparation.py](../examples/algorithms_preparation.py) | Complex multiplexor state amplitudes, inverse, Walsh diagonal phases. |
| [algorithms_alias.py](../examples/algorithms_alias.py) | Alias table, complete register bundle, approximate distribution, coherent inverse and workspace recovery. |
| [algorithms_estimation.py](../examples/algorithms_estimation.py) | Caller-prepared QPE, exact phase, inverse QPE, Hadamard test and prepare-and-measure sampling baseline. |
| [algorithms_trotter.py](../examples/algorithms_trotter.py) | First-order, Suzuki and custom-sequence constructors with controlled counterparts; six forward dense product-formula checks in physical-time units. |
| [controlled_trotter.py](../examples/controlled_trotter.py) | Four controlled Suzuki steps with a nonzero identity offset; coherent all-column verification of both control branches and finite-step error against exact evolution. |
| [coherent_qrom.py](../examples/coherent_qrom.py) | Five-row forward lookup and coherent XOR unload; verifies valid-address support, every word and hidden workspace on a superposition. |
| [measurement_observables.py](../examples/measurement_observables.py) | Direct and Hadamard Pauli measurements of a Bell-state observable; independent term shots, register ownership and propagated statistics. |
| [primitives_arithmetic.py](../examples/primitives_arithmetic.py) | Nonzero Cuccaro/Gidney arithmetic, inverse/controlled contracts and Hamming-weight lifecycle. |
| [primitives_logic.py](../examples/primitives_logic.py) | Multi-control logic, temporary AND, equality/parity and coherent cleanup. |
| [primitives_state_preparation.py](../examples/primitives_state_preparation.py) | Uniform, GHZ and Dicke state probabilities against expected support. |
| [primitives_fourier.py](../examples/primitives_fourier.py) | Phase-gradient preparation, coherent QFT/inverse and dynamic Fourier readout conventions. |
| [primitives_rotations.py](../examples/primitives_rotations.py) | Register-incremented and resource-backed phase-gradient Y rotations against analytic amplitudes, resource ownership and supported inverse. |
| [primitives_pauli_and_statistics.py](../examples/primitives_pauli_and_statistics.py) | Pauli exponential amplitudes, binary expectation/shot variance, signed and fixed-point bits, phase-energy units. |

The two polynomial/walk examples import the coherent matrix verifier from
`block_h2_lcu.py`; keep these examples together when copying them. Other scripts
have their own checks and no dependency on upstream test helpers.

Semantic checks exercise representative inputs and chosen implementations.
They do not establish every boundary width, decomposition variant or synthesis
precision. Unexecuted APIs remain documented in the
[coverage index](../references/api_coverage.md). Record fresh run results separately; see [validation guidance](setup.md#validation).
