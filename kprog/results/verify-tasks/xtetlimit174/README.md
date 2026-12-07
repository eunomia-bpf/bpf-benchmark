Fixed-coordinate DWORD count reload

Predecessor pipeline 1400277 completed: generation.exit=0, pipeline.exit=0 0, job.exit=0. Both post-13aOPX and post-1O5BCt from 7852233ad2 compare same against their retained B. Each keeps its refusal; no claim or load was repeated. Predecessor frames are 440/0 B (rounded combined 448 B). Its two per-request result files are retained under /workspaces/kprog-raw/xtetlimit173/. The aggregate file contains only the second request, so this receipt uses the per-request files.

The retained B at d26e741f5b is refused at B12731/P0xce4 after 624,617 processed instructions. At P0xb3d the native instruction is mov r15d,DWORD PTR [rsp+0x78], with RSP=-280 and count cell [-160,-156). B4755 already reads that cell with a u32 load, producing range 0..0xffffffff. This source-level width change alone does not establish 0..4096. The first-loss evidence and retained log path are in predecessor-evidence.json. The retained log was summarized without a new load.

Candidate 2a581b2eb6cf916efcb9cf510c9b60cf64baa845 extends fixed-coordinate native stack MOV lowering to DWORD loads. It keeps the physical read and lifetime observation first, the original saved-cell reader and narrow selection second, and a zero-extending DWORD destination write. Pointer representatives do not answer a DWORD read. Native flags, address and bytes remain. The rendered P0xb3d uses STACK_READ(-160, X86_WIDTH_32) and the same-width saved-cell lookup. This follows design.md: “a once-verified, faithful ISA interpreter”. The generated B and caller interval remain to be measured.

Validation: 14 fixed-stack checks and five count-publication checks pass, including the DWORD host differential cases. The existing saved-cell test fixture now supplies its current scalar-iteration and saved-value access interfaces. git diff --check passes. Raw logs, source fragment and scripts stay at /workspaces/kprog-raw/xtetlimit174/.

Production commits, all unlanded, restored onto current master:
91b73eb3f2 Preserve full-width compared scalars through private frame spills
1132474365 Retain current eight-tag frame declarations with saved scalar payloads
4de887cade Retain direct interval-compared loads in full-width frame storage
4010ac32a9 Keep compared-register edge liveness explicit
b5e727512f Retain remaining-count private words in full-width frame cells
b44de8e265 Pass exact callback count results into native DWORD stores
2a581b2eb6 Retain DWORD width in fixed-coordinate native stack loads

Counts before -> recorded after: x86 Tetragon 0/14 -> 0/14; named representatives 0/2 -> 0/2. Other applications outside this task. No new acceptance is claimed.

Background pipeline PID 1414472 started 2026-12-07T10:18:25Z; expected finish about 10:35Z. It generates the two still-refused requests from 2a581b2eb6cf916efcb9cf510c9b60cf64baa845, records frames, compares each against xtetlimit173/gen, and performs lookup/claim/load/add only for changed reserved B. Same, retained and busy outcomes stop before loading. Only generation has the 6 GiB process limit. Logs and verdicts are persistent. Completion files: generation.exit, pipeline.exit, job.exit. Decisions and verdicts: post-*-comparison2.txt and candidate2-load-results-post-*.json. Use the per-request result files; the inherited driver rewrites its aggregate file for each request.

The xtetlimit173 worktree was saved and dropped after its pipeline completed. Its saved commits and patch are at /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit173-20261207T101505Z/. The active task worktree is /var/tmp/kprog-worktrees/kprog-xtetlimit174, created 2026-12-07T10:15Z; land or save/drop by 12:45Z, hard TTL about 13:15Z. Scratch remains while the pipeline uses it.

Exact next step: when PID 1414472 exits, read completion markers and both per-request comparisons/results once. Summarize each actual first-load log, and read the P0xb3d count range from that B's log next to the B12731/P0xce4/624617 baseline. Do not repeat any claim or completed load. If a representative gains, generate only the other twelve still-refused named requests, compare each latest retained B and load only changed reserved B once; land through wt.sh land xtetlimit174 when the named requests gain. Otherwise preserve the first refusal, frame count and reload interval, then save/drop the worktree; the next implementation must preserve the shared caller/callback count representation, since a same-width physical map read by itself does not retain the stored interval. Remove compiler intermediates after their consuming step ends.

Blocker: candidate generation/comparison/first-load work is running. The session ends with no pending foreground work under the no-wait rule.
