"""All Trotter constructors: physical-time conversion and dense semantic checks."""
import numpy as np
from scipy.linalg import expm
import zixy.qubit.pauli as zqp
from guppylang import guppy
from guppylang.std.quantum import qubit, h, discard, discard_array
from guppylang.std.debug import state_output
from selene_sim import Quest
from guppyalgos.algorithms.time_evolution.trotter import (
    trotter_first_order, cntrl_trotter_first_order,
    trotter_higher_order, cntrl_trotter_higher_order,
    trotter_from_sequence, cntrl_trotter_from_sequence,
    ham_sim_trotter, suzuki_sequence, scale_sequence,
)
from guppyalgos.utils import qarray

H = zqp.RealTermSum.from_str("(0.7, Z0), (0.3, X0)")
TERMS = list(H.to_terms())
TIME = 0.3
DT = 2 * TIME / np.pi
SEQUENCE = suzuki_sequence(len(TERMS), 2)


def make_program(step):
    simulation = ham_sim_trotter(step, 1, DT, 1)
    @guppy
    def main() -> None:
        state = qarray(1)
        simulation(state)
        state_output("state", state)
        discard_array(state)
    return main

from guppylang.std.builtins import array
from guppyalgos.utils.guppy.array import join_arrays


def controlled_program(step):
    @guppy
    def main() -> None:
        state = qarray(1)
        controls = qarray(1)
        h(controls[0])
        step(controls[0], state, DT)
        combined = join_arrays(controls, state, 2)
        state_output("state", combined)
        discard_array(combined)
    return main


def expected(sequence):
    matrix = np.eye(2, dtype=complex)
    for term, factor in sequence:
        matrix = expm(-1j * TIME * factor * TERMS[term].to_sparse_matrix(True).toarray()) @ matrix
    return matrix[:, 0]


if __name__ == "__main__":
    first = [(i, 1.0) for i in range(len(TERMS))]
    cases = [
        (trotter_first_order(H, 1), cntrl_trotter_first_order(H, 1), first),
        (trotter_higher_order(H, 1, 2), cntrl_trotter_higher_order(H, 1, 2), SEQUENCE),
        (trotter_from_sequence(TERMS, SEQUENCE, 1), cntrl_trotter_from_sequence(TERMS, SEQUENCE, 1), SEQUENCE),
    ]
    assert scale_sequence([(0, 0.5)], 2) == [(0, 1.0)]
    for step, controlled_step, sequence in cases:
        wanted = expected(sequence)
        for program, target in [(make_program(step), wanted),
                                (controlled_program(controlled_step), np.concatenate(([1, 0], wanted)) / np.sqrt(2))]:
            program.check()
            program.compile()
            result = program.emulator(n_qubits=2).with_seed(7).run()
            actual = Quest.extract_states_dict(result.results[0].entries)["state"].get_single_state()
            phase = np.vdot(target, actual)
            np.testing.assert_allclose(actual / (phase / abs(phase)), target, atol=1e-7, rtol=0)
    print("PASS: six Trotter factories against dense product formulas in physical-time units")
