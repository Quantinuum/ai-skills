"""Fit QSP phases, execute QSVT, and validate a GQSP complementary polynomial.

Uses a cubic representation of f(x)=x/2 on [-1,1]. The approximation residual
and the quantum projected block are checked independently. GQSP here is host
preprocessing only: the library does not expose a general GQSP circuit driver.
"""

import numpy as np
from guppylang import guppy
from guppylang.std.builtins import array, comptime
from guppylang.std.quantum import qubit
from guppyalgos.algorithms.block_encoding.lcu import LCU
from guppyalgos.algorithms.block_encoding.qsvt import QSVT
from guppyalgos.utils import (
    ChebyshevPolynomial, CompilerPhasesNumpy, FourierPolynomial,
    GQSPAngleFinder, QSPAngleFinder,
)
from block_h2_lcu import DATA, prepare, select, unprepare, projected_choi


polynomial = ChebyshevPolynomial(lambda x: 0.5 * x, degree=3)
finder = QSPAngleFinder(3, polynomial, compiler=CompilerPhasesNumpy())
# .phi ALREADY converts to the library's reflection half-turn convention.
# Do not apply qsp_phase_reflection a second time.
phases = list(finder.phi)


@guppy
def transform(projected: array[qubit, 4], state: array[qubit, 2]) -> None:
    prep = array(projected.take(i) for i in range(3))
    signal = projected.take(3)
    QSVT(LCU(prepare, select, unprepare), LCU(prepare, select, unprepare),
         comptime(phases)).compose(signal, prep, state)
    for i in range(3):
        projected.put(prep.take(i), i)
    prep.discard_all_taken()
    projected.put(signal, 3)


if __name__ == "__main__":
    grid = np.linspace(-1, 1, 301)
    fit_error = float(np.max(np.abs(finder(grid).real - grid / 2)))
    assert fit_error < 1e-5, fit_error
    identity, z, x = np.eye(2), np.diag([1, -1]), np.array([[0, 1], [1, 0]])
    a = (-.35*np.eye(4) + .4*np.kron(identity,z) - .4*np.kron(z,identity)
         - .01*np.kron(z,z) + .18*np.kron(x,x)) / DATA.l1_norm
    block = projected_choi(transform, n_prep=4, extra_qubits=2, measured_workspace=True)
    target = a / 2
    phase = np.vdot(target, block)
    block /= phase / abs(phase)
    quantum_error = float(np.max(np.abs(block - target)))
    assert quantum_error < 1e-5, quantum_error

    # Current GQSP factorization expects contiguous symmetric Laurent support.
    fourier = FourierPolynomial({-1: np.complex128(.1), 0: np.complex128(.2),
                                 1: np.complex128(.3)}, d_min=-1, d_max=1)
    gqsp = GQSPAngleFinder(fourier)
    np.testing.assert_allclose(abs(fourier(grid))**2 +
                               abs(gqsp.complementary_polynomial(grid))**2, 1, atol=1e-10)
    assert np.isfinite(gqsp.phase_factors).all()
    print(f"QSP fit error={fit_error:.3g}; QSVT block error={quantum_error:.3g}; GQSP complement verified")
