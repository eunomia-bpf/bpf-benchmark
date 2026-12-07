xframe166: dead compiler cell retirement at the native stack-SP branch

Candidate 6d789e5e7a extends the existing machine-byte liveness pass to
native stack-SP equality branches, after their operands are loaded.
The retained B at ff1588f7e2 loads fp-360 into R8 at B331590 and compares
R8 with -184 at B331593. From successors B331594 and B331878, the first
slot accesses are full eight-byte stores at B331604 and B331888,
respectively, after eleven visited instructions on each path. There is
no intervening slot read or call. Clearing the dead private cell at the
branch keeps the native SP register and all live frame bytes unchanged.
Non-addressed cells with recognized accesses are the pass's only inputs.

The earlier RSI lifetime candidate a2c4a865e1 is included underneath.
The native read/write-mask analysis from P0x1574 crosses 120 instructions
and stops at five full overwrites with no incoming RSI read. It preserves
partial writes, unknown calls and observable outer outputs. Recovery
492b7540b3 restores the five generator paths from ff1588f7e2. These
candidate commits are in the task worktree and have not landed.

Tests: eight register lifetime cases and ten spill-byte cases pass.
The stack-SP cases exercise load-before-retirement and a live read on
one successor. Full snapshot evidence separately records 3,744 arrivals
from B331466 to B331591 with R8=-168 and fp-360=0; 126 additional
snapshots omit these fields. The predecessor's 67 reconstructed slot
forms remain its recorded observation and do not imply runtime equality.

The exploratory RSI-only generation was stopped before any checker
claim or load, after selecting the direct branch lowering. Its logs and
process receipt remain under rsi-generation/ and rsi-generation-stop.json.
The selected candidate generation is running under a per-process 6 GiB
limit. Its driver compares against the latest retained representative B,
stops at bsame same, and claims changed B before loading. Retained and
busy claims stop without loading; reserved B gets one ordinary stock
load and an indexed verdict. Guest loads run outside the generation
limit. A processing-limit refusal gets the permitted separate diagnostic,
then BTF, natural-loop and native stack-SP branch visit attribution.

Counts before -> after (supplied snapshot, no census and no new verdict):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Next: consume generation.exit and load.json after pipeline PID 1021208
ends. Expected completion is approximately 03:30-03:40Z on 2026-12-07.
If generation or analysis fails, preserve its logs and finish that step
without repeating an indexed B. Read measured-branch.json and record
loop B543's mapped header/body, line 5797's mapped visits and branch
entries. Inspect machine normalizations to confirm dead-cell retirement
at the target branch and the <=512-byte rounded call chain. If the named
representative gains, generate only the remaining refused named
representatives, compare and claim each changed B, load once, and land
with wt.sh land xframe166 on a named gain. Otherwise retain the verdict
and diagnostic evidence, then save/drop the worktree. Keep this worktree
until its generation/load has consumed the source; its TTL remains 3 h.
No semantic blocker has been found; generation and measurement remain.
