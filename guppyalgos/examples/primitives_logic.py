"""Compute-use-uncompute AND, exact CNX, equality and parity composition."""
from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.quantum import qubit, x, h, cx, measure, measure_array, collect_measurements, discard
from guppyalgos.utils import qarray, transversal
from guppyalgos.primitives.gate_decompositions.and_op import temp_and_compute, temp_and_uncompute
from guppyalgos.primitives.gate_decompositions.cnx.cnu import MultiCntrlFunction
from guppyalgos.primitives.gate_decompositions.cnx.cnx import cnx
from guppyalgos.primitives.subroutines.equality.equality_test import equality_test
from guppyalgos.primitives.subroutines.parity.parity import parity_sequential, parity_laqcc

@guppy
def main() -> None:
    inputs = qarray(4)
    x(inputs[0]); x(inputs[1]); x(inputs[2])
    sequential = qubit()
    dynamic = qubit()
    parity_sequential(sequential, inputs)
    parity_laqcc(dynamic, inputs)
    output("sequential", measure(sequential).read())
    output("dynamic", measure(dynamic).read())
    rhs = qarray(4)
    x(rhs[0]); x(rhs[1]); x(rhs[2])
    equal = qubit()
    equality_test(cnx[4], inputs, rhs, equal)
    output("equal", measure(equal).read())
    output("inputs", collect_measurements(measure_array(inputs)))
    output("rhs", collect_measurements(measure_array(rhs)))
    controls = qarray(2)
    transversal(h, controls)
    temporary = qubit()
    temp_and_compute(controls[0], controls[1], temporary)
    # Paired uncompute preserves even a superposition of input bit patterns.
    temp_and_uncompute(controls[0], controls[1], temporary)
    discard(temporary)  # projected ancilla is not guaranteed |0>
    transversal(h, controls)
    output("restored", collect_measurements(measure_array(controls)))
    mc_ctrl = qarray(3)
    x(mc_ctrl[0]); x(mc_ctrl[1]); x(mc_ctrl[2])
    mc_tgt = qubit()
    mc_cx = MultiCntrlFunction[3, qubit](cx, cnx[3])
    mc_cx.compose(mc_ctrl, mc_tgt)
    output("mc_tgt", measure(mc_tgt).read())
    output("mc_ctrl", collect_measurements(measure_array(mc_ctrl)))

if __name__ == "__main__":
    main.check()
    main.compile()
    for shot in main.emulator(n_qubits=16).with_seed(7).with_shots(8).run().results:
        result = shot.as_dict()
        assert result["sequential"] and result["dynamic"] and result["equal"]
        assert result["inputs"] == result["rhs"] == [True, True, True, False]
        assert result["restored"] == [False, False]
        assert result["mc_tgt"] and result["mc_ctrl"] == [True, True, True]
    print("Parity, equality, and coherent temporary-AND cleanup passed")
