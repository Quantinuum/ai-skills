"""Lookup/XOR cleanup, controlled lookup, SelectSWAP and accumulated operations."""
from guppylang import guppy
from guppylang.std.builtins import Function, array, output
from guppylang.std.quantum import qubit, cx, x, h, measure_array, collect_measurements, discard, toffoli
from guppyalgos.algorithms.select.qrom import qrom_unary_iteration, qrom_measure_uncompute
from guppyalgos.algorithms.select.qrom.controlled_qrom_unary_iteration import cntrl_qrom_unary_iteration
from guppyalgos.algorithms.select.selectswap import selectswap
from guppyalgos.algorithms.select.accumulator import accumulator_unary_iteration, guarded_accumulator_unary_iteration
from guppyalgos.utils import qarray

DATA = [[False, True], [True, False], [True, True], [False, False]]
lookup = qrom_unary_iteration(DATA)
controlled_lookup = cntrl_qrom_unary_iteration(DATA)
measure_unload = qrom_measure_uncompute(DATA)
swap_lookup = selectswap(DATA + DATA, 2)
swap_unload = selectswap(DATA + DATA, 2, uncompute=True)

@guppy
def flip(control: qubit, state: array[qubit, 1]) -> None:
    cx(control, state[0])

@guppy.comptime
def build_ops() -> array[Function[[qubit, array[qubit, 1]], None], 3]:
    return [flip, flip, flip]

@guppy
def main() -> None:
    address = qarray(2)
    payload = qarray(2)
    x(address[0])  # integer address 1, payload [True, False]
    lookup(address, payload)
    output("loaded", collect_measurements(measure_array(payload)))
    payload = qarray(2)
    flag = qubit()
    controlled_lookup(flag, address, payload)  # inactive control
    output("inactive", collect_measurements(measure_array(payload)))
    payload = qarray(2)
    x(flag)
    controlled_lookup(flag, address, payload)
    lookup(address, payload)  # XOR unload
    output("unloaded", collect_measurements(measure_array(payload)))
    discard(flag)
    # An X-basis interference check detects missed measurement phase corrections.
    x(address[0])
    h(address[0])
    h(address[1])
    payload = qarray(2)
    lookup(address, payload)
    measure_unload(address, payload)  # owns and consumes payload
    h(address[0])
    h(address[1])
    output("coherent", collect_measurements(measure_array(address)))

@guppy
def swap_main() -> None:
    row = qarray(2)
    column = qarray(1)
    payloads = array(qarray(2), qarray(2))
    x(row[0])
    x(column[0])  # entry 2*1+1 = 3
    swap_lookup(row, column, payloads)
    swap_unload(row, column, payloads)
    for payload in payloads:
        output("payload", collect_measurements(measure_array(payload)))
    output("row", collect_measurements(measure_array(row)))
    output("column", collect_measurements(measure_array(column)))

@guppy
def accumulator_main() -> None:
    address = qarray(2)
    state = qarray(1)
    x(address[0])  # address 1 applies one flip
    accumulator_unary_iteration(build_ops(), toffoli, toffoli, address, state)
    output("prefix", collect_measurements(measure_array(state)))
    state = qarray(1)
    x(address[1])  # address 3 is outside three-operation table
    guarded_accumulator_unary_iteration(build_ops(), toffoli, toffoli, address, state)
    output("guarded", collect_measurements(measure_array(state)))
    output("address", collect_measurements(measure_array(address)))

if __name__ == "__main__":
    expectations = [
        (main, {"loaded": [True, False], "inactive": [False, False], "unloaded": [False, False], "coherent": [False, False]}),
        (swap_main, {"payload": [False, False], "row": [True, False], "column": [True]}),
        (accumulator_main, {"prefix": [True], "guarded": [False], "address": [True, True]}),
    ]
    for program, expected in expectations:
        program.check()
        program.compile()
        result = program.emulator(n_qubits=14).with_seed(3).with_shots(4).run()
        if program is swap_main:
            for values in result.collated_shots():
                assert values["payload"] == [[False, False], [False, False]]
        for shot in result.results:
            actual = shot.as_dict()
            assert all(actual[key] == value for key, value in expected.items()), actual
    print("PASS: QROM, controlled branches, coherent measurement cleanup, SelectSWAP inverse, accumulator and guard")
