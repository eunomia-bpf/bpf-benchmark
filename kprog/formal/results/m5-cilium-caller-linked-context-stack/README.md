# Actual linked context callbacks and reached private stack

`Arm64CiliumCallerLinkedContextStack.entry` delegates once to the accepted
actual linked context-prefix execution. Its `Reached` witness retains both
external calls, both traces, both supplied heaps, both ABI stores, the final
ABI pointer reads, the original caller frame, access map, and frontier.

The witness identifies the original `___a64_stack` union through the existing
allocated-local bindings. Its size is 32 bytes. Allocation and the existing
adapter access contract give Freeable permission throughout that range.
The union is distinct from the ABI object, so every load from the reached
stack equals the corresponding load from the second callback's supplied
heap. This includes undefined bytes and failed loads without replacing them.

The existing context adapter contract preserves old blocks and the ABI
object; it does not preserve every newly allocated local. This proof therefore
records the actual reached stack contents. It adds no adapter purity, local
frame, successful final-reader, or original uninitialized-stack premise.
Propagation through later initializers, native stack mapping and alias
coverage, loaded text and globals, whole-state refinement, and O1/O2/O4
recount remain subsequent M5 work. This is a captured Clight proof, with no
claim about a regenerated runtime image. M6 follows M5.

`validation.json`, `Query.lean`, and the compressed complete logs record the
checks. Uncompressed raw logs, the exact checked source, launch receipt, and
publication records remain under
`/workspaces/kprog-raw/formal/m5-cneg/20261122T123023Z`.
