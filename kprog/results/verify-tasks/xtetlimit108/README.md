# Scalar CMP materialization and branch intervals

Candidate 601cb56ea4 restores saved candidate d5ac77b59a and limits arithmetic 32-bit CMP zero-flag materialization to adjacent equality SETcc consumers. Branch consumers retain direct comparison expressions. The design sentence followed is the faithful interpreter's instruction-by-instruction translation without inserted checks (kprog/docs/design.md, validation step 2). Native comparisons, modulo-2^32 arithmetic, other flags and stack lifetimes retain their semantics.

| Application | Retained landed acceptance before | After |
| --- | ---: | ---: |
| Tetragon | 0/14 | 0/14 |

Other applications were untouched. The other twelve Tetragon requests were not generated or loaded because the representatives have no gain yet.

The predecessor pipeline completed generation and loads with exit 0. B at d5ac77b59a for post-13aOPX was refused after 14,143 processed instructions at B36034 with a 512-byte frame. post-1O5BCt reused that indexed refusal without a load. Both generated representatives contain 66,129 executable instruction slots. The actual load was summarized with vlog.py; no B was loaded again. Predecessor verification identity records launcher d5ac77b59a and guest script 42fcceacadeccb063f960d8a1beeaca6b036c403.

B36034 maps to native P0x23dc, an indexed 64-bit load with RCX scaled by eight. Native CMP P0x23c6/P0x23d3 compares ECX with two before JA/JBE. The checker reaches the load with index interval 2..4294967295: arithmetic ZF combined with CF no longer exposes the upper bound through a direct operand comparison. At B36018 the emitted comparison establishes the lower bound two, and B36019 tests a separately materialized zero flag. The retained map value has 25,632 bytes. The original refusal remains indexed. instruction-evidence.json contains BTF mappings and source states; measured-cause.json and refusal-excerpt.txt provide the focused evidence.

The candidate retains arithmetic materialization at the measured CMP P0x22ab before SETE. Source-selection checks cover all 60 emitted scalar word comparisons: ten adjacent equality SETcc sites use arithmetic, and fifty retain direct comparisons, including P0x23c6/P0x23d3. Native CMP checks cover 131,153 pairs with zero mismatches. Python compilation passed. These checks add no checker load.

Pipeline PID 79785 is running from /workspaces/kprog-raw/xtetlimit108/run.sh, with expected finish approximately 2026-12-06T14:35Z. It generates only post-13aOPX and post-1O5BCt from the task worktree under a generation-only 6 GB limit, compares each with retained B from xtetlimit107 using bsame.py, checks frame size at most 512 bytes, and claims the shared verdict index. Retained and busy claims skip loading; only a reserved changed B loads once in a fresh guest output directory. Guest loads run outside the generation limit. Its verification identity is written before loads.

Raw output: /workspaces/kprog-raw/xtetlimit108/{generation.exit,load-driver.exit,frames.json,load-results-all.json,post-13aOPX-comparison.txt,post-1O5BCt-comparison.txt,verify-identity.json,load-post-*/}. Compiler scratch: /var/tmp/kprog-tmp/xtetlimit108. The predecessor worktree was saved and removed with wt.sh drop xtetlimit107; its candidate and evidence remain. The current worktree /var/tmp/kprog-worktrees/kprog-xtetlimit108 was created about 14:22Z and must be removed before 17:22Z; plan cleanup by 17:10Z.

Exact next step: inspect the pipeline exit files, comparisons, frames and load results, summarize each actual load with vlog.py, and retain all indexed verdicts. If representatives gain, land 601cb56ea4 with wt.sh land xtetlimit108, then generate/compare/index-load only the other twelve requests lacking retained acceptance. If representatives do not gain, map the first new refusal to P without another diagnostic load, record its measured cause and use wt.sh drop xtetlimit108 to save and remove the candidate. Remove scratch once its consumers end. Keep raw logs and evidence.

Blockers: no external blocker; representative generation and loads are running. The candidate has not landed, and current retained landed counts remain Tetragon 0/14.
