# Native byte bindings for the reached private stack

`Arm64CiliumCallerNativeStackMemory.transport` preserves the existing byte
`Region` relation using equality of the access map and observed loads. It
applies to newly allocated blocks, including the actual private stack;
the earlier old-block `FrameBelow` lemma does not cover those blocks.
Readable and writable permission, defined bytes, and undefined bytes keep
their original meaning. No final native-memory relation is assumed.

`header_stack` derives both original stack-view pointer readbacks, byte
extent32, and bias32 from the actual sixteen tail-store readbacks. It uses
the captured caller's header offsets608/616/656/672, not an older fixture.

The batch validation and complete compressed logs are in
`../m5-cilium-caller-linked-stack-native-entry/`. Exact source, uncompressed
raw logs, receipts and publication records remain under
`/workspaces/kprog-raw/formal/m5-cneg/20261122T123023Z`.
This proves preservation of a supplied byte binding; it does not establish
native invocation memory, alias coverage, loaded text/globals, or whole-state
refinement. Those and whole-program/O1/O2/O4 work precede M6.
