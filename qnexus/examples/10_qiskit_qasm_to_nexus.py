"""Take a qiskit circuit (or QASM text) and run it on Nexus.

Two routes, depending on the target generation:
  A. H2: qiskit/QASM -> pytket Circuit -> upload -> compile ->
     execute. Tested on the free H2-1SC checker.
  B. Helios: qiskit/QASM -> pytket -> guppy.load_pytket -> HUGR -> execute.
     Helios takes HUGR/QIR, not pytket circuits. Tested on Helios-1SC.

Requires: pip install -r qnexus/requirements.txt && pip install "qnexus[qiskit]"
"""

from datetime import datetime

import qnexus as qnx
from guppylang import guppy
from guppylang.std.builtins import array, output
from guppylang.std.quantum import collect_measurements, measure_array, qubit
from pytket.extensions.qiskit import qiskit_to_tk
from pytket.qasm import circuit_from_qasm_str
from qiskit import QuantumCircuit

project = qnx.projects.get_or_create(name="qnexus-skill-examples")
qnx.context.set_active_project(project)
stamp = f"{datetime.now():%Y%m%d-%H%M%S}"

# --- Inputs: a qiskit circuit, and the same thing as QASM -----------------
qc = QuantumCircuit(2)
qc.h(0)
qc.cx(0, 1)
qc.measure_all()

qasm_text = """OPENQASM 2.0;
include "qelib1.inc";
qreg q[2];
creg c[2];
h q[0];
cx q[0],q[1];
measure q -> c;
"""

tk_from_qiskit = qiskit_to_tk(qc)               # qiskit -> pytket
tk_from_qasm = circuit_from_qasm_str(qasm_text)  # QASM  -> pytket
qnx.circuits.upload(circuit=tk_from_qasm, name="qasm-bell")  # same flow from QASM

# ========================================================================
# Route A - H2: upload the pytket circuit, compile, execute
# ========================================================================
ref = qnx.circuits.upload(circuit=tk_from_qiskit, name="qiskit-bell")

compiled_refs = qnx.compile(
    programs=[ref],
    backend_config=qnx.QuantinuumConfig(device_name="H2-1SC"),
    name=f"compile-qiskit-bell-{stamp}",
)
print(f"Compiled for H2-1: {compiled_refs[0].download_circuit().n_gates} gates")

job = qnx.start_execute_job(
    programs=compiled_refs,
    n_shots=[100],
    backend_config=qnx.QuantinuumConfig(device_name="H2-1SC"),  # free check
    name=f"execute-qiskit-bell-sc-{stamp}",
)
print(f"H2-1SC execute (syntax check): {qnx.jobs.wait_for(job).status.name}")
# Real H2 counts: same call with device_name="H2-1E"/"H2-1" + max_cost= —
# billable, needs the user's explicit approval.

# ========================================================================
# Route B - Helios: bridge to guppy, compile to HUGR, execute
# ========================================================================
# guppy owns measurement: load a measurement-free version of the circuit.
qc_nomeas = QuantumCircuit(2)
qc_nomeas.h(0)
qc_nomeas.cx(0, 1)
tk_nomeas = qiskit_to_tk(qc_nomeas)

circ_fn = guppy.load_pytket("circ_fn", tk_nomeas)  # borrows array[qubit, 2]


@guppy
def main() -> None:
    qs = array(qubit() for _ in range(2))
    circ_fn(qs)
    output("c", collect_measurements(measure_array(qs)))


hugr_ref = qnx.hugr.upload(hugr_package=main.compile(), name="qiskit-bell-hugr")

job = qnx.start_execute_job(
    programs=[hugr_ref],
    n_shots=[100],
    backend_config=qnx.HeliosConfig(system_name="Helios-1SC"),  # free check
    name=f"execute-qiskit-bell-helios-sc-{stamp}",
)
print(f"Helios-1SC execute (syntax check): {qnx.jobs.wait_for(job).status.name}")
# Simulate instead of checking: backend_config=qnx.SeleneConfig(), n_qubits=[2],
# then qnx.jobs.results(job)[0].download_result().collated_counts()
