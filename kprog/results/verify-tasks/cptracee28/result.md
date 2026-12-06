cptracee28 complete: writer inventory and existing-contract gap recorded; no production change.
Tracee post-3EJcuD named acceptance: 0/1 before -> 0/1 after. No whole-application census.
Eight mutation sites reviewed. User-space populateProcInfoMap (vendor/repos/tracee/pkg/policy/ebpf.go:643-684) initializes no interpreter/pathname field before Update at line 680; NUL termination of map-value bytes 280..343 is unproved.
Existing normalize/declarations represent map shape and globals, with no map-content premise. No 64-byte lowering bound was introduced.
Retained B 579e48c3a1 (generation end/verifier 690735d7f1): refused B64313, processed 3,482,258, stack 472+16; read-only index lookup finds one load. Earlier B 13a7e84ca3 keeps its B59943 refusal.
Generations 0; comparisons 0; loads 0; production commits 0. No worktree or jobs/PIDs.
Receipt: kprog/results/verify-tasks/cptracee28/README.md; writers.tsv, evidence.json, source-excerpts.txt, lexical matches, lookup.json, vlog.txt, counts.tsv.
Exact next step: record the retained source-contract refusal with this writer/format evidence and assign the next unresolved request.
Blockers: none for the completed source-decision branch; the named request remains refused because the 64-byte premise is unproved.
