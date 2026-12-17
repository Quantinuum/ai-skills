"""Signed five-term H2-form LCU; verify its unnormalized projected Choi matrix.

Coefficients are illustrative, NOT a molecular calculation. Supply geometry,
basis, fermion mapping, tapering sector and energy-offset convention for real H2.
Run: python examples/block_h2_lcu.py
"""
import numpy as np
import zixy.qubit.pauli as zqp
from guppylang import guppy
from guppylang.std.builtins import array, dagger, comptime
from guppylang.std.debug import state_output
from guppylang.std.quantum import qubit, h, cx, discard_array
from guppyalgos.algorithms.block_encoding.lcu import LCU, LCUData, build_unary_iteration_select
from guppyalgos.algorithms.state_preparation import multiplexor_prep
from guppyalgos.utils import qarray
from guppyalgos.utils.guppy.array import join_arrays
from selene_sim import Quest

HAMILTONIAN = zqp.RealTermSum.from_str(
    "(-0.35, I0 I1), (0.40, Z0), (-0.40, Z1), (-0.01, Z0 Z1), (0.18, X0 X1)"
)
DATA = LCUData.from_hamiltonian(HAMILTONIAN)
N_PREP = DATA.n_prep_qubits
# PREPARE uses sqrt(abs(c)/alpha); SELECT supplies sign/complex phase.
# Five terms need three address qubits; multiplexor_prep zero-pads to eight.
prepare = multiplexor_prep(DATA.amplitudes)
select = build_unary_iteration_select(DATA)


@guppy
def unprepare(prep: array[qubit, N_PREP]) -> None:
    with dagger:
        prepare(prep)


@guppy
def block(prep: array[qubit, N_PREP], state: array[qubit, 2]) -> None:
    LCU(prepare, select, unprepare).compose(prep, state)


def projected_choi(circuit, n_prep=N_PREP, extra_qubits=None, measured_workspace=False):
    """Recover all four columns in one coherent run, including relative phases.

    Circuit signature is (array[qubit,n_prep], array[qubit,2])->None.
    Only one physically irrelevant overall phase may be removed by the caller.
    """
    if extra_qubits is None:
        extra_qubits = max(n_prep - 1, 0)

    @guppy
    def main() -> None:
        prep = qarray(n_prep)
        state = qarray(2)
        reference = qarray(2)
        h(reference[0])
        h(reference[1])
        cx(reference[0], state[0])
        cx(reference[1], state[1])
        circuit(prep, state)
        # One ordered register makes logical-to-physical ordering explicit.
        joined = join_arrays(prep, state, comptime(n_prep + 2))
        all_qubits = join_arrays(joined, reference, comptime(n_prep + 4))
        state_output("choi", all_qubits)
        discard_array(all_qubits)

    main.check()
    shot = main.emulator(n_qubits=n_prep + 4 + extra_qubits).with_seed(7).run().results[0]
    traced = Quest.extract_states_dict(shot.entries)["choi"]
    # QuEST state index bit k belongs to physical qubit k. Rearrange to logical
    # [prep..., state..., reference...] with prep[0] least significant.
    ids = traced.specified_qubits
    remaining = [q for q in range(traced.total_qubits) if q not in ids]
    axes = [traced.total_qubits - 1 - q for q in remaining + list(reversed(ids))]
    by_ancilla = traced.state.reshape([2] * traced.total_qubits).transpose(axes).reshape(2**len(remaining), -1)
    workspace_row = 0
    if measured_workspace:
        # Measurement-based AND uncompute can leave a discarded physical bit
        # at 1. Require exactly one occupied workspace basis state: no residual
        # entanglement, no renormalization, and no postselection on that outcome.
        occupied = np.flatnonzero(np.linalg.norm(by_ancilla, axis=1) > 1e-9)
        assert len(occupied) == 1, "Workspace is entangled with logical registers"
        workspace_row = int(occupied[0])
    else:
        np.testing.assert_allclose(by_ancilla[1:], 0, atol=1e-9)
    # Project PREPARE onto zero without renormalization. vec(A)/2 is the Choi state.
    return by_ancilla[workspace_row][::2**n_prep].reshape(4, 4).T * 2


def assert_block(actual, expected):
    # A single common phase accounts for compiler gate conventions. Never align
    # columns separately: that would hide incorrect relative coefficient signs.
    overlap = np.vdot(expected, actual)
    phase = overlap / abs(overlap)
    np.testing.assert_allclose(actual / phase, expected, atol=1e-8, rtol=0)
    print(f"Common phase={phase:.8g}; raw max error={np.max(np.abs(actual-expected)):.3g}")
    return float(np.max(np.abs(actual / phase - expected)))


def main():
    # Explicit independent dense matrix in |q1 q0> order.
    identity, z, x = np.eye(2), np.diag([1, -1]), np.array([[0, 1], [1, 0]])
    hamiltonian = (-0.35*np.eye(4) + 0.40*np.kron(identity, z)
                   - 0.40*np.kron(z, identity) - 0.01*np.kron(z, z)
                   + 0.18*np.kron(x, x))
    error = assert_block(projected_choi(block), hamiltonian / DATA.l1_norm)
    print(f"LCU alpha={DATA.l1_norm:.8g}; terms={DATA.n_terms}; address={N_PREP}; max block error={error:.3g}")
    print("Success probability for input psi is ||H psi||^2 / alpha^2; do not renormalize the block.")


if __name__ == "__main__":
    main()
