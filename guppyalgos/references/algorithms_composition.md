# Algorithm composition routes

Read only the route needed for the task:

- [SELECT and QROM](algorithms_select.md): unary iteration, Pauli SELECT, controlled
  selection, generic/nested QROM, measurement cleanup, SelectSWAP, accumulators,
  SelectRotator and cascade helpers. Runnable `examples/algorithms_select.py`.
- [State preparation](algorithms_preparation.md): complex multiplexor amplitudes,
  Walsh diagonal synthesis, alias probabilities, retained workspace and helper API.
  Runnable `examples/algorithms_preparation.py`, `examples/algorithms_alias.py`.
- [Estimation and time evolution](algorithms_estimation_evolution.md): QPE and its
  inverse, Hadamard tests, prepare-and-measure probability baseline, qubitized-power
  adapter, all first/higher-order and sequence Trotter variants. Runnable
  `examples/algorithms_estimation.py`, `examples/algorithms_trotter.py`.

For LCU, qubitization, QSVT and THC use the block-encoding reference. Compose named
Guppy callbacks with the exact register signatures; initialize disjoint owned
registers at the entrypoint, keep workspace through uncomputation, measure only at
the end unless the primitive explicitly uses measurement cleanup. A Python factory
is called before compilation; its returned Guppy function is called in a program.
