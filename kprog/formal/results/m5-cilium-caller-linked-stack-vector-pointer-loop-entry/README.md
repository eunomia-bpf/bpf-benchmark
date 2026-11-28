# Reached stack through VectorPointerLoopEntry

`Arm64CiliumCallerLinkedStackVectorPointerLoopEntry.entry` extends the same reached-context-stack execution.
The complete original vector-pointer loop: four setup steps,32 iterations of11 steps, six exit steps, and64 real pointer stores. NULL vector slots become their original real vector pointers.
The header-store stages use their accepted actual linked suffixes, existing
other-block frames, original allocated stack binding, and checked separation
from the header identifier. Every reached private-stack load equals its
corresponding load in the actual second context callback's supplied heap.
The original 32-byte allocation retains Freeable permission.

The context witness, correct CurrentGPR/scalar/helper/ABI/default values,
all prior readbacks and both actual linked table run/store resources, exact
callback traces and temporaries, caller frame, access map, and frontier
remain attached to one execution. The loop preserves the original index32
and other temporaries. Original source operations, public entry APIs and
callback outcome contracts are unchanged. No initial stack-byte or callback
purity assumption and no old-world execution transport is introduced.

The five-module batch validation, public queries and complete compressed logs
are in `../m5-cilium-caller-linked-stack-reader-entry/`. Exact sources,
uncompressed logs, receipts and publication records remain under
`/workspaces/kprog-raw/formal/m5-cneg/20261122T123023Z`.
Native stack mapping/alias coverage, loaded text/globals, control/history,
whole-state/whole-program refinement, and O1/O2/O4 recount remain M5 work.
M6 follows M5. This captured Clight proof makes no regenerated runtime-image
fidelity claim.
