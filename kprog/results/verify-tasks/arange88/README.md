# Arm64 release initialization: arange88 / arange89

Candidate `eaf526ff58727eeb7e8abb8d35c2873a2c442f69` replaces the unrolled stack-release byte initialization with an ordered bounded loop. The interval intersection selects the same bytes, preserving one independent input read and one store per byte, ascending input order, subsequent tag updates, and helper ordering. This follows the faithful interpreter semantics in `kprog/docs/design.md`.

The retained differential check covers 66,732 interval cases, including extreme signed endpoints, with equal bytes, input counts, tags and tag order under undefined-behavior instrumentation. Its original generated C remains at `/var/tmp/kprog-tmp/arange88/check-release.c`; the retained scripts and logs are under `/workspaces/kprog-raw/arange88/`. The isolated release shape changes from 383 instructions and 176 input loads to 37 instructions and one input-load site in a bounded loop.

Both representative bytecodes differ from their arange86 bytecodes according to `bsame.py`. Both index claims returned 1 (reserved). Each changed bytecode/context received one first stock-checker load, on separate 16 GiB arm64 guests. Both verdicts were added durably to the shared index. The candidate generation and verification source commit is `eaf526ff58727eeb7e8abb8d35c2873a2c442f69`; the verification-source tree is `14495ecbd7005f6b5cbadb647c8279f1217ea8c4`, and verify-b SHA256 is `3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c`.

| Request | Application | arange86 B | Candidate B | Processed | First refusal |
| --- | --- | --- | --- | ---: | --- |
| post-3JT6pR | Tetragon | refused | refused | 16,777,217 | B149798 |
| post-7d0EC6 | Tetragon | refused | refused | 16,777,217 | B149798 |

Both candidate programs have 175,480 main instructions and a 63-instruction helper. Static frames are 416 and 24 bytes, rounded combined frame 448 bytes; the checker reports 408+0 stack depth. Both logs report the processing limit, 16,777,216. Object line 8487 maps B149798 to native P0xb64's `bpf_probe_read_user` expansion. B149801 reads the unspecified input, B149802 stores one byte, and B149804 returns to B149798 until the cursor reaches 176. `instruction-evidence.json` preserves the mapping and instruction fields.

Cohort counts: Tetragon 0/15 -> 0/15; Tracee 0/6 -> 0/6. Representatives 0/2 -> 0/2. The nineteen other requests were not generated. Earlier verdicts remain associated with their own bytecodes and commits.

The candidate did not land. The task worktree was saved and removed at 2026-12-05T23:50:20Z; its eleven commits ending at `eaf526ff58` remain in the repository object store and `/workspaces/kprog-raw/worktrees-saved/kprog-arange88-20261205T235020Z`. Raw generation, comparison, claims, object files, guest identities and compressed checker logs remain at `/workspaces/kprog-raw/arange88/`.

Next step: restore the saved stack in a new short-lived task worktree and capture the checker's state distribution once for this indexed candidate, using the arm64 rotating capture procedure. Measure the state split at the P0xb64 release loop before changing its representation. Compare any later regenerated representatives with these retained objects and load only changed unrecorded bytecode/context pairs once. The current blocker is the processing limit at B149798.
