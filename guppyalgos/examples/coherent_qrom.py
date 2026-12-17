"""Five-row QROM: verify forward data and coherent address recovery after unload."""

import numpy as np
from guppylang import guppy
from guppylang.std.quantum import toffoli, discard_array
from guppylang.std.debug import state_output
from guppyalgos.algorithms.select.qrom import qrom_unary_iteration
from guppyalgos.algorithms.state_preparation import multiplexor_prep
from guppyalgos.utils import qarray
from guppyalgos.utils.guppy.array import join_arrays
from selene_sim import Quest

WORDS = [1, 2, 3, 0, 1]
DATA = [[bool(word & (1 << bit)) for bit in range(2)] for word in WORDS]
PREPARE = multiplexor_prep(np.ones(5) / np.sqrt(5))
LOOKUP = qrom_unary_iteration(DATA, comp_and_op=toffoli, uncomp_and_op=toffoli)


@guppy
def main() -> None:
    address, data = qarray(3), qarray(2)
    PREPARE(address)  # zero-padded invalid addresses have zero amplitude
    LOOKUP(address, data)
    state_output('loaded_address', address)
    state_output('loaded_data', data)  # same physical snapshot; separate tags
    LOOKUP(address, data)  # XOR is its own coherent inverse
    combined = join_arrays(address, data, 5)
    state_output('unloaded', combined)
    discard_array(combined)


def logical_state(traced, ids):
    remaining = [q for q in range(traced.total_qubits) if q not in ids]
    axes = [traced.total_qubits - 1 - q for q in remaining + list(reversed(ids))]
    rows = traced.state.reshape([2]*traced.total_qubits).transpose(axes).reshape(2**len(remaining), -1)
    np.testing.assert_allclose(rows[1:], 0, atol=1e-8, rtol=0)
    return rows[0]


if __name__ == '__main__':
    main.check()
    main.compile()
    shot = main.emulator(n_qubits=7).with_seed(7).run().results[0]
    states = Quest.extract_states_dict(shot.entries)
    address, data = states['loaded_address'], states['loaded_data']
    loaded = logical_state(data, list(address.specified_qubits) + list(data.specified_qubits))
    unloaded = logical_state(states['unloaded'], list(states['unloaded'].specified_qubits))
    expected = np.zeros(32, complex)
    for i, word in enumerate(WORDS):
        expected[i + 8*word] = 1 / np.sqrt(5)
    clean = np.zeros(32, complex)
    clean[:5] = 1 / np.sqrt(5)
    for actual, target in ((loaded, expected), (unloaded, clean)):
        phase = np.vdot(target, actual)
        np.testing.assert_allclose(actual / (phase / abs(phase)), target, atol=1e-8, rtol=0)
    print("Five addresses/words, coherent unloaded amplitudes and zero workspace verified")
