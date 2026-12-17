"""Selene beyond guppy: building from QIR (LLVM IR).

build() accepts HUGR packages, QIR LLVM IR text, .ll/.bc files, bitcode
(BitcodeString), and object files. The HUGR compiler package is NOT needed
for QIR inputs, but QIR needs the optional qir-qis compiler.

Requires: pip install -r selene/requirements.txt
"""

from hugr.qsystem.result import QsysResult
from selene_sim import Quest, build

# Bell state preparation and measurement in QIR base profile
qir_ll = r"""
%Qubit = type opaque
%Result = type opaque

@a = internal constant [2 x i8] c"a\00"
@b = internal constant [2 x i8] c"b\00"

declare void @__quantum__qis__h__body(%Qubit*)
declare void @__quantum__qis__cnot__body(%Qubit*, %Qubit*)
declare void @__quantum__qis__mz__body(%Qubit*, %Result*) #1
declare void @__quantum__rt__result_record_output(%Result*, i8*)

define void @main() #0 {
  call void @__quantum__qis__h__body(%Qubit* null)
  call void @__quantum__qis__cnot__body(%Qubit* null, %Qubit* inttoptr (i64 1 to %Qubit*))
  call void @__quantum__qis__mz__body(%Qubit* null, %Result* null)
  call void @__quantum__qis__mz__body(%Qubit* inttoptr (i64 1 to %Qubit*), %Result* inttoptr (i64 1 to %Result*))
  call void @__quantum__rt__result_record_output(%Result* null, i8* getelementptr inbounds ([2 x i8], [2 x i8]* @a, i32 0, i32 0))
  call void @__quantum__rt__result_record_output(%Result* inttoptr (i64 1 to %Result*), i8* getelementptr inbounds ([2 x i8], [2 x i8]* @b, i32 0, i32 0))
  ret void
}

attributes #0 = { "entry_point" "qir_profiles"="base_profile" "output_labeling_schema"="schema_id" "required_num_qubits"="2" "required_num_results"="2" }
attributes #1 = { "irreversible" }

!llvm.module.flags = !{!0, !1, !2, !3}

!0 = !{i32 1, !"qir_major_version", i32 1}
!1 = !{i32 7, !"qir_minor_version", i32 0}
!2 = !{i32 1, !"dynamic_qubit_management", i1 false}
!3 = !{i32 1, !"dynamic_result_management", i1 false}
"""

runner = build(qir_ll)
shots = QsysResult(runner.run_shots(Quest(random_seed=42), n_qubits=2, n_shots=10))
print(shots.collated_counts())
