Tracee post-xKDiTz: preserve the native copy bound at iterator exhaustion

Candidate commits (not yet landed):
45659c9865 Retain bounded arm64 copy and stack-coordinate prerequisites (restores de1676222a).
b5b0e03984 Preserve arm64 copy bounds at iterator exhaustion (10 production additions, seven production deletions; five test additions, three deletions; one evidence row).

The agenerr162 rotating capture contains 522,146 instruction records and 13,813 distinct instructions. B55800-B55802 at native P0x4934 has 267 visits; B49743-B49745 at P0x428c, B51762-B51764 at P0x44c4, and B53781-B53783 at P0x46fc have 263 visits each. These are iterator cleanup sites. The direct instruction samples retain identical frame-pointer values with different reference IDs. The reconstructed nearby state summary records copy positions 0..4094, some iterator scalar intervals extending to 0x7fffffff, map offsets 0..16383, and varying byte/count stack values. instruction-evidence.json retains the exact intervals and the distinction between the two summaries. The first refusal remains B50144 / native P0x4314 for B at d4a1604848; that B keeps its indexed refusal and receives no ordinary reload.

The change expresses each iterator position within the existing native bound mask. A first-zero exit keeps its actual copied count, next register, zero byte and test flags. Normal exhaustion writes the original compared bound into the native count/next registers and retains the final byte and comparison flags. Forward overlap order, null-source behavior and untouched registers on zero length are preserved. The copy differential test, extended through bounds 4094/4095, and three stack-coordinate tests pass.

Scope: arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz only. Earlier accepted requests receive zero generation and zero load. The source and verification commit is b5b0e03984. Generation has its own 6 GiB limit; the Spark guest uses 16 GiB outside that limit. The driver checks the rounded frame chain before comparison, uses the printed first word from bsame.py, and claims only a changed B. Claim exit 0 retains a verdict, exit 1 permits the first load, and exit 3 defers without loading. A collector indexes the result and lands on the named acceptance, otherwise saves and drops the task worktree. No timing or paper changes were made.

Completed stage: saved-and-dropped.
/workspaces/kprog-raw/agenerr163/results/agenerr163-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz	refused	B51793	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=392+0

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1.
Transfer server stopped after collection.
NEXT: read completion-summary.json and the retained first-load log; map the first refusal through BTF and candidate.c. If processing remains the cause, capture the current B once using agenerr21 diagnostics, compare the most-visited instruction with agenerr163/instruction-evidence.json, and change its next live value. No B with an indexed verdict is loaded again. Candidate commits were saved and the task worktree dropped.
