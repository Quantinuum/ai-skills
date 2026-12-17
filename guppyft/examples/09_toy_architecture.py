"""Develop a toy QEC architecture in pure Python: a 3-qubit bit-flip repetition code.

This is the guppyft "end-to-end encoding" pattern without any Rust/HUGR extensions:
the computational `tket.quantum` ops are replaced *directly* by Guppy implementation
functions (`EncodeSpec(implement_ops=...)` with no logical `compile` stage).

Pieces:
- a global architecture STATE struct (blocks of 3 physical qubits + free-address stack),
  threaded through the program with `with_global` / `map_global`;
- one `@link_name`-tagged implementation per op (QAlloc, X, CX, MeasureFree, Read, QFree),
  compiled into a `GuppyLibrary`;
- `OpReplacements` mapping (extension, op) -> link name, a `build_wrapper` that creates and
  discards the STATE, and `ImplementOpsSpec` / `ImplementOps` / `EncodeSpec`.

The qubit type is replaced by whatever handle type the implementations use (`int` block
index here); `tket.measurement.Read` becomes `bool -> bool`. Readout errors (p_meas) are
corrected by majority vote, so the logical error rate drops from ~p to ~3p^2.

Requires: pip install -r guppyft/requirements.txt  (Python 3.12+)
"""

from typing import no_type_check

from guppylang import guppy
from guppylang.defs import GuppyFunctionDefinition
from guppylang.emulator import EmulatorBuilder
from guppylang.library import GuppyLibrary, link_name
from guppylang.std.builtins import array, comptime, owned
from guppylang.std.collections import Stack
from guppylang.std.option import Option, nothing, some
from guppylang.std.platform import output
from guppylang.std.quantum import cx, discard_array, h, measure, measure_array, qubit, x
from selene_sim.backends.bundled_error_models import DepolarizingErrorModel
from selene_sim.backends.bundled_simulators import Stim

from guppyft.encode import (
    EncodeSpec,
    ImplementOps,
    ImplementOpsSpec,
    OpReplacements,
    encode,
)
from guppyft.globals import map_global, with_global


def repetition_code_spec(n_blocks: int) -> EncodeSpec:
    @guppy.struct
    class STATE:
        blocks: array[Option[array[qubit, 3]], comptime(n_blocks)]  # type: ignore[valid-type]
        free: Stack[int, comptime(n_blocks)]  # type: ignore[valid-type]

        @guppy
        @no_type_check
        def take(self, i: int) -> array[qubit, 3]:
            return self.blocks[i].take().unwrap()

        @guppy
        @no_type_check
        def put(self, i: int, blk: array[qubit, 3] @ owned) -> None:
            self.blocks[i].swap(some(blk)).unwrap_nothing()

    # --- op implementations: `_impl` gets the global STATE (owned) and returns it ---
    @guppy
    @link_name("link.rep3.QAlloc")
    @no_type_check
    def _QAlloc() -> int:
        @guppy
        def _impl(state: STATE @ owned) -> tuple[STATE, int]:
            if len(state.free) == 0:
                exit("rep3: no more logical qubits")
            i = state.free.pop()
            state.put(i, array(qubit() for _ in range(3)))  # |000> = |0>_L
            return state, i

        return map_global(_impl)

    @guppy
    @link_name("link.rep3.X")
    @no_type_check
    def _X(i: int) -> int:
        @guppy
        def _impl(state: STATE @ owned, i: int) -> tuple[STATE, int]:
            blk = state.take(i)
            for j in range(3):
                x(blk[j])  # X_L = XXX
            state.put(i, blk)
            return state, i

        return map_global(_impl, i)

    @guppy
    @link_name("link.rep3.CX")
    @no_type_check
    def _CX(c: int, t: int) -> tuple[int, int]:
        @guppy
        def _impl(state: STATE @ owned, c: int, t: int) -> tuple[STATE, int, int]:
            cb, tb = state.take(c), state.take(t)
            for j in range(3):
                cx(cb[j], tb[j])  # transversal CX
            state.put(c, cb)
            state.put(t, tb)
            return state, c, t

        return map_global(_impl, c, t)

    @guppy
    @link_name("link.rep3.MeasureFree")
    @no_type_check
    def _MeasureFree(i: int) -> bool:
        @guppy
        def _impl(state: STATE @ owned, i: int) -> tuple[STATE, bool]:
            m = measure_array(state.take(i))
            state.free.push(i)
            vote = (m[0] and m[1]) or (m[0] and m[2]) or (m[1] and m[2])  # decode
            return state, vote

        return map_global(_impl, i)

    @guppy
    @link_name("link.rep3.Read")
    @no_type_check
    def _Read(m: bool) -> bool:
        return m  # measurement type is replaced by an already-decoded bool

    @guppy
    @link_name("link.rep3.QFree")
    @no_type_check
    def _QFree(i: int) -> None:
        @guppy
        def _impl(state: STATE @ owned, i: int) -> STATE:
            discard_array(state.take(i))
            state.free.push(i)
            return state

        return map_global(_impl, i)

    # --- STATE lifecycle, declared + defined under the same link name ---
    @guppy.declare
    @link_name("link.rep3.new_state")
    @no_type_check
    def new_state_decl() -> STATE: ...

    @guppy
    @link_name("link.rep3.new_state")
    @no_type_check
    def new_state() -> STATE:
        return STATE(
            array(nothing[array[qubit, 3]]() for _ in range(comptime(n_blocks))),
            Stack(
                array(some(i) for i in range(comptime(n_blocks))), comptime(n_blocks)
            ),
        )

    @guppy.declare
    @link_name("link.rep3.drop_state")
    @no_type_check
    def drop_state_decl(state: STATE @ owned) -> None: ...

    @guppy
    @link_name("link.rep3.drop_state")
    @no_type_check
    def drop_state(state: STATE @ owned) -> None:
        for b in state.blocks:
            if b.is_some():
                discard_array(b.unwrap())
            else:
                b.unwrap_nothing()

    lib = GuppyLibrary.from_members(
        new_state, drop_state, _QAlloc, _X, _CX, _MeasureFree, _Read, _QFree
    ).compile()

    ops = (
        OpReplacements()
        .with_generated_decls(
            {
                ("tket.quantum", "QAlloc"): "link.rep3.QAlloc",
                ("tket.quantum", "X"): "link.rep3.X",
                ("tket.quantum", "CX"): "link.rep3.CX",
                ("tket.quantum", "MeasureFree"): "link.rep3.MeasureFree",
                ("tket.measurement", "Read"): "link.rep3.Read",
                ("tket.quantum", "QFree"): "link.rep3.QFree",
            }
        )
        .gen_missing_decls_from_lib(lib)
    )
    ops.register_for_elimination_check("tket.quantum")  # fail on unsupported gates

    def build_wrapper(
        func: GuppyFunctionDefinition[[], None],
    ) -> GuppyFunctionDefinition[[], None]:
        @guppy
        @no_type_check
        def wrapper() -> None:
            state = new_state_decl()
            state = with_global(state, func)
            drop_state_decl(state)

        return wrapper  # type: ignore[no-any-return]

    return EncodeSpec(
        implement_ops=ImplementOps.for_spec(
            ImplementOpsSpec(ops=ops, build_wrapper=build_wrapper, libs=[lib])
        )
    )


@guppy
def program() -> None:
    a, b = qubit(), qubit()
    x(a)
    cx(a, b)
    output("a", measure(a).read())  # ideally 1
    output("b", measure(b).read())  # ideally 1


@guppy
def uses_h() -> None:
    q = qubit()
    h(q)  # not implemented by the repetition code
    output("q", measure(q).read())


def failure_rate(pkg, n_qubits: int, shots: int = 2000) -> float:
    counts = (
        EmulatorBuilder()
        .build(pkg, n_qubits=n_qubits)
        .with_simulator(Stim(random_seed=7))
        .with_error_model(DepolarizingErrorModel(random_seed=7, p_meas=0.1))
        .with_shots(shots)
        .run()
        .collated_counts()
    )
    good = counts[(("a", "1"), ("b", "1"))]
    return 1 - good / shots


def main() -> None:
    n_blocks = 2
    spec = repetition_code_spec(n_blocks)
    encoded = encode(program.compile(), spec)

    p_raw = failure_rate(program.compile(), n_qubits=2)
    p_enc = failure_rate(encoded, n_qubits=3 * n_blocks)
    print(f"failure rate with p_meas=0.1: unencoded={p_raw:.3f}, rep-3={p_enc:.3f}")
    assert p_enc < p_raw

    try:
        encode(uses_h.compile(), spec)
        raise AssertionError("expected an error for H")
    except RuntimeError as e:
        # "... Extension tket.quantum was requested to be eliminated but
        #  tket.quantum.H at node ... remains"
        print("unsupported op ->", str(e).splitlines()[-1].strip())


if __name__ == "__main__":
    main()
