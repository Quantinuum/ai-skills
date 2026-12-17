# Guppy/HUGR, QIR, and WASM programs

Nexus executes three program formats beyond pytket circuits. HUGR (compiled
guppy) runs on **Selene emulators and Helios-generation systems only**; QIR
runs on **H2/Reimei (`QuantinuumConfig`)** when produced by `pytket-qir` or
`hugr-qir`, or on **Selene/Helios** when produced in the Helios QIR dialect;
WASM modules extend hybrid circuits and Guppy programs with classical functions.

## Guppy → HUGR → Nexus

```python
from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.quantum import cx, h, measure, qubit

@guppy
def bell() -> None:
    q1, q2 = qubit(), qubit()
    h(q1)
    cx(q1, q2)
    output("q1", measure(q1).read())
    output("q2", measure(q2).read())

# hugr_package accepts Package, PackagePointer, Hugr[Module], or raw HUGR bytes:
hugr_ref = qnx.hugr.upload(hugr_package=bell.compile(), name="bell-hugr")

job = qnx.start_execute_job(
    programs=[hugr_ref], n_shots=[100], n_qubits=[2],
    backend_config=qnx.SeleneConfig(),
    name="bell-selene",
)
qnx.jobs.wait_for(job)
qsys_result = qnx.jobs.results(job)[0].download_result()  # hugr QsysResult
qsys_result.collated_counts()   # Counter of (('q1','0'),('q2','0')) style keys
```

Guppylang v1.2 idioms: `output(tag, measure(q).read())`, compile with
`fn.compile()`. In `qnexus 0.52.x`, `qnx.hugr.upload(hugr_package=...)` also
accepts serialized HUGR `bytes` (e.g. `Path("prog.hugr").read_bytes()` or
`bell.compile().to_bytes()`). (For local emulation without Nexus, use the
`selene` skill instead; for writing Guppy itself, the `guppylang` skill.)

### Existing pytket/qiskit circuit → Helios via guppy

Helios-generation targets take HUGR, not pytket circuits — bridge with
`guppy.load_pytket` (strip terminal measurements first; guppy owns
measurement):

```python
from guppylang import guppy
from guppylang.std.builtins import array, output
from guppylang.std.quantum import collect_measurements, measure_array, qubit

tk_circ = ...                      # pytket Circuit, NO measurements
circ_fn = guppy.load_pytket("circ_fn", tk_circ)   # borrows array[qubit, n]

@guppy
def main() -> None:
    qs = array(qubit() for _ in range(2))
    circ_fn(qs)
    output("c", collect_measurements(measure_array(qs)))

hugr_ref = qnx.hugr.upload(hugr_package=main.compile(), name="from-pytket")
```

Qiskit input: convert with `qiskit_to_tk` first (see
circuits-and-compilation.md). If the circuit uses exotic gates, apply
`DecomposeBoxes()` + `AutoRebase({OpType.H, OpType.Rz, OpType.CX})` before
loading, or the HUGR will contain opaque ops that fail at runtime.

## Backend configs for HUGR/QIR

### SeleneConfig — hosted Selene emulator (simulation quota, free tier)

```python
qnx.SeleneConfig(
    simulator=StatevectorSimulator(seed=None),   # default
    #         StabilizerSimulator(angle_threshold=1e-8)   Clifford only, big n
    #         CoinflipSimulator(bias=0.5)                 no quantum state
    #         ClassicalReplaySimulator(measurements=[[...]])  force outcomes
    runtime=SimpleRuntime(seed=None),
    error_model=NoErrorModel(),
    #           DepolarizingErrorModel(p_1q=, p_2q=, p_meas=, p_init=)
)
```

Pass `n_qubits=` per program on `qnx.execute(..., n_qubits=[10])` or
`qnx.start_execute_job(..., n_qubits=10)` (not on `SeleneConfig`, where
`n_qubits` is deprecated and ignored). Simulator/runtime/error-model classes
import from `qnexus.models`. Full noise-model options (incl. `HeliosErrorParams`
tuning): devices-and-backends.md § Custom noise models.

### SelenePlusConfig — advanced simulators/runtimes

Adds `MatrixProductStateSimulator(chi=, truncation_fidelity=, backend="auto"|
"cpu"|"cuda", precision=32|64)` for >32-qubit low-entanglement programs,
`HeliosRuntime()` (realistic Helios compilation/scheduling), and
`QSystemErrorModel(name="alpha")` / `HeliosCustomErrorModel` device noise.

### HeliosConfig — Helios QPUs, emulators, checkers

```python
qnx.HeliosConfig(
    system_name="Helios-1",     # "Helios-1E", "Helios-1E-lite", "Helios-1SC"
    emulator_config=...,        # HeliosEmulatorConfig for *E / *E-lite targets
    options=...,                # QuantinuumOptions (e.g. DD, leakage repump, Iceberg)
)
```

`system_name` follows the same billing suffix rules as H2 `device_name` —
`Helios-1` is billable hardware, `Helios-1E` is the billed hosted emulator,
`Helios-1E-lite` uses simulation quota, and `Helios-1SC` is the free checker.
Always use `HeliosConfig` for Helios-generation targets, and pass `max_cost=` on
`qnx.execute` / `qnx.start_execute_job`. For server-side Iceberg autoencoding on
Helios in Nexus Console, see
<https://docs.quantinuum.com/guppy/ft/examples/iceberg_encoding.html>.

## QIR

Generate QIR from a pytket circuit (`pytket-qir`) or a Guppy program
(`hugr-qir`), upload binary bitcode, and submit:

```python
from pytket.qir import pytket_to_qir, QIRFormat, QIRProfile   # pip install pytket-qir

qir_bytes = pytket_to_qir(circ, name="bell_qir",
                          qir_format=QIRFormat.BINARY,
                          profile=QIRProfile.ADAPTIVE)
qir_ref = qnx.qir.upload(qir=qir_bytes, name="bell-qir")

job = qnx.start_execute_job(
    programs=[qir_ref], n_shots=[100],
    backend_config=qnx.QuantinuumConfig(device_name="H2-1SC"),  # free check
    name="qir-check",
)
```

Which backends accept an uploaded `QIRRef` (`qnexus 0.52` / Platform v26.2):

- **H2 (`QuantinuumConfig`)** — accepts `pytket-qir` (`ADAPTIVE` profile) and
  `hugr-qir` (`target="quantinuum-hardware"`, `OutputFormat.BITCODE`; see the
  `guppyonh2` skill). Validate on `H2-1SC` / `H2-2SC` first, then run the same
  ref on `H2-1E`/`H2-1` (billable — confirm with the user, pass `max_cost=` on
  `start_execute_job`).
- **Helios (`HeliosConfig`) / Selene** — accept QIR in the Helios dialect
  only. Every current `pytket-qir` profile emits
  `__quantum__qis__read_result__body`, which Helios rejects with a 422
  `Unsupported QIR QIS function` compile error. For Helios-generation targets
  submit HUGR (Guppy) instead, or QIR from a Helios-aware toolchain.

Results:
- On Qsys backends (Selene / Helios), QIR jobs download via
  `ref.download_result()` as `QIRResult` (`.results` string;
  `version=ResultVersions.RAW` → `QsysResult`).
- On H2, `pytket-qir` jobs follow the pytket `BackendResult` path via
  `ref.download_result()`, while Guppy `hugr-qir` jobs decode typed Guppy
  bool/int/nat/array outputs directly into a `QsysResult` via
  `ref.download_h2_qsysresult()` (requires `hugr-qir>=0.3.0`, bundled in
  `quantinuum-nexus~=26.2.0`).

Related: `language=Language.QIR` on `start_execute_job` submits a plain
`CircuitRef` (or `QIRRef`) to Quantinuum systems as QIR.

## WASM modules (hybrid circuits)

Pytket circuits can call classical WASM functions mid-circuit:

```python
from pytket.wasm import WasmFileHandler
wfh = WasmFileHandler("arith.wasm")
wasm_ref = qnx.wasm_modules.upload(wasm_module_handler=wfh, name="arith")

# circuit built with c.add_wasm_to_reg(...) referencing wfh
job = qnx.start_execute_job(programs=[circ_ref], n_shots=[100],
                            backend_config=qnx.QuantinuumConfig(device_name="H2-1E"),
                            wasm_module=wasm_ref, max_cost=10, name="hybrid-run")
```

## GPU decoder configs (QEC experiments, Helios)

`qnx.gpu_decoder_configs.upload(gpu_decoder_config=<yaml str>, name=...)` and
pass the ref as `gpu_decoder_config=` on `start_execute_job`.

## Costing HUGR/QIR and runtime traces

`qnx.hugr.cost_confidence(programs=..., n_shots=..., system_name="Helios-1", target_region="us")`
and `qnx.qir.cost_confidence(...)` estimate `(cost, confidence)` in HQCs before
submission (`qnx.hugr.cost` / `qnx.qir.cost` are deprecated in `qnexus 0.52+`); free
(syntax-checker backed). Runtime traces of an executed job:
`qnx.jobs.runtime_traces(job)` → refs with `.download_runtime_traces()`
(requires `selene-core`, bundled in `quantinuum-nexus~=26.2.0`).
