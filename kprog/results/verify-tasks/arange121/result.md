Arm64 saved-X25 snapshot candidate verdicts

Production candidate f748e4d49b1d6d42e1f2a74510a9d6e2ee7887cb: Resolve unchanged arm64 saved-copy representation before tail branching.
Proof candidate 9ad1cb662144fa3844c6d787868c60fda0697c74: Record emitted arm64 tail effect comparison.
Both are saved, unlanded commits. This step changes result records only.

Counts for the named cohort, before -> after: Tetragon 0/15 -> 0/15; Tracee 0/6 -> 0/6. The two Tetragon representatives remain 0/2. These are the carried cohort counts, not a new all-application census. The nineteen other requests retain their earlier verdicts and were not generated in this step.

The arange120 pipeline completed generation, executable comparison and indexed claims with exit 0 for each pipeline stage. Both candidate B compare different from their retained arange117 objects. Each claim exited 1 (reserved), each changed B was loaded once, and both collectors added its refusal to the shared verdict index. Read-only lookups in this step return the indexed refusals. No generation, claim or load was repeated.

Request arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR: refused, 16,777,217 processed instructions, first refusal endpoint B165708.
Request arm64_qemu_corpus_19700101_000003_665543-post-7d0EC6: refused, 16,777,217 processed instructions, first refusal endpoint B165708.

Both B were generated starting at f748e4d49b and completed at 9ad1cb6621 with identical recorded source-content identity. Their kprog/verify driver came from task commit 9ad1cb6621. Each guest used 16 GiB on a Spark without the generation memory limit. Candidate stack frames are 440 and 24 bytes; the rounded call chain is 480 bytes. The stock checker reports its instruction-processing limit. The earlier B at a2d35892f6 retains its recorded refusal at B167668 / P0xc68.

For each candidate, BTF line information maps B165708 to generated line 9023, ARM64_OP_LOAD X8 from X8, width 64. The complete line matches the retained generated-line-map entry: native P0xbd0, ldr x8, [x8]. The endpoint instruction is r3 >>= 52. verdicts.json preserves the BTF record, matched native mapping, instruction encoding, object hash, source identities and index key. This is the processing-limit endpoint; a state-frequency cause for this candidate has not been measured. The previous candidate's measured store frequency is evidence for that previous B only.

Collected both result archives and successful index additions; stopped the completed transfer server PID 585189 after checking its command line. Saved and dropped arange120 at 2026-12-06T06:09:15Z through wt.sh. Saved patches and status: /workspaces/kprog-raw/worktrees-saved/kprog-arange120-20261206T060915Z. The task worktree is removed. No candidate was landed because neither representative gained.

Exact next step: use the arange119 arm64 rotating-capture driver for one state-distribution diagnostic of the newly indexed post-3JT6pR B at /workspaces/kprog-raw/arange120/gen/arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR/trusted_arm64.bpf.o, using its arange120 request context. Preserve the indexed verdict. Map the hottest instructions and their differing scalar/tag states to P, then choose a semantics-preserving lowering change for that measured site in a fresh short-lived task worktree. Do not regenerate or ordinarily reload these retained B to reconfirm the verdicts. Restore f748e4d49b and 9ad1cb6621 from the object store or saved patches only when source work needs them.

Step complete: both candidate first verdicts and native instruction evidence are recorded. Landing blocker: neither representative gains. No background generation, guest load or transfer job remains for this task.
