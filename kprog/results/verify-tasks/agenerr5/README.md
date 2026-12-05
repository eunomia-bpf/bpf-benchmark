# Tracee arm64 pairwise loop stages

Completed 2026-12-05T07:04:58.384192+00:00.

Named cohort: post-BYpc61, post-JKA8lH, post-xKDiTz. Tracee generation 3/3 -> 3/3; acceptance 0/3 -> 0/3. Application-wide counts remain with the coordinator census. Preflight found only retained refusals in the shared index for these requests.

Candidate ab14214928033927d6d30247ce49777f8f045aa1 extends arm64_counted_region_plan to the native first-byte stage and stride-two body. The generated region enters at 0xce4, retains both byte comparisons, the bound-62 exit, original early exits, counter increments and live NZCV, and uses 32 iterator positions. Recognition requires a unique conditional backedge and an increment on every route to it. The saved predecessor's scalar-copy boundary and frontend setting are included. Production difference against base 238080f73a: +46/-14 lines; dated freeze openings: +3; repository test additions: zero. This follows design.md's faithful ISA interpreter specialization.

Twelve focused structural checks passed: original stage instructions and exits remain, the first-stage bound branch is retained, and odd bounds, stride-one bodies and a different backedge shape decline recognition. The first generation attempt at 9388121353 stopped at an undeclared register-width expression. Its records remain under attempt1. Commit ab14214928 uses the existing width operation; final generation completed on the task worktree on CPUs 8-19 with three workers under 6 GiB each. Each final gen.json identifies ab14214928033927d6d30247ce49777f8f045aa1 at entry and completion.

All three final B compare different with their most recent retained B using executable identity comparison. The index granted exactly one first-load claim per B. All three were loaded once on Spark arm64 KVM, in batches of two and one, and their verdicts were added durably. Verification utilities: 42fcceacadeccb063f960d8a1beeaca6b036c403. Guest image, loader and transferred-member identities were checked and retained.

| Request | Refusing instruction | Processed instructions | Stack bytes |
|---|---:|---:|---:|
| post-BYpc61 | B5275 | 533175 | 368+0 |
| post-JKA8lH | B5275 | 533175 | 368+0 |
| post-xKDiTz | B8531 | 600344 | 392+0 |

Each new B is refused for the same recorded interval condition: a one-byte load from R1 + 2 with R1 a file_write_path map-value pointer (value size 64, variable offset 0..62), yielding a possible effective offset 64. The checker reports `R1 max value is outside of the allowed memory range`. instruction-evidence.json retains the refusing instruction and adjacent state. The native region's bound-62 exit precedes this stage, so the next investigation is preservation of that interval refinement in the emitted region. Earlier verdicts remain associated with their earlier B and source revisions.

The candidate was saved with worktree drop; production was not landed because named acceptance stayed 0/3. Candidate commits and patch are retained in evidence.tar.gz and /workspaces/kprog-raw/agenerr5. The save location is /workspaces/kprog-raw/worktrees-saved/kprog-agenerr5-20261205T070400Z. All generation and load jobs completed. The transfer server stopped and compiler scratch was removed.
