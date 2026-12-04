# formal83 result

9e1b847887f0f2cf17ccba8797d4986efc074ef0 Bind caller writer guards to current exported temporaries and table stores
fdbea149dbb849851ebc6ea0c2b1e24e9110e934 Bind PUSH stack setup to current exported register temporaries
1c6bf082e1dd53c192499c2bec7837d745c07413 Bind PUSH storage proof to current exported temporaries
e6bcb458f5b4c8c72ca0021887e5d3fe9fb0ce97 Bind PUSH metadata flags to current exported stage temporaries
f219551d826fdeb9c0de8810d7cfa8402d83692a Mark Arm64MulOperands proof environments noncomputable
40aa66809475501487c6a567687b73963b070387 Mark Arm64AddRegisterPrefix proof environments noncomputable
82c2e5ee739315b4d5be196da065fd43e3373257 Migrate Arm64AddImmediatePointer proof to current exported source
05b1fc5a9586627bf47e74b3778809a82e8d87f2 Migrate Arm64CiliumCallerConfigNextRead proof to current exported source
8665d08e877dd321ebfd7844cd5903be4e47bf9b Migrate X86ProducerPushCacheAddress proof to current exported source
84a00fcfa931f3bf904ea0b955b572fa634fa33f Bind next immediate selector proof to current exported call temporary
9eebf08e58ba5eb32491504652a4d6937180cc49 Mark Arm64MulPrefix proof environments noncomputable
77a2005b6ea0d95361686fe34c66939c28e8a449 Mark Arm64MulProduct proof environments noncomputable

Production source delta: 0. Twelve proof modules committed and pushed. Theorem/lemma declarations: 74 -> 74; added or removed declarations 0. No admission was added. Focused checks and full-build events establish current-source compilation of the twelve changed modules; verified-sources.json records hashes.

Application-named proof modules/declarations before -> after:
Cilium: 568/4717 -> 568/4717.
BCC: 0/0 -> 0/0.
Katran: 0/0 -> 0/0.
OTel: 0/0 -> 0/0.
Tetragon: 0/0 -> 0/0.
Tracee: 0/0 -> 0/0.
These are proof inventory counts. No per-program checker load or timing run was performed.

O1/O2/O4 scoped witnesses: 4/1/1 -> 4/1/1; all six current source hashes match. New complete obligations: 0/0/0. Whole-package closure remains open.
M6 audit: 662 retired paths remain absent; 1240 frozen hashes match; 140 canonical C headers remain; additional removals 0. Existing retirement entries remain the cleanup record.

Full lake build exited 1 after 159.09 s, peak PSS 4911838 KiB. make check exited 2 after 90.8 s, peak PSS 2796711 KiB. Both used CPUs 16-19, two Lean threads, with the 8 GiB limit retained. Some refusing modules in these earlier logs received the later passing focused fixes listed in checks.json. Whole-package lake build and make check are not claimed passed.

Exact next step: split Arm64CompareDispatch.after_width into independent named gate lemmas with explicit intermediate states and environments. Start from KProgFormal/ClightRefinement/Arm64CompareDispatch.lean and compare-draft.patch. The six-segment candidate completes tactic simulation of five 18-step prefixes, then times out in the last 18 steps at 2000000 heartbeats. The environment probe at /workspaces/kprog-raw/formal83/compare-env.lean also exits 1 at 3000000 heartbeats after 160.97 s, peak PSS 1985967 KiB. Neither candidate is a kernel-closed declaration. The failing candidate is retained; the shared CMP source equals its committed version.

Then prove X86ProducerPushRspSource.stackTail effects, compose X86ProducerPushExitSource/X86ProducerPushExit/X86ProducerPushReturn and deallocation. The real continuation starts with Kseq stackTail, so the old loop-only exit decomposition cannot apply. PUSH stack setup, metadata flag bindings, storage bindings and cache address now compile.
Migrate X86ProducerPushMetadataClearSource to the current shared-tagword command structure; its old nine-command decomposition fails. Migrate Arm64CiliumCallerTables away from retired statement names (first recorded missing name: s_trusted_arm64_arm64_sim_xdp_9407). These four modules remain observed blockers. Run the complete lake build and make check after those fixes and continue through newly exposed failures.

No background job remains. All task checks have terminal receipts. Raw logs remain under /workspaces/kprog-raw/formal83/. The result directory includes compressed logs, source hashes, obligation and application recounts, M6 audit and the CMP draft.

Snapshot UTC: 2026-12-04T10:31:55.092044+00:00
