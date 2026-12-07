Tracee post-xKDiTz: scoped generic byte-copy output

Candidate b3393e6e3c44a7f5412fffd1a143564f5d47b17d: Keep arm64 generic byte-copy outputs local to each iteration. Restores 15d6b6141f, preserves native byte access order, read-fault recovery, both exit registers and NZCV, and retains the instruction sequence for custom fault callbacks. The matcher proves byte/next-index overwrites before reads and NZCV overwrite by CMP at the sole backedge. liveness-evidence.json records the local argument. Fourteen focused semantic tests pass.

Pipeline state: complete; status: refused; worktree return code: 0. Rounded frame chain: 416 B. Production source and verification source: b3393e6e3c44a7f5412fffd1a143564f5d47b17d. New-B observations, comparison and claim information are retained in instruction-evidence.json and records.json. The prior 15d6b6141f B keeps its processing-limit refusal, 16777217 processed, B52235/P0x45e0, 416 B rounded frames.

/workspaces/kprog-raw/agenerr177/results/agenerr177-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz	refused	B45538	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=392+0

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Other applications unchanged; none generated or loaded.

NEXT: Read instruction-evidence.json and the retained new-B verdict. For a processing-limit refusal, map its instruction and capture this B once to measure remaining iterator state; restore the saved candidate for the next focused lowering change. Do not repeat its ordinary load.
Raw outputs: /workspaces/kprog-raw/agenerr177/. Background generation and load pipeline has ended. Blockers: none; see pipeline-state.json. The candidate was saved and dropped, or its worktree action is recorded in pipeline-state.json.
