Candidate bd1d13ede3 — Record REP stack-cell representation and open writeback repair (22 record lines).
Candidate c84f378ca9 — Preserve entry-relative stack cells during REP writeback (7 production additions / 3 deletions).
Candidate 7a24a1849e — Cover REP STOS stack-cell progression and zero counts (27 test additions / 1 deletion).
Candidate commits are saved, not landed; patches are in candidate.patch and /workspaces/kprog-raw/worktrees-saved/kprog-formal259-20261207T014240Z/.
REP MOVS full-frame oracle: PASS, 665600 cases including 332800 overlap/alias cases.
REP STOS stack-cell/memory regression: PASS, 650 cases, including count zero.
Specialization: PASS, 566 cases. REP reference: PASS, 1360 CPU cases, 80 restart faults, 2150 full-state transitions.
Representation readers and writers are recorded with file and line in representation.md.
Cohort: 253 canonical retained-accepted x86 requests scanned; 141 native objects contain REP, 5 linked entry programs contain REP. Ten additional retained x86 aliases contain no linked REP.
Five candidate B generated from 7a24a1849e; bsame reports different for all five.
Four distinct B/context keys claimed and loaded once; all four actual loads indexed. UL37I6 shared IJen2h's reserved key and reused its subsequent acceptance without a load.
Candidate OTel: 1/1 accepted (xJn0TD). Candidate Tracee: 3/4 accepted (BmIydG, IJen2h, UL37I6); l8qdMM refused.
Retained accepted counts in the cohort, before -> after: OTel 1 -> 1; Tracee 4 -> 4. Each earlier B retains its acceptance and generating source identity.
Formal proof inventory, modules/theorems, before -> after: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. Scoped O1/O2/O4: 4/1/1 -> 4/1/1. Lean sources unchanged.
Landing condition unmet: candidate B for x86_kvm_corpus_20261201_143829_608812-post-l8qdMM refused at B3891: R1 type=scalar expected=map_ptr (5849 processed, 272-byte stack).
The other first loads: xJn0TD accepted (16593 processed, 272-byte stack), BmIydG accepted (25325, 336), IJen2h accepted (51376, 384).
Verification launcher identity: kprog/verify at 4ad0f79cfe26daa9c607c1fd33357f6a0adb3b3f; generated source at 7a24a1849e0029009383a0443044fbdbb9d9e2a5. verification-identity.json records both.
Exact next step: restore the three saved candidate commits in a fresh task worktree; inspect the l8qdMM generated B3891 map-argument provenance against its retained accepted B and recorded source; make only the REP-related correction justified by that evidence. Keep all recorded B verdicts. Compare a changed l8qdMM B with bsame and claim it before one first load. Land only when the task's acceptance condition holds, then launch the requested background make check.
make check was not started because the prerequisite landing condition failed.
All jobs finished; no background PIDs remain. Task worktree saved and dropped at 2026-12-07T01:42:40Z.
Raw evidence: /workspaces/kprog-raw/formal259/.
