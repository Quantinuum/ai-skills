"""Compose the H2-form LCU with a walk and a minimal QSVT phase sequence.

The zero-phase single-query QSVT is an identity polynomial wiring check, not
phase synthesis for a useful approximation. Real transforms require certified
phases in this implementation's reflection convention and half-turn units.
"""
import numpy as np
from guppylang import guppy
from guppylang.std.builtins import array, comptime
from guppylang.std.quantum import qubit, h, x
from guppyalgos.algorithms.block_encoding.lcu import LCU, LCUCntrl, build_cntrl_unary_iteration_select
from guppyalgos.algorithms.block_encoding.qubitization import Qubitization, QubitizationCntrl
from guppyalgos.algorithms.block_encoding.qsvt import QSVT
from guppyalgos.primitives.subroutines.reflection import Reflection, ReflectionCntrl
from guppyalgos.primitives.gate_decompositions.cnx.cnx import cnx
from block_h2_lcu import DATA, N_PREP, prepare, select, unprepare, projected_choi, assert_block

N_REFLECTION_CONTROLS = N_PREP - 1
controlled_select = build_cntrl_unary_iteration_select(DATA)

@guppy
def walk_squared(prep: array[qubit, N_PREP], state: array[qubit, 2]) -> None:
    walk = Qubitization(LCU(prepare, select, unprepare), Reflection[N_PREP, N_REFLECTION_CONTROLS](cnx[N_REFLECTION_CONTROLS]))
    walk.power(prep, state, 2)


@guppy
def qsvt_identity(projected: array[qubit, 4], state: array[qubit, 2]) -> None:
    prep = array(projected.take(i) for i in range(3))
    signal = projected.take(3)
    # H is Hermitian and signed-Pauli SELECT is self-adjoint, so L† = L.
    QSVT(LCU(prepare, select, unprepare), LCU(prepare, select, unprepare),
         comptime([0.0])).compose(signal, prep, state)
    # Keep signal in the explicit projected register, including for extensions
    # to nonzero phases. Do not discard it before taking the coherent snapshot.
    for i in range(3):
        projected.put(prep.take(i), i)
    prep.discard_all_taken()
    projected.put(signal, 3)


@guppy
def controlled_walk_interference(projected: array[qubit, 4], state: array[qubit, 2]) -> None:
    prep = array(projected.take(i) for i in range(3))
    control = projected.take(3)
    h(control)
    walk = QubitizationCntrl(
        LCUCntrl(prepare, controlled_select, unprepare),
        ReflectionCntrl[N_PREP](cnx[N_PREP]),
    )
    walk.compose(control, prep, state)
    h(control)
    for i in range(3):
        projected.put(prep.take(i), i)
    prep.discard_all_taken()
    projected.put(control, 3)


@guppy
def controlled_lcu_off(projected: array[qubit, 4], state: array[qubit, 2]) -> None:
    prep = array(projected.take(i) for i in range(3))
    control = projected.take(3)
    LCUCntrl(prepare, controlled_select, unprepare).compose(control, prep, state)
    for i in range(3):
        projected.put(prep.take(i), i)
    prep.discard_all_taken()
    projected.put(control, 3)


@guppy
def controlled_lcu_on(projected: array[qubit, 4], state: array[qubit, 2]) -> None:
    x(projected[3])
    controlled_lcu_off(projected, state)
    x(projected[3])


def main():
    identity, z, x = np.eye(2), np.diag([1, -1]), np.array([[0, 1], [1, 0]])
    a = (-0.35*np.eye(4) + .40*np.kron(identity,z) - .40*np.kron(z,identity)
         - .01*np.kron(z,z) + .18*np.kron(x,x)) / DATA.l1_norm
    print("controlled LCU off error:", assert_block(projected_choi(controlled_lcu_off, n_prep=4, extra_qubits=3), np.eye(4)))
    print("controlled LCU on error:", assert_block(projected_choi(controlled_lcu_on, n_prep=4, extra_qubits=3), a))
    print("walk T2 error:", assert_block(projected_choi(walk_squared), 2*a@a-np.eye(4)))
    print("controlled walk interference error:", assert_block(projected_choi(controlled_walk_interference, n_prep=4, extra_qubits=3), (np.eye(4)-a)/2))
    print("QSVT identity error:", assert_block(projected_choi(qsvt_identity, n_prep=4, extra_qubits=2, measured_workspace=True), a))


if __name__ == "__main__":
    main()
