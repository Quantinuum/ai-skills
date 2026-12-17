"""Verify logical Pauli-eigenstate preparation (guppyft.verify).

`valid_stabilizer_state_preparation(spec, impl, code_def, n_impl_ancillas=None)`:
- `spec()` returns the *logical* state on k qubits (`array[qubit, k]`, or a tuple of two
  arrays for a state spanning two blocks).
- `impl()` returns the *physical* block(s) (`array[qubit, n]` or `LogicalBlock[n]`).
Only Clifford gates and measurements are allowed.

Covered: [[4,2,2]] |00>_L; Steane |0>_L via `prep_zero_non_ft`; Steane |+>_L; a
logical Bell pair across two Steane blocks; and a wrong preparation (physical |0..0>).

Requires: pip install -r guppyft/requirements.txt  (Python 3.12+)
"""

from guppylang import guppy
from guppylang.std.builtins import array
from guppylang.std.quantum import cx, h, qubit

import guppyft.code.steane.primitives as sp
from guppyft.code_def import StabilizerCode
from guppyft.std import LogicalBlock
from guppyft.verify import valid_stabilizer_state_preparation

CSS_4_2_2 = StabilizerCode.from_python_strings(
    n_physical_qubits=4,
    n_logical_qubits=2,
    distance=2,
    generators=["XXXX", "ZZZZ"],
    x_logicals=["XXII", "XIXI"],
    z_logicals=["IZIZ", "IIZZ"],
)


# --- Logical specifications ---
@guppy
def spec_zero_2() -> array[qubit, 2]:
    return array(qubit() for _ in range(2))


@guppy
def spec_zero() -> array[qubit, 1]:
    return array(qubit())


@guppy
def spec_plus() -> array[qubit, 1]:
    q = qubit()
    h(q)
    return array(q)


@guppy
def spec_bell() -> tuple[array[qubit, 1], array[qubit, 1]]:
    a, b = qubit(), qubit()
    h(a)
    cx(a, b)
    return array(a), array(b)


# --- Physical implementations ---
@guppy
def impl_zero_422() -> array[qubit, 4]:
    b = array(qubit() for _ in range(4))
    h(b[0])
    cx(b[0], b[1])
    cx(b[0], b[2])
    cx(b[0], b[3])
    return b


@guppy
def impl_steane_zero() -> LogicalBlock[7]:
    return sp.prep_zero_non_ft()


@guppy
def impl_steane_plus() -> LogicalBlock[7]:
    blk = sp.prep_zero_non_ft()
    sp.h(blk)  # transversal H
    return blk


@guppy
def impl_steane_bell() -> tuple[LogicalBlock[7], LogicalBlock[7]]:
    a = sp.prep_zero_non_ft()
    b = sp.prep_zero_non_ft()
    sp.h(a)
    sp.cx(a, b)  # transversal CX
    return a, b


@guppy
def impl_physical_zeros() -> array[qubit, 7]:
    return array(qubit() for _ in range(7))  # not a codeword: X stabilizers violated


def main() -> None:
    checks = {
        "[[4,2,2]] |00>_L": (spec_zero_2, impl_zero_422, CSS_4_2_2, True),
        "Steane |0>_L (prep_zero_non_ft)": (spec_zero, impl_steane_zero, sp.CODE_DEF, True),
        "Steane |+>_L": (spec_plus, impl_steane_plus, sp.CODE_DEF, True),
        "Steane logical Bell pair": (spec_bell, impl_steane_bell, sp.CODE_DEF, True),
        "physical |0000000> as |0>_L": (
            spec_zero,
            impl_physical_zeros,
            sp.CODE_DEF,
            False,
        ),
    }
    for name, (spec, impl, code, expected) in checks.items():
        ok = valid_stabilizer_state_preparation(spec, impl, code)
        print(f"{name:34s} -> {ok}")
        assert ok is expected, name


if __name__ == "__main__":
    main()
