"""Generate QIR from a pytket circuit, upload it, and submit it.

Requires: pip install -r qnexus/requirements.txt && pip install pytket-qir

Verified compatibility (qnexus 0.52 / Platform v26.2):
- H2 devices accept pytket-qir output (ADAPTIVE profile) as well as Guppy
  hugr-qir bitcode (decoded via ExecutionResultRef.download_h2_qsysresult();
  see the guppyonh2 skill) — validated here on the free H2-1SC checker; the
  same ref runs on H2-1E/H2-1 (billable).
- Helios/Selene reject pytket-qir output (their QIR dialect has no
  __quantum__qis__read_result__body -> 422 compile error). Use HUGR (guppy)
  for Helios-generation targets instead — see example 07.
"""

from datetime import datetime

import qnexus as qnx
from pytket import Circuit
from pytket.qir import QIRFormat, QIRProfile, pytket_to_qir

project = qnx.projects.get_or_create(name="qnexus-skill-examples")
qnx.context.set_active_project(project)

# --- Build a circuit and convert it to QIR --------------------------------
circuit = Circuit(2, 2)
circuit.H(0).CX(0, 1)
circuit.Measure(0, 0).Measure(1, 1)

qir_bytes = pytket_to_qir(
    circuit,
    name="bell_qir",
    qir_format=QIRFormat.BINARY,     # bitcode; STRING gives readable LLVM IR
    profile=QIRProfile.ADAPTIVE,     # profile accepted by Quantinuum systems
)

# --- Upload ---------------------------------------------------------------
qir_ref = qnx.qir.upload(qir=qir_bytes, name="bell-qir")
print(f"Uploaded QIR {qir_ref.id}")
print(qir_ref.download_qir()[:4], "... (bitcode)")  # b'BC\\xc0\\xde'

# --- Submit to the free H2-1 syntax checker -------------------------------
job = qnx.start_execute_job(
    programs=[qir_ref],
    n_shots=[100],
    backend_config=qnx.QuantinuumConfig(device_name="H2-1SC"),
    name=f"bell-qir-sc-{datetime.now():%Y%m%d-%H%M%S}",
)
status = qnx.jobs.wait_for(job)
print(f"H2-1SC syntax check of QIR: {status.status.name}")

# A billable run would reuse qir_ref with device_name="H2-1E"/"H2-1" and
# max_cost= — only with the user's explicit approval.

# Alternative without pytket-qir: submit a plain CircuitRef to Quantinuum
# systems *as* QIR (server-side conversion):
#   from qnexus.models.language import Language
#   qnx.start_execute_job(programs=[circuit_ref], n_shots=[100],
#                         backend_config=..., language=Language.QIR, name=...)
