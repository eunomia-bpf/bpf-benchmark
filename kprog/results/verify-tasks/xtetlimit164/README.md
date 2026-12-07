Compared scalar value retention

Production candidate (not landed): 702893db84a506e005010a1d9b8d855e43d52fbe Retain compared scalar values across direct branch fallthrough.
Restored ff392a419b on current shared source with a clean three-way patch. The only subsequent production adjustment removes the memory clobber after a pure direct scalar comparison branch; source flags and control flow stay intact. Follows design.md: a once-verified, faithful ISA interpreter specialized to the target program. Twenty focused native flag-equivalence, typed-read, frame-restore and field-forwarding tests pass.

Read predecessor outputs once with analyze.py, frames2.py and vlog.py. B at ff392a419b: post-13aOPX refused at B22474 / P0x2244 after 33,297 processed instructions, checker stack 440 B, object frame 448 B. post-1O5BCt retains that same indexed verdict without another load. Earlier B at ed0dd57962 remains refused at B22563 / P0x2244 after 12,118 processed instructions; B at 322e8d3ce1 remains refused at B23822 / P0x1f0d after 16,777,217 processed instructions.

Instruction evidence: B22397 bounds w2 by 1000, then B22400 reloads the same unchanged source register from private storage into w1. The branch fallthrough's compiler memory clobber separates those reads, so B22404 carries an aligned interval through 0xfffffffc into B22474. The candidate keeps the compared scalar value available across fallthrough without adding a runtime condition. The checked source guard is P0x2235/P0x223c, with native copy P0x223e and alignment P0x2241 before P0x2244.

Retained Tetragon 0/14 -> 0/14; representatives 0/2 -> 0/2. Candidate verdicts pending. Other applications are outside scope.

Pipeline PID 1288028; started 2026-12-07T07:22:18Z; expected completion about 07:30Z. Outputs /workspaces/kprog-raw/xtetlimit164/generation.exit, pipeline.exit, candidate2-load-results-post-*.json. Generation alone is limited to 6 GB; guest loads run outside that limit. The driver compares each candidate with retained B at ff392a419b using bsame.py and stops on same, retained or busy keys. Each newly reserved B receives one stock-checker load; representatives run sequentially to share identical-B verdicts. verify-identity.json records the generation and verification source identities.

Worktree /var/tmp/kprog-worktrees/kprog-xtetlimit164 was created about 07:20Z; land or save/drop before 10:20Z. Predecessor xtetlimit163 was saved and dropped after completed analysis; raw evidence remains on /workspaces.

Exact next step: once pipeline.exit exists, run /workspaces/kprog-raw/xtetlimit164/analyze.py and frames2.py once, read-only, with no repeated claim or load. Rendered source /var/tmp/kprog-tmp/xtetlimit164/render.c maps the first refusal. If a representative gains, generate only the other twelve still-refused named requests, compare/claim/load each changed B once, then wt.sh land xtetlimit164. Otherwise record its first B/P refusal, processed count and frame alongside B22474/P0x2244/33,297 and B22563/P0x2244/12,118, then save/drop before the next source-value change. Remove completed compiler scratch after analysis.

No external blocker. Background generation and first-verdict completion remain; this session ends without waiting for the job.
