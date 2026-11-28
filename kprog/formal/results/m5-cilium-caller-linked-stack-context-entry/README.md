# Reached stack through StackContextEntry

`Arm64CiliumCallerLinkedStackContextEntry.entry` extends the SAME reached-context-stack execution.
The three original context-GPR stores set R0 to the context pointer, R0 tag to1, and R30 tag to10. CurrentGPR reflects these changes.
The accepted actual suffix and its existing frame are instantiated with the
original allocated stack binding and a checked distinct stack identifier.
Every private-stack load still equals its corresponding load from the actual
second context callback's supplied heap. The original 32-byte allocation
retains Freeable permission through the preserved access map.

All earlier resources and readbacks, including both actual linked table
execution/store witnesses, callback traces, temporaries, caller frame, access
map, and frontier remain attached to one execution. Intentional scalar,
helper/ABI, and GPR updates retain their original source-defined values.
Existing entry APIs and callback outcome contracts are unchanged. No initial
stack-byte claim, callback purity, new effect premise, or old-world execution
transport is introduced.

The five-stage batch validation and complete compressed logs are in
`../m5-cilium-caller-linked-stack-context-entry/`. Exact sources, uncompressed
raw logs, receipts, and publication records remain under
`/workspaces/kprog-raw/formal/m5-cneg/20261122T123023Z`.
Header/null/tail/vector-pointer-loop stack preservation, native stack mapping
and alias coverage, loaded text/globals, whole-state/whole-program refinement,
and O1/O2/O4 recount remain M5 work. M6 follows M5. This captured Clight proof
makes no claim about a regenerated runtime image.
