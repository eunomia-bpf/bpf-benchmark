Exact callback count publication candidate

Candidate 7852233ad2 passes the exact min/borrow SUB32 result to its sole following native DWORD store. The existing store handler retains its byte width, native address, tag invalidation and stack lifetime effects. The SUB32 architectural register update and subtraction flags remain before the store. Another entry into the store, a different source, an indexed address or a different width retains ordinary lowering. The generated callback P0x2b3c/P0x2b3f contains one direct publication and one store label. Caller P0xb3d retains its actual native reload. This follows design.md: “a once-verified, faithful ISA interpreter”. Freeze-open rows name the predecessor instruction evidence.

This candidate addresses direct publication of the computed callback value. It does not yet establish the requested shared count representation across caller and callback. Source analysis records one state at P0xaf0 and P0xb3d, and no states at callback P0x2928, P0x2b1a or P0x2b3f. That is a source-analysis observation, not a statement that the callback executed on the retained refusal path. callback-input.json and source-evidence.json preserve it. The actual generated B comparison and first-load verdict remain pending.

Validation: 36 focused checks passed, including five new result-to-store selection/render checks; Python syntax and git diff --check passed. The generated count body passed 300 host cases comparing native DWORD bytes, untouched context bytes, register values and subtraction operands/result, with zero, one and two callback iterations and uint32 boundary inputs. The host harness models the existing store API for the generated body; whole-handler translation is checked by the generation pipeline. Raw semantic-check source and log are retained.

Restored production chain and candidate (all unlanded):
7852233ad2 Pass exact callback count results into native DWORD stores
4060ecd052 Retain remaining-count private words in full-width frame cells
06c5209c82 Keep compared-register edge liveness explicit
ab4711f0d1 Retain direct interval-compared loads in full-width frame storage
cfcec760de Retain current eight-tag frame declarations with saved scalar payloads
f3efbe7c72 Preserve full-width compared scalars through private frame spills

Counts before -> recorded after: x86 Tetragon 0/14 -> 0/14; named representatives post-13aOPX and post-1O5BCt 0/2 -> 0/2. Other applications outside this task. Retained B at d26e741f5b remains refused at B12731/P0xce4 after 624,617 processed instructions, with frames 440/0 B (rounded combined 448 B). This session has not claimed a new acceptance or repeated a retained load.

Background pipeline PID 1400277 started 2026-12-07T10:00:56Z, expected finish about 10:15Z. It generates only the two still-refused requests from 7852233ad2, records frames, compares against xtetlimit171/gen using bsame.py, and follows lookup/claim/load/add. Same, retained and busy decisions stop before loading. Generation alone has a 6 GiB limit. Guest loads run outside that limit. The source identity is recorded in gen.json; verify-identity.json records launcher and guest identities before comparisons and loads. Raw root: /workspaces/kprog-raw/xtetlimit173/. Completion markers: generation.exit, pipeline.exit and job.exit; decisions: post-*-comparison2.txt, post-*-claim2.json and candidate2-load-results-post-*.json.

The task worktree remains at /var/tmp/kprog-worktrees/kprog-xtetlimit173 for that pipeline. Created about 09:55Z; land or save/drop by 12:25Z, hard TTL about 12:55Z. Scratch compiler products remain while generation uses them. All run logs and results are on persistent storage from creation.

Exact next step: after PID 1400277 exits, inspect generation.exit/job.exit, candidate2-frames.json, comparisons and per-request results without repeating any completed load. Summarize any actual first-load logs with coordinator/tools/vlog.py. A same result keeps the predecessor verdict. If a representative gains, generate only the other twelve named requests still lacking retained acceptance, compare their retained B and load changed reserved keys once, then land through wt.sh land xtetlimit173. Otherwise map the next first refusal, inspect callback target/context lowering and give the actual native cell a representation shared by both paths; this direct-publication candidate alone makes no claim that caller P0xb3d has interval 0..4096. Save/drop the worktree and commit the completed receipt. Remove scratch intermediates only once no running job uses them.

Blockers: the complete shared caller/callback representation remains unimplemented. Generation/comparison/first-load work is running; the session ends under the no-wait rule.
