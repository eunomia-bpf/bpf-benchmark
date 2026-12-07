aframe323: expression-combining candidate committed; generation and follow-through running.

Candidate cb7c51db88 recovers the prerequisite capture lowering while preserving concurrent changes, then applies ordinary LLVM Instruction Combining after final scalar promotion with ten fixed-point iterations. Native P, flags and helper effects are preserved. The 32-input mutable-capture fixture agrees on return values and observable helper effects.

Predecessor da2589bfe6 completed with one 552-byte frame, rounded chain 576 bytes, and stayed unloaded. Saved-final-IR expression combining measures 544 bytes, rounded chain 544 bytes, and stays unloaded. Allocations remain 240 bytes; spills measure 304 bytes (38 objects), compared with predecessor 300 bytes (39 objects) and ba172398b5 entry 152 bytes (19 objects), plus a 16-byte helper frame. The 8-byte frame decrease comes with changed spill packing, not a decrease in spill bytes. Largest remaining allocation: 88-byte stack tags. spill-origins.json lists each spill slot, its loads/stores and native source origins; frequently referenced slots -248/-272/-448 include P+0xcdc and P+0x18a8.

Retained refusal: B at ba172398b5 refused at B98937 / P+0x1430 after 9,229 processed, frames 480/16 bytes, rounded chain 512 bytes. No new stock-checker load has occurred in this session.

Counts before -> after: Tracee 140/169 -> 140/169; post-HZ4h1r 0/1 -> 0/1. Candidate is unlanded.

Running: detached driver PID 1861502; generation PID 1861598. Expected finish: 2026-12-07T18:25:00Z. Raw output: /workspaces/kprog-raw/aframe323/. The driver measures generated frames, compares with the most recent retained B using bsame.py, claims and loads a changed in-limit B once, indexes its verdict, lands an acceptance or saves/drops the candidate, and commits the final receipt. Over-limit B stays unloaded. The driver writes completion.json and followthrough.done.

Exact next step: Read completion.json, generated-checks.json and comparison.txt once. Summarize any new indexed load with vlog.py; do not claim or load it again. If follow-through is incomplete, finish only its missing step. If generated frames exceed 512 bytes, read spill-origins.json and frame-object-comparison.json; shorten the post-inlining native live ranges at P+0xcdc and P+0x18a8 first, preserving native values, then generate, measure, compare and load a changed in-limit B once. The worktree remains with the running driver until it lands or drops it.

Blocker to a load in the measured saved IR: 544-byte frame exceeds 512 bytes. Generated candidate frames and verdict are pending.
