# Same linked caller entry with retained physical byte regions

Use the accepted linked native-register entry once, preserve all returned
resources, observations, trace, temporaries and frame/access/frontier facts,
and retain every explicitly bound region in the invocation source memory.
The region uses the existing PointerOrigins mapping and its actual source
offset; the native memory view comes from the same Reference.AArch64.State.

This proves retention of supplied old-region byte/permission bindings. It
does not establish missing mapping coverage, private 32-byte stack contents,
loaded text/global addresses, control/history correspondence or whole-P
refinement. No whole-state relation is a premise and no runtime fidelity is
asserted for this captured Clight export.

The current public context-callback Inputs contract preserves old blocks and the
ABI object, but does not itself state a frame for all new caller locals. In
particular, no claim that the new private stack remains uninitialized follows
from that contract here. Binding its actual bytes needs a separate provider
effect proof or an explicitly exposed reached-memory observation.

The first direct check incorrectly destructured the accepted NativeEntry result
as if it already contained the two new region/view witnesses; rcases reached the
default recursion bound. Stage 2 removes only those extra pattern names. The full
229-byte failure log, source hash and receipt remain retained.
