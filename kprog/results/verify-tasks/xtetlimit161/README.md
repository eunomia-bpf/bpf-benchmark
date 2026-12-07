Production candidate (not landed): 9ea891304f Preserve scalar operand relations in equality branch lowering.
Restored source commits:
9ea891304f Preserve scalar operand relations in equality branch lowering
3a827db579 Preserve proven storage types when restoring immutable frame words
557525421f Specialize external word reads to their source storage types
73829ba848 Check field aliases across distinct and repeated map lookups
ca366f3236 Keep offset map handles outside field provenance
df8aa99fa1 Initialize native decoder imports before field forwarding tests
a9cd26e8e3 Forward per-CPU map fields across disjoint native effects
c3af3df3da Preserve narrow stack values across disjoint writes
b7638e58a5 Retain register-written scalar subwords in stack value cells
ea656132c8 Retain capped cursor candidate for count interval continuation

B at 322e8d3ce1: post-13aOPX refused at B23822 after 16,777,217 processed instructions; frame 480 B. post-1O5BCt retains the indexed refusal with no additional load. B23822 maps to the inlined memory-read helper on the fallthrough after P0x1f0d; the preceding scalar comparison is P0x1f0a. analyze.py reports the last generated-C caller mapping as P0x1f0d. Earlier B at 61def45fbb remains refused at B25634/P0x211d after 16,777,217 processed instructions with a 488-byte frame.
The candidate keeps scalar equality as a direct comparison of the native operands. It preserves the equality value, native subtraction flags and branch behavior. This follows design.md: a faithful ISA interpreter specialized to the target program. Seventeen focused tests pass (2 typed restores, 2 external words, 13 field-forwarding tests).
Retained Tetragon 0/14 -> 0/14; representatives 0/2 -> 0/2. Candidate verdicts pending. Other applications outside scope.
Pipeline PID 1245084; generation subshell PID 1245085; source-evidence PID 1245461. Expected pipeline completion about 2026-12-07T06:41Z. Outputs: /workspaces/kprog-raw/xtetlimit161/generation.exit, pipeline.exit, candidate2-load-results-post-*.json. Generation alone has the 6 GB limit; guest loads run outside it. The driver compares with retained B at 322e8d3ce1 using bsame.py, then claims the verdict key; retained or busy keys skip loads. Representative loads run sequentially to reuse identical bytecode verdicts.
Worktree /var/tmp/kprog-worktrees/kprog-xtetlimit161 created about 06:27Z; remove before 09:27Z. Predecessor xtetlimit160 was saved and dropped after completed analysis. Raw evidence stays on /workspaces.
Exact next step: once pipeline.exit exists, run /workspaces/kprog-raw/xtetlimit161/analyze.py and frames2.py once (read-only; no repeated claim or load). Read source-evidence.log first and ensure /var/tmp/kprog-tmp/xtetlimit161/render.c exists. If a representative gains, generate only the other twelve still-refused named requests, compare/claim/load changed B once, then wt.sh land xtetlimit161. Otherwise record the first refusal's B/P mapping and processed count alongside B23822/P0x1f0d, and save/drop this worktree before the next source-value change. Remove generation scratch after completed analysis.
No external blocker. Only background completion remains in this session.
