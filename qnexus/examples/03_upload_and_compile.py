"""Upload a pytket circuit and compile it server-side for an H2 target.

Compilation is free (compilation quota) even when targeting billable
hardware — it only rewrites the circuit for the target's gate set.
"""

from datetime import datetime

import qnexus as qnx
from pytket import Circuit

project = qnx.projects.get_or_create(name="qnexus-skill-examples")
qnx.context.set_active_project(project)

# --- Upload ---------------------------------------------------------------
circuit = Circuit(2, name="bell")
circuit.H(0).CX(0, 1).measure_all()
ref = qnx.circuits.upload(circuit=circuit, name="bell-to-compile")
print(f"Uploaded circuit {ref.id}")

# --- Compile (non-blocking API, so we can inspect the job) ---------------
# Target the free H2-1 syntax checker's gate set (same as H2-1 hardware).
job = qnx.start_compile_job(
    programs=[ref],
    backend_config=qnx.QuantinuumConfig(device_name="H2-1SC"),
    name=f"compile-bell-{datetime.now():%Y%m%d-%H%M%S}",
    optimisation_level=2,
    skip_intermediate_circuits=False,  # keep per-pass circuits for inspection
)
qnx.jobs.wait_for(job)

# --- Inspect results ------------------------------------------------------
compilation_ref = qnx.jobs.results(job)[0]  # CompilationResultRef
compiled_circuit = compilation_ref.get_output().download_circuit()
print(f"\nOriginal:  {circuit.n_gates} gates, depth {circuit.depth()}")
print(f"Compiled:  {compiled_circuit.n_gates} gates, depth {compiled_circuit.depth()}")
print(f"Gate set:  {sorted({str(g.op.type) for g in compiled_circuit})}")

print("\nCompilation passes:")
print(compilation_ref.get_passes().df()[["pass name"]].to_string())

# Blocking one-liner alternative:
#   compiled_refs = qnx.compile(programs=[ref], backend_config=cfg, name="...")
#   compiled = compiled_refs[0].download_circuit()
