# Reached stack through the linked GPR prefix

`Arm64CiliumCallerLinkedStackGPREntry.entry` starts with the same `Reached`
witness from the actual linked context calls. It executes the original five
CB stores, nine default assignments, and all 31 GPR initializers, including
the 30 original kind6 calls. The complete context witness, final GPR reads,
ABI pointer reads, CB reads, default reads, exact traces and temporaries,
caller frame, access map, and frontier stay attached to one execution.

Every load from the private stack still equals the corresponding load from
the second context callback's supplied heap. CB stores target the distinct
ABI block. Default stores target distinct allocated locals. For defaults,
`defaults_stack_frame` identifies a framing run with the existing 27-step
run by the established internal-step determinism; both use the same linked
environment, source, starting state, step count, and endpoint. No external
determinism assumption is needed for that identification. The GPR suffix
uses its existing outside-local frame and unchanged outcome contracts.
Freeable permission for the actual 32-byte allocation follows from the
retained access map.

This proof does not assert that context callbacks preserve newly allocated
stack bytes or that those bytes are initially defined or undefined. It adds
no context-adapter assumption and changes no previous public theorem.
Propagation through tables, flags, vectors and the remaining caller prefix,
native stack mapping and alias coverage, loaded text and globals,
whole-state refinement, and O1/O2/O4 recount remain subsequent M5 work.
M6 follows M5. There is no regenerated runtime-image fidelity claim.

The complete validation logs are compressed alongside `validation.json`
and `Query.lean`. Exact source, raw logs and receipts, and publication
records remain in `/workspaces/kprog-raw/formal/m5-cneg/20261122T123023Z`.
