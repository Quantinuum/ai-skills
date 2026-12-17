---
name: selene
description: Use when running, testing, or debugging Guppy (guppylang), HUGR, or QIR programs with Selene (selene-sim), Quantinuum's emulator - e.g. picking a simulator (Quest, Stim, Coinflip, replay, MPS), running shots, adding noise/error models, forcing measurement outcomes to test branches, extracting circuit traces or gate-count metrics, or diagnosing panics, hangs, and timeouts in emulation runs.
---

# Selene (selene-sim)

## Overview

Selene is Quantinuum's emulation framework for hybrid quantum-classical
programs. This skill targets **selene-sim 0.3.8** (`selene-core 0.3.4`,
`selene-formats 0.2.1`, `selene-hugr-qis-compiler 0.5.4`) as shipped in the
[Quantinuum Nexus Developer Platform v26.2](https://docs.quantinuum.com/platform/releases/)
(`quantinuum-nexus~=26.2.0`, CPython `>=3.12, <3.15`; Python 3.14 is unsupported
on Intel macOS). Core loop: compile a program (guppy -> HUGR, or QIR) with
`runner = build(...)`, execute with
`runner.run_shots(simulator, n_qubits, n_shots, ...)`, wrap results in
`QsysResult` (from `hugr.qsystem.result`). Simulators, error models, runtimes,
and event hooks are independent plugins passed as keyword arguments.

```python
from selene_sim import build, Quest
from hugr.qsystem.result import QsysResult

runner = build(main.compile())
res = QsysResult(runner.run_shots(Quest(), n_qubits=4, n_shots=100))
print(res.collated_counts())
```

For writing the guppy programs themselves, use the guppylang skill.

## Quick reference

| Task | API | Details |
|---|---|---|
| Install | `pip install -r selene/requirements.txt` (`quantinuum-nexus~=26.2.0` + `qir-qis`) | [workflow.md](references/workflow.md) |
| Build & run | `build(hugr_or_qir)`, `runner.run_shots(...)`, `runner.run(...)` | [workflow.md](references/workflow.md) |
| Read results | `QsysResult(...)`, `.collated_counts()`, `.results[i].entries` | [workflow.md](references/workflow.md) |
| Pick a simulator | `Quest()` exact but memory-limited; `Stim()` Clifford, 1000s of qubits; `Coinflip(bias)` cost/syntax only | [simulators.md](references/simulators.md) |
| Force branch outcomes | `ClassicalReplay(measurements=[[...]])`; `QuantumReplay(simulator=..., measurements=...)` | [simulators.md](references/simulators.md) |
| Statevector too large, low entanglement | MPS — cloud only, via Nexus `SelenePlusConfig` + `MatrixProductStateSimulator(chi=...)` | [simulators.md](references/simulators.md) |
| Add noise | `error_model=DepolarizingErrorModel(p_1q, p_2q, p_meas, p_init)` or `SimpleLeakageErrorModel(p_leak, leak_measurement_bias)` | [error-models.md](references/error-models.md) |
| Runtime choice | `runtime=SimpleRuntime()` (default) or `SoftRZRuntime()` (elides rz) | [runtimes.md](references/runtimes.md) |
| Circuit traces / metrics | `extractor = CircuitExtractor(trace_store=trace_store); MultiEventHook([extractor, MetricStore()])` | [event-hooks.md](references/event-hooks.md) |
| Panics, hangs, timeouts | `timeout=`, `parse_results=False` + `postprocess_unparsed_stream`, `exit()` vs `panic()` | [debugging.md](references/debugging.md) |
| Inspect statevector | guppy `state_output(...)` + `Quest.extract_states_dict(shot.entries)` | [debugging.md](references/debugging.md) |
| Reproducibility | `random_seed=` on the run call or any plugin | [workflow.md](references/workflow.md) |

Runnable scripts covering each row: [examples/](examples/) (01 basic, 02
simulators, 03 replay, 04 noise, 05 hooks, 06 debugging, 07 QIR input).

## Common mistakes

- **Hand-rolling counts aggregation.** `QsysResult(...).collated_counts()`
  already collates shots into a `Counter`; don't loop over raw tag pairs.
- **Copying docs-site guppy examples verbatim.** They use guppylang v0.x. On
  v1: `output("c", measure(q).read())` (not `result("c", measure(q))`), and
  `main.compile()` (not `guppy.compile(main)`).
- **Assuming MPS is local.** `selene_sim` has no MPS class; MPS runs only in
  the Nexus cloud (`qnx.SelenePlusConfig`).
- **try/except around shots to survive a panic.** Use `parse_results=False`
  and `postprocess_unparsed_stream(raw)` to keep completed shots and get the
  exception as a value.
- **Reading an event hook before consuming shots.** Hooks populate while the
  shot iterator streams; exhaust it (e.g. wrap in `QsysResult`) first.
- **One event hook only?** No - combine with `MultiEventHook([...])`.
- **Sizing Quest by a fixed qubit limit.** Its statevector needs `2^(n+4)`
  bytes per process; Selene rejects widths above 60 or beyond available memory.
  Around 20 qubits is often practical locally. Use `Stim` for Clifford-only
  programs or cloud MPS when low entanglement makes it suitable.
- **`ClassicalReplay` shots mismatch.** Provide one measurement list per shot
  and set `n_shots` to match; each list must contain exactly one outcome per
  measurement executed along that shot's branch.
