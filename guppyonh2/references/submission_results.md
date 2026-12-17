# Check, execute and retrieve Guppy QIR through Nexus

Use the qnexus skill for authentication and account/project/device discovery
when available. Start with the user's explicitly selected project and account.

## Compile/upload once and syntax-check the program

After [compilation](setup.md), upload the binary bitcode:

```python
from uuid import uuid4
import qnexus as qnx
from qnexus.models.language import Language

# project: the user's selected Nexus project reference.
suffix = uuid4().hex[:12]
program = qnx.qir.upload(qir=bitcode, name=f"guppy-h2-{suffix}", project=project)
checker = qnx.start_execute_job(
    programs=[program], n_shots=[32], project=project, language=Language.QIR,
    backend_config=qnx.QuantinuumConfig(device_name="H2-2SC"),
    name=f"guppy-h2-check-{suffix}",
)
print(checker.id)
status = qnx.jobs.wait_for(checker, timeout=300)
print(status)
print(qnx.jobs.cost(checker))
```

Use `H2-2SC` for H2-2, `H2-1SC` for H2-1, or `Reimei-1SC` for Reimei-1.
Authorize the remote workflow and confirm access before uploading. Require
syntax-checker completion for the exact program intended for execution. It
returns dummy results and a cost estimate, not mathematical correctness or
hardware fidelity.

## Execute the same checked QIRRef after approval

Do not recompile or upload another program between checking and execution:

```python
# approved_ceiling: the HQC ceiling approved for this exact job.
job = qnx.start_execute_job(
    programs=[program], n_shots=[32], project=project, language=Language.QIR,
    backend_config=qnx.QuantinuumConfig(
        device_name="H2-2E", noisy_simulation=False,
    ),
    max_cost=approved_ceiling, name=f"guppy-h2-execute-{suffix}",
)
print(job.id)
```

Resolve current device access, quota and the cost estimate; obtain explicit
confirmation immediately before billed execution. Select `H2-1E`, `H2-2E`,
`Reimei-1E`, or actual `H2-1`/`H2-2`/`Reimei-1` hardware as requested
(`noisy_simulation` applies only to `*E` emulators; omit it on hardware targets).
Emulator names do not imply free usage.

## Retrieve typed Guppy outputs through qnexus

For a single-program H2 or Reimei execution, use the SDK conversion method:

```python
qnx.jobs.wait_for(job, timeout=300)
refs = list(qnx.jobs.results(job))
if len(refs) != 1:
    raise ValueError("Select the expected program result explicitly")
ref = refs[0]
if ref.get_input().id != program.id:
    raise ValueError("Result belongs to a different input program")
info = ref.download_backend_info()
if not info.device_name.startswith(("H2-", "Reimei-")) or info.device_name.endswith("SC"):
    raise ValueError("Expected H2 or Reimei execution results, not syntax-checker data")
decoded = ref.download_h2_qsysresult()
rows = [dict(shot.entries) for shot in decoded.results]
if len(rows) != 32:
    raise ValueError("Partial result: preserve decoded data and job ID")
print(rows)
```

`ExecutionResultRef.download_h2_qsysresult()` requires `hugr-qir>=0.3.0`
(bundled as `0.4.2` in `quantinuum-nexus~=26.2.0`) and is
for Guppy-generated `hugr-qir` programs executed on H2 or Reimei. It downloads the pytket
BackendResult and calls the official `backendresult_to_qsysresult` converter
(`hugr_qir.h2_helpers.results.backendresult_to_qsysresult`; note that in
`qnexus 0.52.0`, `download_h2_qsysresult()` still imports the deprecated
`hugr_qir.h_series_helpers.results` alias internally, so under `-Werror` call
`backendresult_to_qsysresult(ref.download_result())` directly).
This reconstructs Guppy bool/int/nat/array outputs from typed registers; it is
not a generic QIR bitcode/text decoder. Do not infer widths from first-shot
values or silently reinterpret RNG words. Report conversion failures upstream
and retain raw data separately via `ref.download_result()` when diagnosing them.

Check the program's expected output tags, types and mathematical invariants.
For Bell joint counts:

```python
from collections import Counter
counts = Counter((row["result_0"], row["result_1"]) for row in rows)
print(counts)
```

`wait_for` raises on job failure. The 300-second budget is configurable and may
expire while an H2 job is queued; retain its ID and resume waiting/retrieval
later, rather than resubmitting. An ambiguous submission also requires
reconciliation before retrying.

[qir_job_workflow.py](../examples/qir_job_workflow.py) provides the complete
Bell workflow. Its default run compiles real QIR but mocks SDK calls, checking
that syntax checking and execution reuse one uploaded reference. It exercises
the SDK H2 converter using synthetic readouts without remote calls. The
`--job-id`, `--expected-shots` and `--timeout` options retrieve an existing job.

Sources: [Nexus QIR submission](https://docs.quantinuum.com/nexus/trainings/notebooks/basics/qir/qir_submission.html),
[syntax checkers](https://docs.quantinuum.com/systems/user_guide/hardware_user_guide/access.html).
