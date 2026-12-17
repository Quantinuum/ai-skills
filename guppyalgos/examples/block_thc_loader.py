"""Current-main THC loader: coherent record layout and unload, not full THC LCU."""
import numpy as np
from guppylang import guppy
from guppylang.std.quantum import qubit, h, toffoli, discard, discard_array
from guppylang.std.debug import state_output
from guppyalgos.algorithms.block_encoding.thc import load_select_registers, SelectTHCCntrlRegs
from guppyalgos.algorithms.select.qrom import qrom_unary_iteration
from guppyalgos.utils import qarray
from selene_sim import Quest

WORDS = [0, 17, 38, 63]
ROWS = [[bool(w & (1 << b)) for b in range(6)] for w in WORDS]
LOADER = qrom_unary_iteration(ROWS, comp_and_op=toffoli, uncomp_and_op=toffoli)

@guppy
def main() -> None:
    address = qarray(2)
    h(address[0])
    h(address[1])
    regs = SelectTHCCntrlRegs(qubit(), qubit(), qarray(2), qarray(2))
    load_select_registers[2, 2, 6](LOADER, address, regs)
    state_output('a', address)
    state_output('mu', regs.first_index_qreg)
    state_output('nu', regs.second_index_qreg)
    state_output('one', regs.one_body_flag)
    state_output('sign', regs.coefficient_sign)
    load_select_registers[2, 2, 6](LOADER, address, regs)
    state_output('clean_a', address)
    state_output('clean_mu', regs.first_index_qreg)
    state_output('clean_nu', regs.second_index_qreg)
    state_output('clean_one', regs.one_body_flag)
    state_output('clean_sign', regs.coefficient_sign)
    discard_array(address)
    discard_array(regs.first_index_qreg)
    discard_array(regs.second_index_qreg)
    discard(regs.one_body_flag)
    discard(regs.coefficient_sign)

if __name__ == '__main__':
    main.check()
    main.compile()
    states = Quest.extract_states_dict(main.emulator(n_qubits=10).with_seed(7).run().results[0].entries)
    for prefix, words in [('', WORDS), ('clean_', [0]*4)]:
        ids = [q for tag in ['a','mu','nu','one','sign'] for q in states[prefix+tag].specified_qubits]
        actual = states[prefix+'sign'].state
        expected = np.zeros_like(actual)
        for address, word in enumerate(words):
            logical = address + (word << 2)
            physical = sum(((logical >> i) & 1) << q for i, q in enumerate(ids))
            expected[physical] = 0.5
        phase = np.vdot(expected, actual)
        np.testing.assert_allclose(actual/(phase/abs(phase)), expected, atol=1e-8, rtol=0)
    print('THC loader [2,2,6]: all four records, coherent unload and hidden-zero workspace passed')
