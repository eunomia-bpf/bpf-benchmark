aframe140: arm64 Tracee candidate verdict

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
Tracee named cohort: before 0 accepted / 1 refused; after 0 accepted / 1 refused.
Other applications: zero generations and loads in this task; application totals remain with the coordinator census.

Candidate commits, saved with the completed aframe139 worktree:
- deb49e5e54 — Restore saved copy-tail continuation and packed-tag definitions.
- eb40d686b9 — Share exact arm64 copy-tail native prefixes before promotion.
The generation and verification source is eb40d686b97e3f6f4ee9e70d91d1d23be0d351fa.

Generation completed in 313.4 seconds with exit status 0 under ulimit -v 6291456 (6 GiB address space). Peak RSS was not recorded. The completed generation establishes completion within that enforced address-space limit; no generation was repeated to obtain a peak. The aframe139 census records 487,684 allocas, 5,524,841 instructions and 487,119 blocks across five functions. Its main function has 487,637 allocas and 487,066 blocks; the preceding baseline recorded 589,013 allocas and 592,105 blocks.

bsame.py recorded different executable bytecode and relocations. The claim was reserved, the changed B was loaded once by aframe139, and index-add.json records its refusal at 2026-12-06T03:58:25.700462+00:00. Index key: 5a8c9a5d1bcec3a549fed5d9bf6c6178c1954d8ce5dfd91e7110720c3089e59a.

B at eb40d686b9 is refused at B23925, r3 += 16, after 16,777,217 processed instructions against the 16,777,216 processing limit. Stack depth is 440 bytes. BTF line information maps B23915 through B23931 to generated source line 38234: the 64-bit X9 load from X2 with constant offset 16. The retained aframe135 source map assigns that identical source statement to P0x2ef8; the current proof object uniquely disassembles the matching operation at P0x2ef8 as ldr x9, [x2, #0x10]. evidence.json records both mapping checks. This is the instruction-processing limit verdict recorded for this B.

The earlier c3553ab386 B keeps its refusal at B24753 / P0x3314, 16,777,217 processed instructions and a 440-byte frame.
The candidate was saved at /workspaces/kprog-raw/worktrees-saved/kprog-aframe139-20261206T035825Z and its worktree removed with exit status 0. eb40d686b9 is absent from origin/master at ca1e82c6bb9475a95fe17b912cf8410e7a2859c5. This task makes no production change and performs zero new generations, claims or loads.

Exact next step: run one permitted full-buffer state diagnostic for the already indexed eb40d686b9 B with the arm64 agenerr21 capture path, retain the diagnostic beside its existing refusal, and histogram visits by B and P around the measured stop P0x2ef8. Use those measured states to choose the next semantics-preserving lowering reduction. The existing B receives no repeated ordinary checker load. Restore a candidate in a fresh task worktree only when implementing the next measured change.

Blocker: the candidate remains over the checker processing limit. No background job remains for this task; generation, continuation and allocation census PIDs 441068, 443287 and 443766 have exited.
Raw evidence: /workspaces/kprog-raw/aframe140/; preceding generation, comparison, index and load records: /workspaces/kprog-raw/aframe139/.
