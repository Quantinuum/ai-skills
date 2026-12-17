# Circuits & Compilation

## Upload / download pytket circuits

```python
from pytket import Circuit
import qnexus as qnx

c = Circuit(2).H(0).CX(0, 1).measure_all()
ref = qnx.circuits.upload(circuit=c, name="bell",
                          description="...", project=None)   # None → active project
c_back = ref.download_circuit()          # pytket Circuit
qnx.circuits.update(ref, name=..., properties=...)   # edit annotations
```

Uploading the same name twice creates two distinct circuits — retrieve by
`id` or use unique names. Find circuits with
`qnx.circuits.get(name=...)` / `get_all(...)` (see projects-context-refs.md).

## From qiskit or QASM

Nexus stores pytket circuits only — convert before uploading:

```python
from pytket.extensions.qiskit import qiskit_to_tk   # pip install pytket-qiskit
tk_circ = qiskit_to_tk(qiskit_circuit)

from pytket.qasm import circuit_from_qasm_str, circuit_from_qasm
tk_circ = circuit_from_qasm_str(qasm_text)          # or circuit_from_qasm(path)

ref = qnx.circuits.upload(circuit=tk_circ, name="from-qiskit")
```

From there the normal compile/execute flow applies unchanged for H2 and
hosted simulators. For Helios-generation targets, bridge to guppy/HUGR and
use `HeliosConfig` instead — see hugr-qir-wasm.md. `tk_to_qiskit` converts
back if needed.

## Compilation

Nexus runs TKET compilation server-side, targeting the gate set and
constraints of the backend in `backend_config`. Two APIs:

### Blocking utility — `qnx.compile`

```python
compiled_refs = qnx.compile(          # DataframableList[CircuitRef]
    programs=[ref],
    backend_config=qnx.QuantinuumConfig(device_name="H2-1SC"),
    name="compile-bell",
    optimisation_level=2,             # 0-3, default 2
    timeout=300.0,                    # default 5 min — raise for big batches
)
compiled = compiled_refs[0].download_circuit()
```

### Non-blocking — `qnx.start_compile_job`

```python
job = qnx.start_compile_job(programs=[ref], backend_config=cfg,
                            name="compile-bell", optimisation_level=2)
qnx.jobs.wait_for(job)                          # or poll qnx.jobs.status(job)
result_refs = qnx.jobs.results(job)             # DataframableList[CompilationResultRef]
compiled_ref = result_refs[0].get_output()      # CircuitRef of compiled circuit
original_ref = result_refs[0].get_input()
```

### Inspecting compilation passes

```python
passes = result_refs[0].get_passes()   # DataframableList[CompilationPassRef]
passes.df()                            # pass_name + input/output circuit per pass
one = passes[2].get_output().download_circuit()
```

Pass-level circuits are stored only if `start_compile_job(...,
skip_intermediate_circuits=False)`; the default (True) skips them to
save database quota.

## Notes

- `optimisation_level`: 0 = constraint-solving only, 1 = light peephole,
  2 = full default, 3 = heaviest (may be slow for large circuits).
- Compilation consumes the free `compilation` quota
  (`qnx.quotas.get("compilation")`), never HQCs.
- Compiling *for* a device (e.g. `device_name="H2-1"`) does not submit
  anything to that device — targeting billable hardware in a compile job is
  safe and free.
- `hypertket_config=` enables HyperTKET compilation where available.
- You can also compile locally with pytket extensions and upload the result;
  server-side compilation is preferred because input, output, and passes are
  all recorded and shareable.
