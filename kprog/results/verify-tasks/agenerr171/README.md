Tracee post-xKDiTz: native copy bound exit

Candidate commit 336c922b4a completes the native equality exit inside the final nonzero-byte iteration. The zero-byte exit takes precedence. Native memory order, next index, byte value and NZCV are retained. The design sentence is: I is a faithful translator that inserts no checks.

Restored candidate commits on current master: 9e5c64509c (806668c173), c5afd4e876 (14c25742bd), bcbd098b4b (e26e213a21), 4156887568 (79d181488c). The production change is 336c922b4a. These are candidate hashes; landing may change them.

The completed e26e213a21 diagnostic capture was analyzed once for iterator heads. At the iterator return, R6 and R9 vary in snapshots but are overwritten before their next read in direct bytecode liveness. Varying live direct stack fields follow; the evidence JSON retains every interval. Indirect stack aliases are not resolved by this liveness analysis.
B52654 / P0x4700: 96 visits, 96 snapshots; varying live fields fp-8, fp-264, fp-304, fp-320, fp-328, fp-336, fp-344, fp-192.
B50682 / P0x44c8: 96 visits, 96 snapshots; varying live fields fp-8, fp-264, fp-304, fp-320, fp-328, fp-336, fp-344, fp-192.
B54626 / P0x4938: 92 visits, 93 snapshots; varying live fields fp-8, fp-264, fp-304, fp-320, fp-328, fp-336, fp-344, fp-192.

Seven tests passed: generic native memory/register/NZCV comparisons (including zero and bound exits and overlapping copies), map-copy comparisons, and stack-coordinate checks.

Pipeline state: complete. Source and verification commit: 336c922b4a51276414231471f12fd42623cdf549. Generation is restricted to post-xKDiTz, CPUs 8-19, one process limited to 6 GiB. Guest loads use 16 GiB outside that limit. bsame decides by its printed word; indexed claims decide reuse, reservation or busy before a changed B is loaded once.
{"B": "/workspaces/kprog-raw/agenerr171/candidate/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz/trusted_arm64.bpf.o", "B_sha256": "6317ffb5834ae9ea20b411ec3ef34687df43661aa6fcc97c09cb57343b8156d7", "claim_rc": 1, "comparison": "different: rel .relkprobe/trusted sec kprobe/trusted", "context": "/workspaces/kprog-raw/agenerr171/contexts/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.json", "log": "/workspaces/kprog-raw/agenerr171/results/agenerr171-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz", "mode": "one-changed-B-load", "request": "arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz", "source_commit": "336c922b4a51276414231471f12fd42623cdf549", "status": "refused", "verify_commit": "336c922b4a51276414231471f12fd42623cdf549"}

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. No other application is generated or loaded.

Retained e26e213a21 B remains refused: processed 16777217, total_states 1444590, peak_states 44618, first final instruction B53595/P0x4850, checker stack 384+0, rounded static section-frame sum 416 bytes. That verdict stays with that B.

NEXT: read completion-summary.json and the worktree action log. On refusal, summarize its single checker log with vlog.py and map its final instruction using candidate.c.gz. On a landing conflict, restore the saved candidate commits in the next task worktree and resolve that conflict before landing. The indexed verdict remains with this B.

Blocker: the named request has no landed acceptance.
