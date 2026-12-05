# Tracee numeric-copy candidate

The named Tracee cohort remains 0/2 accepted and 2/2 refused. Both B generated at bc8424b8f49a2075bb9e494af63cd5f76933b6b6 received a first load and reached 16777217 processed instructions. post-LSEu4v stopped at B216587 with a 512-byte frame; post-g3rXmG stopped at B143213 with a 424-byte frame. Each result is retained beside its B and source commit. The earlier xlimit1 results remain recorded.

Candidate commits, saved and unlanded:
- bc8424b8f4: represent native eight-byte copy extents with numeric iteration; production +77/-8 and one freeze record.
- ff08d7611d: constrain unsigned-bound recovery to a taken branch edge; production +1/-1.
- c11cbbc9c6: retain scalar lowering for externally entered copy bodies; production +1/-1.

The candidate starts from 54bcb66471 and includes the saved byte-copy exit-count change from a0813d75b4. Native eight-byte copies at P 0x1597, 0x418c and 0x469b acquire numeric iteration, preserving recovered eight-byte reads, store ordering, completed extent, RCX and comparison flags. Native unsigned clamp edges prove the extent. Exit-register equivalence passed for 4,088 extents, 8 through 4,095. Conditional-fallthrough and external-body-entry checks passed. final-check.log records identical lowering for both requests between bc8424b8f4 and c11cbbc9c6. post-g3rXmG has 17 existing numeric byte-copy sites and no branch-lowering change from this candidate.

Generation used the task worktree, CPUs 8-19, two workers and a 6 GiB virtual-memory limit per process. First completed generation took 511.1 s and 161.0 s. A source-pin retry began after the guard corrections; its own processes were stopped after the two requests' lowering equality was established. The retained first-attempt outputs were used. generation.json preserves source-start and source-end fields, and stopped-duplicate.json records the stopped process identities.

bsame.py reported different executable sections and relocations for both requests against their xlimit1 B. Both vindex claims returned 1; both add operations returned 0. No retained B was reloaded. load-identity.json records verification source c11cbbc9c6 and hashes of the loader components. instruction-evidence.json retains DWARF inline chains and BTF source lines. The first refusal maps to X86_OP_TEST_REG on RDX at generated source line 11915; the second maps to the numeric byte-copy iterator at verifier_shaping.h:67, after its drained state. The prior post-g3rXmG P 0x215f map store uses a masked remaining-space offset; the preceding component copy starts at P 0x20bc.

The worktree was dropped after the two refusals. Its three commits and patches are saved at /workspaces/kprog-raw/worktrees-saved/kprog-xlimit2-20261205T060247Z. Raw outputs remain in /workspaces/kprog-raw/xlimit2/. Compiler intermediates are removed after extraction. No task generation or guest load remains running.
