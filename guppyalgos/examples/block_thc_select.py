"""Compile a real THC SELECT composition with a prepared phase-gradient resource.

Synthetic two-mode/rank-two data, three-bit angles. This verifies Guppy/HUGR
composition and resource ownership, NOT the THC projected Hamiltonian. The
matching PREPARE/UNPREPARE must still surround this SELECT for an LCU.
"""
from guppylang import guppy
from guppylang.std.builtins import array
from guppylang.std.quantum import qubit, x, discard, discard_array
from guppyalgos.algorithms.block_encoding.thc import (
    generate_thc_parameters, build_thc_lcu_data,
    SelectTHCCntrl, SelectTHCCntrlRegs, THCWalkTargetRegs,
)
from guppyalgos.primitives.rotations import GivensCascadePhaseGradient
from guppyalgos.primitives.state_preparation import Convention, phase_gradient
from guppyalgos.primitives.gate_decompositions.cnx.cnx import cnx
from guppyalgos.utils import qarray

DATA = build_thc_lcu_data(generate_thc_parameters(2, 2),
                          rotation_precision_bits=3, alias_precision_bits=4)
combined_qrom = DATA.qrom_1_and_2_body
two_body_qrom = DATA.qrom_2_body
prepare_resource = phase_gradient(3, convention=Convention.Standard)


@guppy
def circuit() -> None:
    regs = SelectTHCCntrlRegs(qubit(), qubit(), qarray(2), qarray(2))
    # Decoded two-body record mu=0, nu=1; a full LCU loads these with PREPARE.
    x(regs.second_index_qreg[0])
    targets = THCWalkTargetRegs(qarray(2), qarray(2))
    resource = qarray(3)
    prepare_resource(resource)
    select = SelectTHCCntrl[2, 3, 3, 1, 2, GivensCascadePhaseGradient[3, 1, 2]](
        combined_qrom[array[array[qubit, 3], 1]],
        two_body_qrom[array[array[qubit, 3], 1]],
        GivensCascadePhaseGradient[3, 1, 2](resource),
        cnx[2],
    )
    control = qubit()
    x(control)
    select.compose(control, regs, targets)
    # The cascade owns the resource; retrieve it from the actual final owner.
    discard_array(select.cascade.phase_gradient)
    discard(control)
    discard(regs.one_body_flag)
    discard(regs.coefficient_sign)
    discard_array(regs.first_index_qreg)
    discard_array(regs.second_index_qreg)
    discard_array(targets.spin_up)
    discard_array(targets.spin_down)


def main():
    circuit.check()
    circuit.compile()
    print("THC SELECT checked and compiled; no projected-Hamiltonian simulation claimed.")


if __name__ == "__main__":
    main()
