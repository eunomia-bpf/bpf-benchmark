# Reached stack through the linked LR store

`Arm64CiliumCallerLinkedStackLR.entry` extends the same reached context-stack
and flag execution with the accepted actual linked LR zero store and its
three internal steps. Allocated-local separation proves the stack differs
from LR, so the original other-block store frame preserves its full loads.

The actual zero readback, all prior observers and linked table resources,
traces, temporaries, caller frame, access map and frontier remain on the same
execution. Stack contents still come from the actual second context callback;
its original 32-byte allocation retains Freeable permission. No context or
kind6 callback assumption and no previous public API changes.

Batch validation and complete logs are in
`../m5-cilium-caller-linked-stack-vector-entry/`. Exact source and raw receipts
remain under `/workspaces/kprog-raw/formal/m5-cneg/20261122T123023Z`.
Native mapping, remaining caller prefix, whole-state/whole-program refinement
and O1/O2/O4 recount precede M6. No current runtime-image fidelity is claimed.
