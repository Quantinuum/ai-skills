"""THC preprocessing with independently checked weights/layout; synthetic data.

This is the classical boundary, not a complete THC simulation. Quantum SELECT
requires a signature-compatible Givens cascade and owned resource lifecycle.
"""
import numpy as np
from guppyalgos.algorithms.block_encoding.thc import (
    generate_thc_parameters, validate_thc_parameters, build_thc_alias_terms,
    build_select_data, encode_givens_rotations, encode_combined_givens_rotations,
    build_thc_lcu_data,
)


def main():
    p = generate_thc_parameters(2, 2, seed=7)
    assert validate_thc_parameters(p) == (2, 2)
    terms = build_thc_alias_terms(p)
    expected = [p.two_body_coefficients[0, 0]/4, p.two_body_coefficients[0, 1],
                p.two_body_coefficients[1, 1]/4, *(-p.one_body_coefficients)]
    np.testing.assert_allclose([t.coefficient for t in terms], expected)
    d = build_thc_lcu_data(p, rotation_precision_bits=3, alias_precision_bits=4)
    np.testing.assert_allclose(d.alias_probabilities, np.abs(expected)/np.abs(expected).sum())
    records = build_select_data(terms, d.n_index_qubits, 2)
    assert all(len(row) == 2*d.n_index_qubits+2 for row in records)
    assert records[-1][-2:] == [True, bool(expected[-1] < 0)]
    angles = encode_givens_rotations(p.two_body_rotations, 3, 4)
    combined = encode_combined_givens_rotations(p.two_body_rotations, p.one_body_rotations, 3, d.n_index_qubits)
    assert len(angles) == 2 and len(combined) == 6
    print(f"THC classical checks passed; alias width={d.n_alias_qubits}, index width={d.n_index_qubits}, alpha={np.abs(expected).sum():.8g}")


if __name__ == "__main__":
    main()
