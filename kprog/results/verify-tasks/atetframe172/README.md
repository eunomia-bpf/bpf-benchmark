Candidate e8d4f60e33 — Reconstruct full-width shifted frame indexes across matching predecessors (not landed).
Arm64 Tetragon post-BZEDvA, 2026-12-06.

Named-cohort counts: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain with the coordinator census. The retained B at 8d967d155b has its existing refusal at B159438/P0x1590. This session has made no verdict claims and no guest loads.

Instruction evidence

The retained f05859694d B has an 816-byte frame. ELF instruction decoding independently maps its first fp-520 access to B2678 (5,477 accesses total) and its first fp-816 access to B22622 (7 emitted accesses). The pre-emission MIR has ten references to the deepest cell: one definition and nine reloads. Emission can remove fallthrough reloads; those are separate counts.

The predecessor virtual-value evidence equated post-coloring spill IDs with greedy spill IDs. These IDs differ. Matching the stores by instruction ordinal within the same machine block gives the following identities, retained in value-lifetime-evidence.json and trace_values.py:

- fp-520: colored slot 495, greedy slot 1663, virtual value %514901, LLVM %21529 = lshr i64 %21526, 3; %21526 = add i64 %.4904989, 272. The definition is in bb.4594 and the original six spill references end at bb.4833. Source line 3611 expands native STP x30,x19 with SP predecrement 16. Colored slot 495 also serves 5,296 STW32 accesses, 74 LDW32 accesses, three STD accesses and 104 LDD accesses; its storage cannot be narrowed as one uniformly u32 cell on this evidence.
- fp-816: colored slot 532, greedy slot 888, virtual value %388489, LLVM %35466 = lshr i64 %35465, 3; %35465 = add i64 %.4904989, 248. It is defined in bb.10780, stored in bb.10823 and reloaded in bb.18334 through bb.20756. Source line 4826 expands the native 32-bit zero store at SP+88. A CFG state traversal shows root cell 457 unchanged on every path from the definition to each of its nine reloads. The full 64-bit scalar is preserved; no bound on its upper bits is assumed.

Candidate implementation

The task worktree started at master 5000209cc0. It retains the pair-tag source of f05859694d and extends the existing frame reconstruction pass to retain a logical right shift after a root-plus-immediate expression. Backward tracing accepts a predecessor merge only when all incoming expressions match, memoizes traces, and preserves the existing forward proof that the root is unchanged at every reload. The four reconstruction tests cover a matching merge, a root write, differing predecessor values and a 32-bit conversion after a shift. Those four tests and the two retained pair-tag tests pass. The production commit cites the stock-checking sentence in kprog/docs/design.md; freeze-open.tsv records this evidence. The native payload addresses and all stack metadata values are kept.

Active generation

Process group 210495: pipeline 210495, generator controller 210496, generation worker 210528; the service/compiler children share this group. It uses worktree kprog/verify/gen.py at e8d4f60e33, arm64, CPUs 8-19, one worker and a generation-only 6 GiB limit. Expected finish around 12:48-12:58Z. Raw output is /workspaces/kprog-raw/atetframe172/. generate.sh records generate.rc, frame.json, comparison.txt and pipeline.rc, then saves/drops the worktree with wt.sh. There is no guest load chained to generation.

Exact next step

Read generate.rc and pipeline.rc. On successful generation, read frame.json and comparison.txt, and inspect artifacts.json for the reconstructed cell list. If frame >512 B, retain that measured cause and continue reducing the remaining full-width scalar lifetimes; no guest load is needed. If frame <=512 B and bsame is different, prepare the arm64 request context, run vindex claim, and load once in a fresh Spark 16 GiB guest only for reserved exit 1. Retained exit 0 and busy exit 3 stop before loading. Compare against the most recent retained B and use indexed verdicts before any load. Land a named gain by restoring e8d4f60e33 in a fresh wt.sh worktree if the pipeline has already dropped this one, with no regeneration or reload of a retained B. If generation reports an error, preserve its log and correct that exact failure first. The saved candidate remains available by hash.
