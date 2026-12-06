# aframe262: local pure-projection placement

The 64-byte boundary from aframe257 is the smallest completed chain: 520/40-byte frames, rounded chain 608 bytes. The 96-byte boundary is 560/56 bytes, rounded chain 640 bytes. Moving pure projections to local uses retains the 608-byte chain and 292/112-byte live peaks. The entry witness is machine block 12839, `do.body885908.i.i.i.i`, COPY opcode 19, slot 1582672r; resident objects total 253 bytes.

Saved production candidates: c19d1755a8 (2242 additions, 46 deletions, restored measured sequence) and e386c9125f (47 additions, two deletions, local placement and semantic coverage). Neither is landed. The design sentence followed is: “针对某个具体目标程序特化,把解释器坍缩成 straight-line eBPF,交给 stock eBPF verifier 做它平常那套安全分析。”

The 72 semantic fixtures each cover 65,536 inputs at O0 and O2; all four before/after checksums agree per fixture. LLVM verification passes. The baseline and candidate retain 278 debug types, 28 subprograms and both function debug attachments. Measurements and artifact hashes are in the JSON files beside this receipt. Preliminary fixture assertion failures and input-path corrections remain in `/workspaces/kprog-raw/aframe262/`.

No complete B was emitted and no checker load was attempted because the measured rounded chain is still 608 bytes. Counts in counts.tsv remain the inherited census counts, 264/349. The 32/64-byte cuts at the measured entry peak run independently of the removed worktree. See result.md and pending-jobs.json for the continuation.
