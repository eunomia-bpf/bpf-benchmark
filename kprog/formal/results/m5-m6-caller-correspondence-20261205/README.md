# formal114 result

Seven changed proof modules pass focused Lean checks (7/7), lean -j1 under taskset -c 16-19. Seven proof commits are pushed on master; proof delta +18/-18. Production changes 0, added admissions 0, new declarations 0, generated B 0, checker loads 0, timing runs 0.

Next-config correspondence and label composition name exported source statement 1530. MOVK native/context correspondence uses 204 steps; linked scalar reading uses 74 and the composed branch uses 176. Caller exit uses exported table-write temporary identifiers 13548 and 13547. Initializers are extracted from exported source fragment 9494, which contains the first word table row. Semantics and imported boundaries are preserved.

Application-named proof inventory (modules/declarations), before -> after:
Cilium: 568/4727 -> 568/4727
BCC: 0/0 -> 0/0
Katran: 0/0 -> 0/0
OTel: 0/0 -> 0/0
Tetragon: 0/0 -> 0/0
Tracee: 0/0 -> 0/0
Application acceptance counts were unchanged by this proof-only task.

O1/O2/O4 retained scoped witnesses: 4/1/1 -> 4/1/1; all six witness source hashes match. New complete obligations: 0/0/0. M5 remains open. M6: 662/662 retired paths absent, 1240/1240 frozen hashes match, 140 canonical headers retained; additional removals 0. Existing pushed cleanup-log.md:393 entries apply.

Commits:
d74c511aaee5dff54db47162f425f4e28068ac53 Bind Cilium next-config correspondence to the current exported source sequence
168268692f1413cac6223652ef050b776e52e9bd Follow the checked MOVK execution length in native correspondence
ac5b2bcc66ad8e6ebb6ad5c67536925f997e959b Compose caller exit with the current exported table-write temporaries
00734f36714a5553a0ffe812a9a06d17aa311157 Follow the checked MOVK execution length through caller continuations
56fc4dd08c3bd330682d6dabe5daa33bde7ab3b9 Compose linked MOVK with current reader and writer execution lengths
aaf2ca4df67896f607e4b0abcfafcda5f1d132d9 Bind the next-config label to the current exported loop body
1d7a09a2a63dd2f9b8453afa5c594ad9c6107bcf Extract caller table initializers from the current exported source fragment

First package run: lake build exit 1; make check exit 2. Its downstream diagnostics led to the final four proof commits. full-close.log and check-close.log are retained separately. Initializer attempt1 selected fragment 9492 and reported the absent first row; attempts2/3 selected 9494 and exited 134 with a thread-creation error under the inherited 8 GiB virtual-memory wrapper; attempt4 exited 127 because /usr/bin/time was absent and did not run Lean. The successful focused initializer check used one Lean worker with the package memory policy. All attempts have retained logs and exit files.

Latest package driver PID 751176; started 2026-12-05T10:46:14Z; estimated finish 2026-12-05T11:46:14+00:00. It runs lake build then make check with LEAN_NUM_THREADS=2 under taskset -c 16-19.
Logs: /workspaces/kprog-raw/formal114/full-next.log and /workspaces/kprog-raw/formal114/check-next.log. Completion files: full-next.rc, check-next.rc and next-end.txt. Source snapshot: next-source.txt. Checked module source hashes: verified-sources.json in this receipt.

Exact next step: read those completion files and the first error context in the matching log; migrate any newly exposed downstream proof from its current exported dependency, focused-check and commit each passing module. If both package commands pass, record completed statuses and audit remaining M5 obligation scope against the original migration goal before claiming closure. Preserve the scoped O1/O2/O4 inventory and M6 audit.

Latest package statuses at receipt: {"full-next": "running or pending", "check-next": "running or pending"}.
Observed downstream diagnostics:
error: KProgFormal/ClightRefinement/Arm64MovKeepLinkedCall.lean:48:2: Type mismatch
error: KProgFormal/ClightRefinement/Arm64MovKeepLinkedCall.lean:67:2: Type mismatch
error: KProgFormal/ClightRefinement/Arm64MovKeepLinkedCall.lean:100:2: Type mismatch
error: KProgFormal/ClightRefinement/Arm64MovKeepLinkedCall.lean:125:2: Type mismatch
error: KProgFormal/ClightRefinement/Arm64MovKeepLinkedCall.lean:150:2: Type mismatch
error: KProgFormal/ClightRefinement/Arm64MovKeepLinkedCall.lean:177:2: Type mismatch
error: KProgFormal/ClightRefinement/Arm64ProgramEntryWarmRead.lean:23:2: Type mismatch: After simplification, term
error: KProgFormal/ClightRefinement/Arm64CiliumCallerDefaults.lean:57:69: Type mismatch
Start next from KProgFormal/ClightRefinement/Arm64MovKeepLinkedCall.lean:48:2, then KProgFormal/ClightRefinement/Arm64MovKeepLinkedCall.lean:67:2, KProgFormal/ClightRefinement/Arm64MovKeepLinkedCall.lean:100:2, KProgFormal/ClightRefinement/Arm64MovKeepLinkedCall.lean:125:2, KProgFormal/ClightRefinement/Arm64MovKeepLinkedCall.lean:150:2, KProgFormal/ClightRefinement/Arm64MovKeepLinkedCall.lean:177:2, KProgFormal/ClightRefinement/Arm64ProgramEntryWarmRead.lean:23:2, KProgFormal/ClightRefinement/Arm64CiliumCallerDefaults.lean:57:69, KProgFormal/ClightRefinement/Arm64CiliumCallerDefaults.lean:57:8.
