# Reached stack through linked flag callbacks

`Arm64CiliumCallerLinkedStackFlagEntry.entry` extends the same context-stack
and table execution through the four original flag callbacks and byte stores.
The existing explicit callback local-frame contract and checked distinct
stack identifier preserve every private-stack load from the second context
callback's supplied heap. The actual 32-byte allocation keeps its permissions.

Both linked table run/store resources, GPR/table/ABI/CB/default reads, exact
traces and temporaries, and caller frame/access/frontier remain. Original
public APIs and callback contracts are unchanged. No original-uninitialized
stack or provider purity is assumed.

The batch validation and complete logs reside in
`../m5-cilium-caller-linked-stack-vector-entry/`. Raw source, logs and receipts
remain under `/workspaces/kprog-raw/formal/m5-cneg/20261122T123023Z`.
Remaining caller-prefix preservation, native stack mapping/alias coverage,
loaded text/globals, whole-state refinement and O1/O2/O4 recount precede M6.
This captured Clight proof makes no regenerated runtime-image fidelity claim.
