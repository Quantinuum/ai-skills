"""Modular addition, comparison, carry cleanup, and reversible Hamming weight."""
from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.quantum import collect_measurements, measure_array, measure, qubit, x, h
from guppyalgos.utils import qarray, transversal
from guppyalgos.primitives.arithmetic.adder.adder_ripple_cuccaro import (
    adder_ripple_cuccaro_mod, adder_ripple_cuccaro_mod_dagger,
)
from guppyalgos.primitives.arithmetic.comparator.comparator_ripple_cuccaro import comparator_ripple_cuccaro
from guppyalgos.primitives.arithmetic.hamming_weight import hamming_weight_func, hamming_weight_func_inv

weight = hamming_weight_func(3)
unweight = hamming_weight_func_inv(3)

@guppy
def main() -> None:
    a = qarray(3)
    b = qarray(3)
    x(a[0])  # a=1, little endian
    x(b[1])  # b=2
    adder_ripple_cuccaro_mod(a, b)  # b=3
    flag = qubit()
    comparator_ripple_cuccaro(a, b, flag)  # 1<3
    output("less", measure(flag).read())
    adder_ripple_cuccaro_mod_dagger(a, b)  # b=2
    output("a", collect_measurements(measure_array(a)))
    output("b", collect_measurements(measure_array(b)))
    qs = qarray(3)
    transversal(h, qs)
    count, junk = weight(qs)
    # qs now has taken elements. The matched inverse restores its ownership.
    unweight(qs, count, junk)
    transversal(h, qs)
    output("restored", collect_measurements(measure_array(qs)))

if __name__ == "__main__":
    main.check()
    main.compile()
    for shot in main.emulator(n_qubits=16).with_seed(7).with_shots(8).run().results:
        result = shot.as_dict()
        assert result["less"] == 1
        assert result["a"] == [True, False, False]
        assert result["b"] == [False, True, False]
        assert result["restored"] == [False] * 3
    print("Arithmetic and coherent Hamming-weight round trip passed")
