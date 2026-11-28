# Same reached stack and native registers at linked entry

`Arm64CiliumCallerLinkedStackNativeEntry.entry` invokes the accepted complete
stack-reader entry once. The existing `NativeRegisters.registers` theorem
derives the original native register relation from actual consumer reads and
the unchanged precise invocation matches. The complete reached-context
witness, source/native stack block equality, stack observations, allocation
permissions, resources and readbacks, traces, temporaries, caller frame,
access map and frontier remain attached to that same execution.

The actual header readbacks identify both private-stack views, extent32 and
bias32. The second context callback's supplied heap and reached heap have
equal access maps: this follows from its actual ABI store and the retained
allocation access map. Together with the established stack-load equality,
this proves a byte-region preservation law at native addresses starting at
`origins.stack - 32`, with 64-bit wrapping arithmetic.

That law is an output implication: any native byte binding for the second
callback's supplied stack is preserved at the final stack. It adds no native
memory or callback premise to entry and assumes no final whole-state relation.
It does not prove that a native invocation has the required initial byte
binding. Native invocation/adapter byte binding, mapping and alias coverage,
loaded text/globals, control/history, whole-state/whole-program refinement,
and O1/O2/O4 recount remain M5 work. M6 follows M5. Original public APIs and
context/kind6 outcome contracts remain unchanged. No regenerated runtime-image
fidelity is claimed.

`validation.json`, `Query.lean` and compressed complete logs cover both batch
modules. Exact source snapshots, uncompressed raw logs, receipts and
publication records remain under
`/workspaces/kprog-raw/formal/m5-cneg/20261122T123023Z`.
