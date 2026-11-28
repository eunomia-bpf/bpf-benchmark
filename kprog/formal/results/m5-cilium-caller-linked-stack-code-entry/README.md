# Code-register observation at the same linked stack entry

`Arm64CiliumCallerLinkedStackCodeEntry.entry` invokes the accepted stack/native
entry once and adds the existing code-register relation from actual consumer
reads. The label map is arbitrary; initial tags are0/1/10, so no CODE9 label
resolution or loaded-instruction premise is needed at this point.
All original source/native register observations, reached context and stack
resources, byte-region preservation law, header stack extent/bias readbacks,
traces, temporaries, frames, access map and frontier remain on the same run.
No entry outcome contract or old public API changes.

The adapter inspection resolves a compiler boundary. In
`kprog/arm64/arm64_sim_local_bpf.h:312`, the `__COMPCERT__` entry branch calls
`kprog_c_context_pointer`; the normal branch reads the context field directly.
The field-load macros likewise select formal adapters only for CompCert.
`formal/c/Platform.h:82` declares that formal external. A production C body
for this compiler-only symbol is therefore not expected. Its absence is not
a runtime missing-symbol claim. The open proof obligation is to interpret
the formal adapter consistently with native verifier-converted pointer
exposure and effects. Host test adapters alone do not establish that relation
or its preservation of newly allocated locals.

`adapter-boundary.json` records inspected source hashes and the complete
tracked-source search command; `adapter-search.log.gz` retains its exact output.
`validation.json`, `Query.lean` and the remaining compressed complete logs
cover both proof modules. Raw source snapshots, uncompressed logs, receipts
and publication records remain under
`/workspaces/kprog-raw/formal/m5-cneg/20261122T123023Z`.

Loaded text and actual label/physical-PC bindings, native invocation/adapter
byte binding, mapping and alias coverage, control/history and whole-state/
whole-program refinement, and O1/O2/O4 recount remain M5 work. M6 follows M5.
No regenerated runtime-image fidelity or complete loaded-code claim is made.
