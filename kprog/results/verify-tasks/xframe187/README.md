# xframe187: base-relative stack-address intervals

B at b7833fd6c2 is refused at B39237 after 63,298 processed instructions.
The helper call at native P0x1553 consumes the stack-address argument
formed by LEA at P0x154e. The frame is 464 B; the rounded chain is 480 B.
The comparison with 9ad9266375 is different, the claim was reserved, one
load completed, and the refusal was added to the shared verdict index.
The earlier B at 9ad9266375 stays refused at B37671 / P0x154e after 63,430.
The verification source commit is 42fcceacadeccb063f960d8a1beeaca6b036c403.

The new evidence shows offsets -180 and -164 with correct signed bounds,
but an unsigned upper bound near 2^64 when added to the arena end.
Candidate 548e2a8fd9 forms the same modular address from the arena start
with scalar indices 68 and 84. Native values, zero initialization, zero
extension, tags and flags are preserved. It adds no runtime branch.
The design sentence is: 受保护的 service 把忠实解释器 I 特化到 P.
The candidate includes the five inherited unlanded changes
6ae8357ea1, e957b3d3e5, 285dd1eb2a, a37a53fdeb and b7833fd6c2.
Their former worktree was saved and dropped before creating xframe187.

Validation passed: five native LEA tests, six copy-count tests, nine
private-store cases, and a compiled address test covering ten native
values. The compiled bounded cases expose nonnegative indices before
pointer addition. These checks use ordinary static lowering semantics.

Generation is running in the task worktree with a 6 GiB generation limit.
The driver compares against the retained b7833fd6c2 B, stops on unchanged
B or a retained/busy claim, records any chain above 512 B without loading,
and loads a changed unindexed B once outside the generation memory limit.
The complete job outputs remain under /workspaces/kprog-raw/xframe187/.

| Application | Named before | Named after | Application before | Application after |
| --- | --- | --- | --- | --- |
| Tetragon | 0/33 | 0/33 | 68/116 | 68/116 |
| Tracee | 0/19 | 0/19 | 132/165 | 132/165 |

Counts retain the supplied snapshot; no census was run. The new candidate
has no completed verdict. result.md records the exact continuation.
