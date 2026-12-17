"""Alias-sampling workspace lifecycle and classical probability reconstruction."""
import numpy as np
from guppylang import guppy
from guppylang.std.builtins import output, array
from guppylang.std.debug import state_output
from selene_sim import Quest
from guppylang.std.quantum import collect_measurements, measure_array, qubit
from guppyalgos.algorithms.state_preparation.alias_sampling import alias_samp_prep, discard_alias_sampling_garbage
from guppyalgos.algorithms.state_preparation.alias_sampling.alias_table import Aliaser, discretize_distribution
from guppyalgos.utils import qarray

PROBS = np.array([0.125, 0.25, 0.375, 0.25])
prepare = alias_samp_prep(PROBS, precision=0.125)

@guppy
def main() -> None:
    index = qarray(2)
    alternative = qarray(2)
    keep = qarray(3)
    comparison = qarray(3)
    flag = qubit()
    prepare(index, alternative, keep, comparison, flag, False)
    prepare(index, alternative, keep, comparison, flag, True)
    state_output("alternative", alternative)
    state_output("keep", keep)
    state_output("comparison", comparison)
    # Safe for this immediate round trip; a SELECT inserted between these calls
    # generally prevents zero restoration and requires keeping the workspace.
    index = discard_alias_sampling_garbage(index, alternative, keep, comparison, flag)
    output("index", collect_measurements(measure_array(index)))

if __name__ == "__main__":
    table = Aliaser(PROBS, 3)
    assert len(table) == 4
    assert np.allclose(table.probability_dist_from_table(), discretize_distribution(PROBS, 3))
    draws = table.draw(16)
    assert np.all((draws >= 0) & (draws < 4))
    main.check()
    main.compile()
    result = main.emulator(n_qubits=16).with_seed(11).with_shots(4).run()
    for shot in result.results:
        states = Quest.extract_states_dict(shot.entries)
        for name in ("alternative", "keep", "comparison"):
            assert np.isclose(abs(states[name].get_single_state()[0]), 1.0)
    assert all(shot.as_dict()["index"] == [False, False] for shot in result.results)
    print("PASS: alias probability reconstruction and PREPARE/UNPREPARE index restoration")
