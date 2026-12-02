# Native indexed stack read ranges

This candidate derives index bounds from native instructions and the native
control-flow graph. A read with a sole incoming 32-bit MOV index definition uses
the zero-extended index range. The copy-loop pattern starts with a zeroed index,
advances it by eight, and compares its next 32-bit index against a natively capped
length. The checked cap and incoming edges establish a nonwrapping counter range.
The dataflow's unknown addresses keep their existing representation; these bounds
only describe which auxiliary cells a native read can consume.

Read ranges retain native byte storage, instructions and predicates. Unrecognized
or unknown accesses retain the complete auxiliary cell set. The stock checker and
native P retain their current implementations. The design sentence is in
kprog/docs/design.md: specialize the faithful ISA interpreter to P and check B
with the stock verifier.

The preceding read-set application check is 5703027559, with 17 Tracee programs
accepted out of 167. ../index-bounds-check.log records the native counter and
control-flow cases. The individual new-B records and counts are written after
the affected-program and application checks. verification-tool.txt names the
verification tool commit used for the loads.
