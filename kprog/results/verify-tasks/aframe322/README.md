aframe322: final capture promotion candidate da2589bfe632263328b3c7f99631ba562d1404c7; full generation in progress.

Predecessor aframe320 completed with frames 688/40 B, rounded chain 768 B, and remained unloaded. Its largest new object is capture.compact at 136 B. LLVM inlining plus scalar replacement removes this object on the saved final IR. The measured single frame is 544 B (240 allocation bytes and 296 spill bytes); rounded chain 544 B, unloaded. The largest remaining allocation is the unchanged 88-byte stack-tag object. This experiment is recorded separately from full generation at the candidate commit.

The candidate recovers aframe320 prerequisites with concurrent changes merged, then inlines the single private capture consumer and runs standard scalar promotion. Native source, flags, architectural values and helper effects are preserved. Four constant-capture cases agree over 64 inputs; 48 sequential scratch results agree; the new mutable-capture fixture preserves results and volatile helper effects over 32 inputs.

Retained B at ba172398b5: refused at B98937 / P+0x1430, processed 9,229, frames 480/16 B, rounded chain 512 B. The slot-32 reload at P+0xf9c reads the scalar stack representative at B29056 and spills it at B27884. No new load has occurred in this session.

Named counts before -> after: Tracee 140/169 -> 140/169; post-HZ4h1r 0/1 -> 0/1, pending full generation.

Running: generation PID 1833481; follow-through PID 1833834. Expected finish by 2026-12-07T18:15:00Z. Raw outputs: /workspaces/kprog-raw/aframe322/. The task worktree remains under the detached pipeline, which saves/drops it on an over-limit frame or refusal and lands only on acceptance.

Exact next step: Read completion.json and followthrough.done once the driver exits. The driver measures frames, compares against the retained ba172398b5 B with bsame.py, skips an over-limit or identical B, and uses vindex claim before any first changed-B load. Summarize a new load once with vlog.py. Finish only any missing step. If full generation retains the 544-byte frame, inspect the remaining spills and test standard LLVM instcombine after final capture promotion before the next generation; retain all prior objects and verdicts.
