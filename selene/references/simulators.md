# Selene Simulators: Choosing and Configuring

All local simulators import from `selene_sim` top level and pass as the first
argument (`simulator`) of `run`/`run_shots`. All accept `random_seed=<int>`.

## Quick chooser

| Program | Simulator | Limits |
|---|---|---|
| General circuits, often <= ~20 qubits locally | `Quest()` (default) | exact; memory `2^(n+4)` bytes per process |
| Clifford-only (QEC), thousands of qubits | `Stim()` | Clifford gates only |
| Syntax check / cost estimation only | `Coinflip()` | no quantum state at all |
| Force measurement outcomes, skip simulation | `ClassicalReplay(...)` | no quantum state |
| Force outcomes but keep real quantum state | `QuantumReplay(...)` | postselection cost |
| Statevector memory prohibitive, low entanglement | MPS — **cloud only** (Nexus) | bond dimension chi |

## Quest — statevector (default)

[QuEST](https://quest.qtechtheory.org/)-based; multithreading and GPU
acceleration. Exact amplitudes, any gate.
- Memory: `2^(n+4)` bytes per process (one complex amplitude as two 64-bit
  floats for each of `2^n` basis states). Selene rejects widths above 60 or
  requiring more than the available memory; ~20 qubits is often practical
  locally. Multiprocessing multiplies the statevector allocation.
- Statevector inspection for debugging: see [debugging.md](./debugging.md)
  (`state_output` + `Quest.extract_states_dict`).

```python
from selene_sim import build, Quest
runner = build(main.compile())
res = QsysResult(runner.run_shots(Quest(), n_qubits=4, n_shots=100))
```

## Stim — stabilizer

Clifford-only (H, S, CX/CZ, Paulis, measurements/resets). Memory O(n^2),
runtime O(d*n^3): thousands of qubits are fine. Non-Clifford angles are
rejected; `Stim(angle_threshold=1e-4)` sets the tolerance used to snap/validate
rotation angles against Clifford values.

```python
from selene_sim import Stim
res = QsysResult(runner.run_shots(Stim(random_seed=5), n_qubits=50, n_shots=1000))
```

## Coinflip — no simulation

Maintains no quantum state; every measurement is a biased coin toss
(`Coinflip(bias=0.5)`, P(True)=bias). Use for syntax checking, control-flow
smoke tests, and cost estimation at any qubit count.

## ClassicalReplay — scripted measurements, no simulation

Drives the program with predetermined measurement outcomes. No gates are
simulated, so it is fast at any width. The essential tool for deterministically
exercising a chosen measurement-dependent branch.

```python
from selene_sim import ClassicalReplay
measurements = [          # one inner list per shot
    [False],              # shot 0: 1st measurement -> False
    [True, False],        # shot 1: outcomes in program measurement order
]
res = QsysResult(runner.run_shots(
    ClassicalReplay(measurements=measurements), n_qubits=2, n_shots=2))
```

Provide exactly one inner list per requested shot. Each inner list must contain
exactly one outcome per measurement that branch path performs: too few outcomes
fail during measurement, while unused outcomes fail at `shot_end`. Fewer outer
lists than `n_shots` fail at `shot_start`; extra outer lists are ignored.

## QuantumReplay — scripted measurements with real simulation

Wraps an inner simulator, applies all gates, and forces listed measurement
outcomes by postselection — the quantum state stays consistent with the forced
branch. `resume_with_measurement=True` (default) falls back to normal
simulated measurement once a shot's list is exhausted.

```python
from selene_sim import QuantumReplay, Quest
sim = QuantumReplay(simulator=Quest(), measurements=[[True, True]],
                    resume_with_measurement=True)
```

## MPS (matrix product state) — cloud only

**Not in local selene-sim** — there is no runnable local example; it requires
a [Quantinuum Nexus](https://docs.quantinuum.com/nexus/) account and the
`qnexus` client:

```python
import qnexus as qnx  # included in selene/requirements.txt; cloud credentials required

config = qnx.SelenePlusConfig(
    n_qubits=100,
    runtime=qnx.models.SimpleRuntime(),
    error_model=qnx.models.NoErrorModel(),
    simulator=qnx.models.MatrixProductStateSimulator(
        backend="auto",       # cpu / gpu / auto
        seed=123141,
        zero_threshold=0.01,  # truncation threshold
        chi=128,              # max bond dimension
    ),
)
```

- Memory `n * 2^4 * chi^2` bytes; runtime O(n * chi^3). Two-qubit gates truncate
  via SVD (controlled approximation).
- Good: limited entanglement, near-local connectivity, shallow variational
  circuits. Bad: deep random circuits (volume-law entanglement).
- When the statevector fits comfortably, prefer it. chi < 256: try the CPU
  backend before GPU.
- Nexus allocation: statevector/MPS 1 vCPU + 4 GB; stabilizer/coinflip 1 vCPU + 2 GB.

## Extensibility

Simulators are plugins (`selene_core.Simulator`). Third-party simulators can be
added via the extensibility API; see `selene-core/examples/simulator` in the
repo (https://github.com/Quantinuum/selene).
