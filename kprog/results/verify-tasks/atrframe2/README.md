# Tracee arm64 zero-test lowering

The retained packing candidate was restored at master 79c2cae375. Seven pointer/scalar refusals group into six requests at B10133 / P 0x1364 (`cbz x24`) and post-zxouP5 at B8249 / P 0x126c (`cbz x23`). The native instruction and B debug line mapping are in site-evidence.json. The source-rendering generator files match the earlier candidate commit.

Candidate dc3cf3dc67 restores four-bit tag packing. Candidate 4d0a6ce7bf adds one call to the existing identity barrier between zero-test materialization and its predicate. The candidates are saved, with no production landing, at /workspaces/kprog-raw/worktrees-saved/kprog-atrframe2-20261205T162917Z.

Six requests were generated from clean candidate 4d0a6ce7bf. All six executable B comparisons were different from their atrframe1 objects. Each rounded combined frame is 352 B before and after. The shared index granted five first loads. post-XNsb6b reused an indexed result after the equivalent B claim completed. Five loads and one indexed reuse give 0 accepted and 6 refused. kprog/verify at 4d0a6ce7bf was packaged in the load manifest. Spark1 KVM load identities, immutable object hashes, context, and indexed verdicts are retained under /workspaces/kprog-raw/atrframe2/.

All six candidate verdicts stop at B9540, after 8541 processed instructions, with stack depth 312+24 B. At P 0x1fcc (`ldrb w9, [x24, w8, uxtw]`), B reads one byte at task_info_map offset 200 with value_size=200. new-site-evidence.json retains the pointer state and instruction mapping. This records the candidate B refusal. The source access classification remains to be determined. The zero-test path has no completed acceptance proof; candidate disassembly still contains a negation near that test.

Tracee cohort counts: 0/9 accepted and 9/9 refused before; 0/9 accepted and 9/9 refused after. The other three requests retain their earlier B/verdicts without generation or load. Counts describe these nine requests only. Each earlier B verdict remains attached to its recorded generating commit.

Generation completed with exit status 0. The load archive was received and its five verdicts indexed. The task HTTP server was stopped and the worktree was removed. No generation or guest load remains pending.
