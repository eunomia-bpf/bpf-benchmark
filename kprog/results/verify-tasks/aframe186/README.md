# aframe186: constant decoded register reads

aframe186: constant decoded register reads reduce frontend storage; saved, not landed.
450ae23444 — Reduce tag-update frontend temporary storage (restored cb46104d9c; 33 additions, 24 deletions).
5a7dcfdd95 — Avoid temporary storage for constant decoded register reads (51 additions, 21 deletions; production header and freeze-open row).
Predecessor promotion: exit 134/signal 6, peak 6,186,036 KiB, 2:23.47; last pass PromotePass on 4,543,877 instructions.
Focused comparison: 2,076 cases match at O0 and O2, including single dynamic evaluation, unsigned index conversion, result types and aliased output; allocations 4,985 -> 1,865, instructions 48,714 -> 34,071.
Reduced full module: allocations 580,642 -> 519,054; register-index locals 62,250 -> 14,236; unnamed temporaries 73,007 -> 66,220; entry pass instructions 4,543,877 -> 4,417,445.
Production post-5VMIVk frontend: signal 6, 76.1 s, worker peak 6,026,752 KiB; zero B. Reported IR-generation locus: generated source line 83351, verifier_range_shaping.h:182:8 (lane-factor output assignment).
Diagnostic g0 frontend: exit 0, 5,053,164 KiB, 56.03 s; state simplification: exit 0, 2,616,636 KiB, 39.66 s. Diagnostic input is not B.
Promotion: running; last pass Running pass: PromotePass on trusted_arm64_arm64_sim_xdp (4417445 instructions).
Counts before -> after (retained aframe171 snapshot): bcc 23/23 -> 23/23; cilium 27/28 -> 27/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 137/169 -> 137/169; all 260/349 -> 260/349. Indexed coverage 260/326 unchanged; no census ran.
Named cohort: 20 (Tracee 13, OTel 7); one production generation attempted; zero B comparisons, claims, loads, verdicts or landings.
Worktree saved and removed: /workspaces/kprog-raw/worktrees-saved/kprog-aframe186-20261206T115018Z/.
Background PIDs at receipt snapshot: 147335, 147423, 147424, 150406, 150407; expected finish about 11:55Z (estimate). Outputs: /workspaces/kprog-raw/aframe186/{measurement.rc,promotion.time,promotion.log,measurement-summary.json}.
Exact next step: run /workspaces/kprog-raw/aframe186/summarize.py after measurement.rc exists; record promotion exit, peak and last pass. Restore 450ae23444 and 5a7dcfdd95 in a fresh task worktree. If promotion is bounded, implement the BTF-preserving bounded frontend, compare the two prescribed retained refused B with bsame.py, then generate only the named requests still lacking acceptance, claim and load each changed B once, and land a named gain. If promotion still exceeds the bound, trace the remaining 66,220 tmp allocations and 14,236 write-register captures and reduce the largest source expansion before measuring again.
Blockers: production frontend address-space exhaustion; promotion measurement pending; BTF-preserving bounded frontend unresolved.

The candidate follows design.md: a faithful ISA interpreter specialized to the target program is checked through ordinary abstract interpretation. Constant decoded register numbers use the existing selection expressions directly; dynamic expressions retain captured indices. Every selection converts its register index to __u64 before comparisons and cell addressing. The register accessor result types are retained. The production load path is unchanged.
