# Entry-derived resources for the linked store continuation

The original reader-entry theorem supplies the actual reached heap,
temporary environment, local storage, pointer tables, GPR observations,
scalar reads and permissions required by the linked width/store theorem.
The return-cache valid byte is derived from the same entry's default reads.
Those facts feed the linked continuation once, with no independent resource
oracle or initial width premise.

The statement retains both executions on their actual environments: the
original entry trace uses `CallerLink.ge`, and the width/provider/writer
continuation uses `LinkedProgram.ge`, starting on that same reached heap.
They are separate execution witnesses. This theorem does not compose their
traces or establish an entry execution in the linked environment.

The initial entry observations and caller frame remain. The linked suffix
retains the actual provider outcome, its explicit supplied resources, all
concrete stores and final data/payload/tag/SP observations. Environment
transport, provider implementation/existence and native/global refinement
remain open. No new coverage count is claimed.
