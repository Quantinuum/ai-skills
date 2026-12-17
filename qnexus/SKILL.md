---
name: qnexus
description: Use when interacting with Quantinuum Nexus via the qnexus Python client - e.g. logging in, managing projects/refs, uploading pytket circuits or guppy/HUGR/QIR programs, compiling or executing jobs on H2 or Helios-generation hardware, emulators, and syntax checkers, using Nexus-hosted simulators (Qulacs, Aer, Selene), checking job status, retrieving BackendResult/QsysResult counts, estimating HQC costs, or checking quotas. Trigger on any mention of "Nexus", "qnexus", "qnx.", submitting to Quantinuum devices, or running quantum jobs in the Quantinuum cloud, even if the word "Nexus" is not used.
---

# Quantinuum Nexus (qnexus)

## Overview

`qnexus` is the Python client for Quantinuum Nexus, the cloud platform for
compiling and executing quantum programs on Quantinuum systems and hosted
simulators. Everything lives in a **project**; every
remote object (circuit, program, job, result) is handled through a lightweight
**Ref** that you can filter, save, and pass between API calls.

Core loop:

```python
import qnexus as qnx

qnx.login()  # once; opens browser. qnx.auth.is_logged_in() to check.
project = qnx.projects.get_or_create(name="my-project")
qnx.context.set_active_project(project)

circuit_ref = qnx.circuits.upload(circuit=my_pytket_circuit, name="bell")
results = qnx.execute(          # blocks; see execution-and-results.md
    programs=[circuit_ref], n_shots=[100],
    backend_config=qnx.QulacsConfig(), name="bell-run",
)
print(results[0].get_counts())
```

## Cost safety — read before submitting anything

Backend configuration is generation-specific: use
`QuantinuumConfig(device_name=...)` for H2 and Reimei targets, and
`HeliosConfig(system_name=...)` for every Helios-generation target.
Suffixes one character apart differ by real money:

| Target | Config | Examples | Cost |
|---|---|---|---|
| H2 / Reimei hardware | `QuantinuumConfig` | `H2-1`, `H2-2`, `Reimei-1` | **Billable (HQC quota)** — never submit without the user's explicit confirmation |
| Helios hardware | `HeliosConfig` | `Helios-1` | **Billable (HQC quota)** — never submit without the user's explicit confirmation |
| H2 / Reimei hosted emulator | `QuantinuumConfig` | `H2-1E`, `H2-2E`, `Reimei-1E` | **Consumes HQC-equivalent quota** — confirm first |
| Helios hosted emulator | `HeliosConfig` | `Helios-1E` | **Consumes HQC-equivalent quota** — confirm first |
| Syntax checker | matching generation config | `H2-1SC`, `H2-2SC`, `Reimei-1SC`, `Helios-1SC` | Free — validates program, returns no counts |
| Nexus-hosted lite emulator / simulator | `QuantinuumConfig` (`H2-1LE`), `HeliosConfig` (`Helios-1E-lite`), `QulacsConfig`, `AerConfig`, or `SeleneConfig` | service-managed | Simulation quota only (not billed) |

Default to a syntax checker or a hosted simulator for testing; estimate with
`qnx.circuits.cost(...)` (H2 circuits), `qnx.hugr.cost_confidence(...)`,
`qnx.qir.cost_confidence(...)`, or a syntax-checker job (`qnx.jobs.cost(sc_job)`
for Reimei circuits), and pass `max_cost=` to `qnx.execute` / `qnx.start_execute_job`
before any billable submission.

## Quick reference

| Task | API | Details |
|---|---|---|
| Install | `pip install -r qnexus/requirements.txt` (`quantinuum-nexus~=26.2.0`) | [setup-auth.md](references/setup-auth.md) |
| Login / logout | `qnx.login()`, `qnx.auth.is_logged_in()`, `qnx.logout()` | [setup-auth.md](references/setup-auth.md) |
| Projects & context | `qnx.projects.get_or_create(...)`, `qnx.context.set_active_project(...)` | [projects-context-refs.md](references/projects-context-refs.md) |
| Find things (Refs) | `qnx.<module>.get(...)` / `.get_all(...)` → iterator → `.list()`, `.df()` | [projects-context-refs.md](references/projects-context-refs.md) |
| Upload / download circuits | `qnx.circuits.upload(circuit=...)`, `ref.download_circuit()` | [circuits-and-compilation.md](references/circuits-and-compilation.md) |
| Compile | `qnx.compile(...)` (blocking) or `qnx.start_compile_job(...)` | [circuits-and-compilation.md](references/circuits-and-compilation.md) |
| Execute | `qnx.execute(...)` (blocking) or `qnx.start_execute_job(...)` | [execution-and-results.md](references/execution-and-results.md) |
| Job status / wait / cancel | `qnx.jobs.status(job)`, `qnx.jobs.wait_for(job)`, `qnx.jobs.cancel(job)` | [execution-and-results.md](references/execution-and-results.md) |
| Results | `ref.download_result()` → `BackendResult`/`QsysResult`/`QIRResult`; H2 Guppy QIR: `ref.download_h2_qsysresult()` | [execution-and-results.md](references/execution-and-results.md) |
| Partial results while running | `qnx.jobs.results(job, allow_incomplete=True)` | [execution-and-results.md](references/execution-and-results.md) |
| Qiskit / QASM input | `qiskit_to_tk(...)`, `circuit_from_qasm_str(...)` → upload | [circuits-and-compilation.md](references/circuits-and-compilation.md) |
| Pick a backend | H2/Reimei: `QuantinuumConfig`; Helios: `HeliosConfig`; hosted simulators: `QulacsConfig`/`AerConfig`/`SeleneConfig` | [devices-and-backends.md](references/devices-and-backends.md) |
| Custom noise models | `error_params=UserErrorParams(...)` (H2 E), `error_model=` (Selene/Helios) | [devices-and-backends.md](references/devices-and-backends.md) |
| List devices / quotas | `qnx.devices.get_all(...)`, `qnx.quotas.get_all()` | [devices-and-backends.md](references/devices-and-backends.md) |
| Estimate HQC cost | `qnx.circuits.cost(...)` (H2), `qnx.hugr.cost_confidence(...)`, `qnx.qir.cost_confidence(...)`, `qnx.jobs.cost(job)` | [devices-and-backends.md](references/devices-and-backends.md) |
| Guppy / HUGR / QIR / WASM | `qnx.hugr.upload(...)`, `qnx.qir.upload(...)`, `qnx.wasm_modules.upload(...)` | [hugr-qir-wasm.md](references/hugr-qir-wasm.md) |

Runnable scripts covering each row: [examples/](examples/) (01 auth+devices,
02 projects, 03 upload+compile, 04 qulacs execute, 05 syntax check + cost,
06 job management, 07 guppy/HUGR, 08 partial results, 09 QIR,
10 qiskit/QASM→Nexus, 11 custom noise models).

## Common mistakes

- **Installing `quantinuum-nexus` and trying `import quantinuum_nexus`.**
  `quantinuum-nexus~=26.2.0` is a dependency metapackage only; import `qnexus`
  (and `pytket`, `guppylang`, `hugr_qir`) directly.
- **Putting `max_cost=` on `QuantinuumConfig` or `HeliosConfig`.** In
  `quantinuum-schemas 8.x` / `qnexus 0.52.x`, `max_cost` on backend configs
  emits `UnknownFieldWarning` and is **ignored**! Pass `max_cost=` to
  `qnx.execute(...)` or `qnx.start_execute_job(...)` (only `max_batch_cost=`
  lives on `QuantinuumConfig` / `HeliosConfig` when `attempt_batching=True`).
- **Putting `n_qubits=` on `SeleneConfig`, `SelenePlusConfig`, or
  `HeliosEmulatorConfig`.** `n_qubits` on emulator configs is deprecated and
  ignored (`UnknownFieldWarning`); pass `n_qubits=` on `qnx.execute(...)` or
  `qnx.start_execute_job(...)`.
- **No active project.** Most uploads/jobs need a project: call
  `qnx.context.set_active_project(...)` once, or pass `project=` per call.
- **`qnx.execute`/`qnx.compile` block with `timeout=300.0` (5 min) default.**
  For queued hardware or long sims use `qnx.start_execute_job(...)` +
  `qnx.jobs.wait_for(job, timeout=None)`, or raise the timeout.
- **`n_shots` is per-program on `qnx.execute`.** Blocking `qnx.execute`
  requires a list matching `programs` (`n_shots=[100]` for one program),
  whereas `qnx.start_execute_job` accepts a scalar or a matching list.
- **Two-step result fetch.** `qnx.jobs.results(job)` returns *Refs*; call
  `.download_result()` (or `.download_h2_qsysresult()` for `hugr-qir` Guppy
  programs executed on H2) to get the actual result object.
- **Forgetting measurements.** Shot-based backends need `Circuit.measure_all()`
  (or explicit `Measure`s) — otherwise counts are empty.
- **Expecting counts from a syntax checker.** `*SC` devices only validate;
  the job completes with a trivial/empty result. That's success.
- **`get` vs `get_all`.** `get(...)` errors unless filters match exactly one
  item; `get_all(...)` returns a lazy `NexusIterator` — call `.list()` or
  `.df()` to materialise it.
- **Name collisions.** Uploads with the same name create *new* objects (names
  aren't unique); prefer `qnx.projects.get_or_create` for projects and
  unique job names, e.g. suffix with `datetime.now()`.
- **Wrong Quantinuum Systems config.** `QuantinuumConfig` is for H2 and Reimei
  targets (`H2-*`, `Reimei-*`). Use `HeliosConfig(system_name="Helios-...")`
  for every Helios-generation QPU, emulator, or syntax checker; do not pass a
  `Helios-*` name to `QuantinuumConfig`.
- **HUGR/QIR on the wrong backend.** HUGR programs run only on
  `SeleneConfig`/`SelenePlusConfig`/`HeliosConfig` — not Qulacs/Aer/H2 (for H2,
  compile Guppy HUGR to QIR with `hugr-qir` — see `guppyonh2`). Pytket
  `Circuit`s run on `QuantinuumConfig`, `QulacsConfig`, `AerConfig`, etc.
- **pytket-qir QIR on Helios.** Helios rejects every current pytket-qir
  profile (`read_result` unsupported); pytket-generated QIR runs on H2,
  Helios needs HUGR (guppy — bridge existing circuits with `guppy.load_pytket`).
- **No native qiskit/QASM upload.** Convert to pytket first
  (`qiskit_to_tk` / `circuit_from_qasm_str`), then `qnx.circuits.upload`.
- **Noise config on the wrong surface.** `noisy_simulation`/`error_params`
  only affect `*E` emulators (ignored by `*SC`); Selene noise goes in
  `error_model=`; Qulacs has none. And `SelenePlusConfig` defaults to
  *noisy* (`QSystemErrorModel`), unlike `SeleneConfig`'s ideal default.
- **Custom properties must be declared first** with
  `qnx.projects.add_property(...)` before tagging uploads/jobs with them.
