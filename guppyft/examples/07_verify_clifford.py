"""Verify logical Clifford gadgets against a stabilizer-code definition (guppyft.verify).

`valid_clifford_implementation(semantic, impl, code_def, n_impl_ancillas=None)` compares
the Choi-state tableaux of a k-qubit *semantic* function with an n-qubit *physical
implementation*, up to the code's stabilizers. Covered here:

1. Steane: transversal H and CX are valid; transversal S is NOT logical S (Sdg is).
2. k > 1 codes: CSS [[4,2,2]] intra-block CX by qubit relabelling; non-CSS [[4,2,2]] SWAP.
3. Gadgets with measurements and ancillas: a Steane QEC cycle that corrects an injected
   single-qubit error is still the logical identity (needs `n_impl_ancillas`).
4. `StabilizerCode` validation raises `CodeDefinitionError`.

Requires: pip install -r guppyft/requirements.txt  (Python 3.12+)
"""

from guppylang import guppy
from guppylang.std.builtins import array
from guppylang.std.mem import mem_swap
from guppylang.std.quantum import cx, h, qubit, s, sdg, x

from guppyft.code.steane.primitives import (
    CODE_DEF,  # built-in Steane [[7,1,3]] StabilizerCode
    prep_zero_non_ft,
    reichardt_qec_cycle,
    steane_x_qec_cycle,
    steane_z_qec_cycle,
)
from guppyft.code_def import CodeDefinitionError, StabilizerCode
from guppyft.std import LogicalBlock
from guppyft.verify import valid_clifford_implementation

STEANE = StabilizerCode.from_python_strings(
    n_physical_qubits=7,
    n_logical_qubits=1,
    distance=3,
    generators=["XXXXIII", "IXXIXXI", "IIXXIXX", "ZZZZIII", "IZZIZZI", "IIZZIZZ"],
    x_logicals=["XXXXXXX"],
    z_logicals=["ZZZZZZZ"],
)
CSS_4_2_2 = StabilizerCode.from_python_strings(
    n_physical_qubits=4,
    n_logical_qubits=2,
    distance=2,
    generators=["XXXX", "ZZZZ"],
    x_logicals=["XXII", "XIXI"],
    z_logicals=["IZIZ", "IIZZ"],
)
NON_CSS_4_2_2 = StabilizerCode.from_python_strings(
    n_physical_qubits=4,
    n_logical_qubits=2,
    distance=2,
    generators=["XZZX", "ZXXZ"],
    x_logicals=["ZIXI", "IZIX"],
    z_logicals=["IZZI", "ZIIZ"],
)


# --- Semantics: act on k logical qubits (array[qubit, k]); one or two blocks. ---
@guppy
def spec_h(q: array[qubit, 1]) -> None:
    h(q[0])


@guppy
def spec_s(q: array[qubit, 1]) -> None:
    s(q[0])


@guppy
def spec_cx(a: array[qubit, 1], b: array[qubit, 1]) -> None:
    cx(a[0], b[0])


@guppy
def spec_identity(q: array[qubit, 1]) -> None:
    pass


@guppy
def spec_cx_2(q: array[qubit, 2]) -> None:
    cx(q[0], q[1])


@guppy
def spec_swap_2(q: array[qubit, 2]) -> None:
    mem_swap(q[0], q[1])


# --- Implementations: act on n physical qubits (array[qubit, n] or LogicalBlock[n]). ---
@guppy
def impl_h(b: array[qubit, 7]) -> None:
    for i in range(7):
        h(b[i])


@guppy
def impl_s_wrong(b: array[qubit, 7]) -> None:
    for i in range(7):
        s(b[i])


@guppy
def impl_s(b: array[qubit, 7]) -> None:
    for i in range(7):
        sdg(b[i])


@guppy
def impl_cx(a: array[qubit, 7], b: array[qubit, 7]) -> None:
    for i in range(7):
        cx(a[i], b[i])


@guppy
def impl_cx_422(b: array[qubit, 4]) -> None:
    mem_swap(b[3], b[1])  # relabel physical qubits: no gates at all


@guppy
def impl_swap_non_css(b: array[qubit, 4]) -> None:
    for i in range(4):
        h(b[i])


@guppy
def impl_error_only(block: LogicalBlock[7]) -> None:
    x(block.data_qs[2])  # same error, no correction


@guppy
def impl_qec_with_error(block: LogicalBlock[7]) -> None:
    x(block.data_qs[2])  # inject a physical error
    a = prep_zero_non_ft()  # 7 ancilla qubits, freed inside each cycle
    steane_x_qec_cycle(block, a)
    a = prep_zero_non_ft()
    steane_z_qec_cycle(block, a)


@guppy
def impl_reichardt_with_error(block: LogicalBlock[7]) -> None:
    x(block.data_qs[2])  # inject a physical error
    reichardt_qec_cycle(block)  # uses only 3 physical ancilla qubits, no extra block


def main() -> None:
    checks = {
        "Steane H = transversal H": (spec_h, impl_h, STEANE, None, True),
        "Steane S = transversal S": (spec_s, impl_s_wrong, STEANE, None, False),
        "Steane S = transversal Sdg": (spec_s, impl_s, STEANE, None, True),
        "Steane CX = transversal CX": (spec_cx, impl_cx, STEANE, None, True),
        "[[4,2,2]] CX = relabel": (spec_cx_2, impl_cx_422, CSS_4_2_2, None, True),
        "non-CSS [[4,2,2]] SWAP = all H": (
            spec_swap_2,
            impl_swap_non_css,
            NON_CSS_4_2_2,
            None,
            True,
        ),
        "uncorrected X error = identity": (
            spec_identity,
            impl_error_only,
            CODE_DEF,
            None,
            False,
        ),
        # Peak ancillas in use at once = 7 (each cycle frees its ancilla block).
        "Steane QEC corrects X error": (
            spec_identity,
            impl_qec_with_error,
            CODE_DEF,
            7,
            True,
        ),
        # Reichardt dense syndrome extraction uses only 3 physical ancillas.
        "Reichardt QEC corrects X error": (
            spec_identity,
            impl_reichardt_with_error,
            CODE_DEF,
            3,
            True,
        ),
    }
    for name, (spec, impl, code, n_anc, expected) in checks.items():
        ok = valid_clifford_implementation(spec, impl, code, n_impl_ancillas=n_anc)
        print(f"{name:34s} -> {ok}")
        assert ok is expected, name

    try:
        StabilizerCode.from_python_strings(
            n_physical_qubits=2,
            n_logical_qubits=1,
            distance=1,
            generators=["XZ"],
            x_logicals=["XI", "IX"],  # wrong count: k=1 needs exactly one
            z_logicals=["ZI"],
        )
    except CodeDefinitionError as e:
        print("CodeDefinitionError:", e)


if __name__ == "__main__":
    main()
