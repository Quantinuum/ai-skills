"""One fixed two-qubit ansatz with shot-seeded, discrete rotation angles.

Angles are chosen from pi/4, pi/2, 3*pi/4, pi using constant-gate branches.
No runtime float arithmetic, random_angle(), or dynamic qubit indexing is used.
The program reports indices rather than unsupported runtime float outputs.
"""
from guppylang import guppy
from guppylang.std.angles import angle
from guppylang.std.builtins import output
from guppylang.std.qsystem import phased_x, zz_phase
from guppylang.std.qsystem.random import RNG
from guppylang.std.qsystem.utils import get_current_shot
from guppylang.std.quantum import qubit, measure
from _checks import check_program


@guppy
def selected_rx(q: qubit, choice: int) -> None:
    # Guppy angles are half-turns; phase zero makes phased_x an RX gate.
    # Ordered comparisons avoid the LLVM switch rejected in the H2-2SC check.
    if choice < 1:
        phased_x(q, angle(1.0 / 4.0), angle(0.0))
    elif choice < 2:
        phased_x(q, angle(2.0 / 4.0), angle(0.0))
    elif choice < 3:
        phased_x(q, angle(3.0 / 4.0), angle(0.0))
    else:
        phased_x(q, angle(4.0 / 4.0), angle(0.0))


@guppy
def main() -> None:
    shot = get_current_shot()
    seed = shot + 11
    rng = RNG(seed)
    choice0 = rng.random_int_bounded(4)
    choice1 = rng.random_int_bounded(4)
    rng.discard()

    q0, q1 = qubit(), qubit()
    # RX(theta0) x RX(theta1), ZZ(pi/4), RX(pi/2) x RX(pi/2).
    selected_rx(q0, choice0)
    selected_rx(q1, choice1)
    zz_phase(q0, q1, angle(1.0 / 4.0))
    phased_x(q0, angle(2.0 / 4.0), angle(0.0))
    phased_x(q1, angle(2.0 / 4.0), angle(0.0))

    output('shot', shot)
    output('seed', seed)
    output('choice0', choice0)
    output('choice1', choice1)
    output('bit0', measure(q0).read())
    output('bit1', measure(q1).read())


def reference_probabilities(choice0, choice1):
    """Independent host statevector model; basis order |q0 q1>."""
    import numpy as np
    from math import cos, sin, pi

    def rx(half_turns):
        a = pi * half_turns / 2
        return np.array([[cos(a), -1j * sin(a)], [-1j * sin(a), cos(a)]])

    initial = np.array([1, 0, 0, 0], dtype=complex)
    zz = np.diag(np.exp(-0.5j * pi * 0.25 * np.array([1, -1, -1, 1])))
    state = np.kron(rx(0.5), rx(0.5)) @ zz @ np.kron(
        rx((choice0 + 1) / 4), rx((choice1 + 1) / 4)) @ initial
    return abs(state) ** 2


def verify_shots(shots):
    """Check seed/index invariants and three moments against the host model.

    Pooled-moment smoke check using the recorded parameter choices, not a
    cross-runtime RNG sequence or a full conditional-distribution test.
    Hoeffding + union bound gives false rejection <= 0.001 for the three moments
    under ideal independent measurement shots, even with differing parameters.
    """
    from math import log, sqrt
    assert shots
    indices = [s['shot'] for s in shots]
    assert len(set(indices)) == len(indices)
    observed, expected = [0, 0, 0], [0.0, 0.0, 0.0]
    for s in shots:
        assert set(s) == {'shot', 'seed', 'choice0', 'choice1', 'bit0', 'bit1'}
        assert all(type(s[tag]) is int for tag in ('shot', 'seed', 'choice0', 'choice1'))
        assert s['shot'] >= 0 and s['seed'] == s['shot'] + 11
        assert 0 <= s['choice0'] < 4 and 0 <= s['choice1'] < 4
        assert all(type(s[tag]) in (bool, int) and s[tag] in (0, 1) for tag in ('bit0', 'bit1'))
        p = reference_probabilities(s['choice0'], s['choice1'])
        assert abs(sum(p) - 1) < 1e-12
        observed[0] += bool(s['bit0'])
        observed[1] += bool(s['bit1'])
        observed[2] += bool(s['bit0']) != bool(s['bit1'])
        expected[0] += p[2] + p[3]
        expected[1] += p[1] + p[3]
        expected[2] += p[1] + p[2]
    n = len(shots)
    tolerance = sqrt(log(2 * 3 / 0.001) / (2 * n))
    assert all(abs(a / n - b / n) <= tolerance for a, b in zip(observed, expected))
    return dict(shots=n, parameter_pairs=len({(s['choice0'], s['choice1']) for s in shots}),
                observed_moments=[a / n for a in observed],
                expected_moments=[float(b / n) for b in expected], tolerance=tolerance)


if __name__ == '__main__':
    check_program(main)
