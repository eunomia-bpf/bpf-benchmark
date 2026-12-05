# arm64 Tetragon unscaled memory provenance

Named-cohort acceptance remains 0/16 before and 0/16 at this checkpoint. New checker loads: zero. Other applications retain their recorded counts; this task did not regenerate them.

Candidate 6b94e26898 preserves entry-context must-nonstack facts at instructions reached by no nested context, extends the existing nonstack route to unscaled memory operations, and restores atetframe33 complete four-bit tag packing. It is committed in the task worktree and is not landed. Production/header delta: 9 insertions, 16 deletions; freeze evidence: 2 lines; new tests: zero.

The previous B refusals remain post-BZEDvA B553732 after 1,443 processed instructions and post-JJoagQ B553965 after 1,352. Both shift a typed process_call_heap pointer in compiler-generated stack-tag indexing. The source instructions are stur w8, [x22, #63] at P0x430 and P0x3e0. Native layout analysis proves x22 nonstack and non-ghost at both instructions, each reached in one entry context. The generator previously discarded every entry-context fact when any nested context existed and omitted unscaled operations from nonstack dispatch.

The source-fact and emission check completed with exit 0 on both retained native proof objects. It confirms nonstack dispatch for the corresponding stur and the ldur at P0x4c. Python syntax and whitespace checks passed; the candidate commit hooks passed. The design basis is validation step 2: specialize the faithful interpreter to P before standard checking.

Generation started at 2026-12-05T19:18:49Z, with two workers, CPUs 8-19 and a 6 GB generation limit. The external clang capture wrapper preserves compressed before-prologepilog MIR without changing production source or compile arguments. The driver then applies the retained atetframe33 scalar spill experiment and compares each resulting B against atetframe33 with bsame.py. It schedules no checker load and takes no index claim.

Raw logs and measurements: /workspaces/kprog-raw/atetframe34/. Background PIDs and measured source facts are in instruction-evidence.json. result.md gives the exact continuation. No new acceptance or frame-size measurement is claimed at this checkpoint.
