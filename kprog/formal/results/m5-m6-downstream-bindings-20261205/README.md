# formal112 result

All eight named modules pass focused Lean checks (8/8), lean -j1 under taskset -c 16-19 and an 8 GiB limit. Eight proof commits are pushed on master; proof delta +29/-29. Production changes 0, added admissions 0, new declarations 0, generated B 0, checker loads 0, timing runs 0.

MOV call and read statements use the actual executed step counts. UADDLV preservation references the current exported temporary identifiers. The Cilium next-tag, immediate and register-read proofs bind the current exported temporaries. The cell initializer selection binds the actual current source parts. Semantics and imported boundaries are preserved.

Application-named proof inventory (modules/declarations), before -> after:
Cilium: 568/4727 -> 568/4727
BCC: 0/0 -> 0/0
Katran: 0/0 -> 0/0
OTel: 0/0 -> 0/0
Tetragon: 0/0 -> 0/0
Tracee: 0/0 -> 0/0
These are proof inventory counts; application acceptance counts were not changed by this proof-only task.

O1/O2/O4 retained scoped witnesses: 4/1/1 -> 4/1/1; six witness source hashes match. New complete obligations: 0/0/0. M5 remains open. M6: 662/662 retired paths absent, 1240/1240 frozen hashes match, 140 canonical headers retained; additional removals 0. Existing pushed cleanup-log.md:393 entries apply.

Commits:
6963fe7d297ade7763d40f6ed12069e79df97087 Follow current MOVZ wide-immediate call steps
12e0ee0c2649039de606fa621d12579f6992c88b Follow current MOVK zero-register call steps
7ccbb7f6c292d1b5381a454692eb0b9ac188b7ec Retain UADDLV inputs across current exported temporaries
6b255ff11fa56a8e744be0d502fcea6c9fa0d701 Follow current MOVK read and composition steps
3824de1d182e4ff2e1e4a4f4939601af78e7b296 Bind the next source tag to its exported temporary
dee5bc014be55e2e51d30c610e519873b989bc16 Bind the immediate selector to its exported temporary
44b0d992724821296a1f1e4f871cd9c7df042c09 Bind the next register read to its current exported steps
8489563d474198add915d7545eaf4029622e13cf Select the current exported register cell initializers

Background package driver PID 725948; started 2026-12-05T10:16:19Z; estimated finish 2026-12-05T11:16:19+00:00. It runs lake build then make check with LEAN_NUM_THREADS=2 under taskset -c 16-19. Logs: /workspaces/kprog-raw/formal112/full-close.log and /workspaces/kprog-raw/formal112/check-close.log. Completion files: full-close.rc, check-close.rc and build-end.txt. Source snapshot: /workspaces/kprog-raw/formal112/check-source.txt; per-module checked hashes are in verified-sources.json.
Current package statuses: {'full-close': 1, 'check-close': 2}.

Exact next step: read full-close.rc and check-close.rc when present and extract the first error contexts from their logs. Start with the failing module named there and the current checked modules Arm64MovKeepRead.lean, Arm64MovImmediateWide.lean, Arm64MovKeepZr.lean, Arm64UaddlvPath.lean, Arm64CiliumCallerConfigNextTag.lean, Arm64CiliumCallerConfigNextImmediate.lean, Arm64CiliumCallerConfigNextRead.lean and Arm64CiliumCallerTables.lean. If both exits are 0, record whole-package acceptance and recount the remaining complete O1/O2/O4 migration obligations. Preserve all shared dirty paths and retained verdicts.

No independent infrastructure blocker. Whole-package acceptance and M5 closure remain pending.

Observed package diagnostics:
error: KProgFormal/ClightRefinement/Arm64MovImmediateZr.lean:81:16: Application type mismatch: The argument
error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigNextSequence.lean:98:18: Type mismatch: After simplification, term
error: KProgFormal/ClightRefinement/Arm64MovKeepOrdinary.lean:122:33: Application type mismatch: The argument
error: KProgFormal/ClightRefinement/Arm64CiliumCallerTableWrites.lean:39:17: Tactic `rfl` failed: The left-hand side
error: KProgFormal/ClightRefinement/Arm64CiliumCallerTableWrites.lean:41:43: Type mismatch
error: KProgFormal/ClightRefinement/Arm64CiliumCallerTableWrites.lean:40:8: Not a definitional equality: the left-hand side
error: KProgFormal/ClightRefinement/Arm64CiliumCallerTableWrites.lean:198:8: Tactic `rewrite` failed: Did not find an occurrence of the pattern
error: KProgFormal/ClightRefinement/Arm64CiliumCallerTableWrites.lean:205:8: Tactic `rewrite` failed: Did not find an occurrence of the pattern
error: KProgFormal/ClightRefinement/Arm64CiliumCallerTableWrites.lean:210:8: Tactic `rewrite` failed: Did not find an occurrence of the pattern
error: KProgFormal/ClightRefinement/Arm64CiliumCallerTableWrites.lean:285:4: 'change' tactic failed, pattern
error: build failed
