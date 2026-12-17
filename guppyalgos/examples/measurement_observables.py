"""Estimate a Bell-state Pauli observable with two library measurement schemes.

Each term has independent shots. The simple fixture has deterministic Pauli
parities, allowing exact checks; empirical zero variance is not a general
confidence bound. Direct measurement consumes its register, Hadamard sampling
borrows it and emits an internally allocated ancilla outcome.
"""

import numpy as np
import zixy.qubit.pauli as zqp
from guppylang import guppy
from guppylang.std.quantum import h, cx, discard_array
from guppyalgos.utils import qarray
from guppyalgos.primitives.measurement import (
    make_direct_measure_pauli_simple, make_hadamard_test_pauli,
    estimate_pauli_observable_expectation_from_bitstrings,
    estimate_pauli_observable_expectation_from_binary_samples,
)

OPERATOR = zqp.RealTermSum.from_str("(0.2, I0), (0.3, X0 X1), (0.4, Z0 Z1)")


def make_program(pauli, indirect=False):
    if indirect:
        measure_term = make_hadamard_test_pauli(pauli, 2)

        @guppy
        def program() -> None:
            qs = qarray(2)
            h(qs[0])
            cx(qs[0], qs[1])
            measure_term(qs)
            discard_array(qs)
    else:
        measure_term = make_direct_measure_pauli_simple(pauli, 2)

        @guppy
        def program() -> None:
            qs = qarray(2)
            h(qs[0])
            cx(qs[0], qs[1])
            measure_term(qs)  # owns and consumes qs
    return program


if __name__ == "__main__":
    for indirect in (False, True):
        samples = {}
        for term in OPERATOR.to_terms():
            pauli = term.string
            if not str(pauli):
                continue  # estimator accounts for the identity analytically
            program = make_program(pauli, indirect)
            program.check()
            program.compile()
            result = program.emulator(n_qubits=3).with_seed(17).with_shots(32).run()
            label = "ancilla" if indirect else "bitstring"
            samples[str(pauli)] = [shot.as_dict()[label] for shot in result.results]
        estimator = (estimate_pauli_observable_expectation_from_binary_samples if indirect
                     else estimate_pauli_observable_expectation_from_bitstrings)
        estimate = estimator(OPERATOR, samples)
        assert np.isclose(estimate.expectation, .9)
        assert np.isclose(estimate.standard_error, 0)
        assert all(v.shots == 32 for k, v in estimate.term_estimates.items() if k)
        print(f"{'Hadamard' if indirect else 'Direct'} observable={estimate.expectation}; stderr={estimate.standard_error}")
