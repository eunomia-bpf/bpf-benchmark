# Arm64 unsigned slice intervals

| Application | Cohort requests | Accepted before | Accepted after |
| --- | ---: | ---: | ---: |
| Tetragon | 31 | 0 | 0 |
| Tracee | 13 | 2 | 2 |

The candidate extends Pass 2 from full-word high-bit slices to masked unsigned slices, preserving the original CMP flags. It follows design.md compilation pipeline step 2. Both post-DVhNxO and post-DtnFwf move past their earlier range refusals and remain refused at the analysis instruction limit, 16,777,217 processed instructions. Their final stack depths are 320 and 312 bytes. No production change landed because no named request gained acceptance.

The first candidate excluded X-register UBFX and post-DVhNxO first stopped at P 0x1d94, B33954. The second candidate restores that low-word form and reaches B34273. Both verdicts remain recorded. post-DtnFwf reaches B21858; its second candidate B compares same and retains its first candidate verdict. Three different B received one load each, and all three observations are durably indexed. Both original cohort acceptances are retained.

Halfword and full-word value, flags, branch and register-preservation checks each passed 231,072 cases. Matcher checks cover W and X slices, alternate entries, and slices reaching above bit 31. Candidate production delta is +13/-11 lines across two existing files. The final candidate is saved in candidate.patch and in the dropped worktree commits; source.json and records-v2.json identify its exact source and B.

Generation ran twice for the two targets. The first request table also generated post-1mwUXy because an input row was treated as a header; that extra B received no load and contributes no verdict or count. The first guest driver encountered an empty transfer archive before any second-batch load. Its completed observations were preserved; the task guest was stopped and a replacement loaded only the newly reserved B. The second batch uses a -v2 output-key suffix while its indexed context retains the original request identity. All generation and load processes are finished, both task guests are stopped, and every claim has a durable verdict.

programs.tsv carries the inherited per-program instruction evidence. The 14 copy-tail requests retain an unresolved base-offset/remaining-length relation. The 16 widened W-index requests retain the frame handoff, the seven pointer-subtraction requests remain open, and the other two Tracee range requests retain their prior refusals. No new P-side semantic cause was established.
