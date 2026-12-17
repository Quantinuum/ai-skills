"""
Interop: Loading pytket and Qiskit Circuits into Guppy
=======================================================
Source: https://docs.quantinuum.com/guppy/migration_guide.html
        https://docs.quantinuum.com/guppy/faqs.html

Demonstrates:
- guppy.load_pytket() to turn a pytket Circuit into a callable Guppy function
- use_arrays=True (default, takes an array[qubit, n]) vs use_arrays=False
  (takes individual qubit arguments)
- Decomposing unsupported operations with DecomposeBoxes + AutoRebase before loading
- Converting a Qiskit QuantumCircuit via pytket-qiskit's qiskit_to_tk()

pytket ships as a guppylang dependency, so the pytket half always runs.
The Qiskit half needs the optional `pytket-qiskit` package and is skipped if
it isn't installed.
"""

from guppylang import guppy
from guppylang.std.builtins import array, output
from guppylang.std.quantum import collect_measurements, measure_array, qubit
from pytket import Circuit, OpType
from pytket.circuit import CircBox
from pytket.passes import AutoRebase, DecomposeBoxes

# ── 1. A plain pytket circuit, loaded with the default array signature ─────────

bell_circ = Circuit(2)
bell_circ.H(0)
bell_circ.CX(0, 1)

# Default use_arrays=True -> the Guppy function takes one array[qubit, 2].
bell_func = guppy.load_pytket("bell_func", bell_circ)


@guppy
def run_bell() -> None:
    qs = array(qubit() for _ in range(2))
    bell_func(qs)
    output("bell", collect_measurements(measure_array(qs)))


# ── 2. The same circuit with individual qubit arguments ───────────────────────

bell_func_args = guppy.load_pytket("bell_func_args", bell_circ, use_arrays=False)


@guppy
def run_bell_args() -> None:
    qs = array(qubit() for _ in range(2))
    bell_func_args(qs[0], qs[1])  # separate qubit params instead of one array
    output("bell_args", collect_measurements(measure_array(qs)))


# ── 3. Unsupported ops: decompose before loading ──────────────────────────────
# Boxes and exotic gates load as "opaque" operations that the emulator cannot
# execute. Flatten them with DecomposeBoxes, then rebase onto a gateset Guppy
# knows, before calling load_pytket.

inner = Circuit(2)
inner.H(0)
inner.CX(0, 1)

boxed = Circuit(2)
boxed.add_circbox(CircBox(inner), [0, 1])
boxed.CRz(0.5, 0, 1)  # not a Guppy-native gate

DecomposeBoxes().apply(boxed)
AutoRebase({OpType.H, OpType.Rz, OpType.CX}).apply(boxed)

rebased_func = guppy.load_pytket("rebased_func", boxed)


@guppy
def run_rebased() -> None:
    qs = array(qubit() for _ in range(2))
    rebased_func(qs)
    output("rebased", collect_measurements(measure_array(qs)))


# ── 4. Qiskit -> pytket -> Guppy ──────────────────────────────────────────────
# There is no direct Qiskit loader. The supported route is to convert the
# QuantumCircuit to a pytket Circuit with pytket-qiskit, then load_pytket it.

def build_qiskit_program():
    """Return a Guppy entrypoint built from a Qiskit circuit, or None if
    qiskit / pytket-qiskit are not installed."""
    try:
        from qiskit import QuantumCircuit
        from pytket.extensions.qiskit import qiskit_to_tk
    except ImportError:
        return None

    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)
    # Do NOT add qc.measure_all(): let Guppy own measurement and output.

    tk_circ = qiskit_to_tk(qc)
    DecomposeBoxes().apply(tk_circ)
    AutoRebase({OpType.H, OpType.Rz, OpType.CX}).apply(tk_circ)
    qiskit_func = guppy.load_pytket("qiskit_func", tk_circ)

    @guppy
    def run_qiskit() -> None:
        qs = array(qubit() for _ in range(2))
        qiskit_func(qs)
        output("qiskit_bell", collect_measurements(measure_array(qs)))

    return run_qiskit


# ── Run ────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    def counts(prog, tag, n_qubits=2, shots=100, stabilizer=True):
        emu = prog.emulator(n_qubits=n_qubits)
        # Rebasing onto {H, Rz, CX} can introduce non-Clifford Rz angles, which
        # the stabilizer simulator rejects — those need the statevector sim.
        if stabilizer:
            emu = emu.stabilizer_sim()
        res = emu.with_seed(4).with_shots(shots).run()
        tally = {}
        for shot in res.results:
            for key, value in shot.entries:
                if key == tag:
                    bits = "".join(str(b) for b in value)
                    tally[bits] = tally.get(bits, 0) + 1
        return tally

    print("=== pytket circuit loaded with use_arrays=True (default) ===")
    print(counts(run_bell, "bell"))

    print("\n=== same circuit loaded with use_arrays=False ===")
    print(counts(run_bell_args, "bell_args"))

    print("\n=== boxed + non-native circuit, decomposed then rebased ===")
    print(counts(run_rebased, "rebased", stabilizer=False))

    print("\n=== Qiskit -> pytket -> Guppy ===")
    qiskit_prog = build_qiskit_program()
    if qiskit_prog is None:
        print("skipped: install `qiskit` and `pytket-qiskit` to run this section")
    else:
        print(counts(qiskit_prog, "qiskit_bell"))
