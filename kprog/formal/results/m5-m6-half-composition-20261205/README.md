# formal111 result

All eight named failing modules and six dependent proof modules pass focused Lean checks (14/14), lean -j1 under taskset -c 16-19 with an 8 GiB limit. All proof commits were pushed on master. Production-code changes 0; added admissions 0; generated B 0; checker loads 0; timing runs 0.

The MOV call counts follow the current executed steps. CNT and UADDLV frame statements use the current exported temporaries. The halfword read starts at HalfPre.start; runtime source classification is proved inside DataSelect. The halfword writer follows the actual outer write continuation after the zero-fault conditional. The read and result-tag stages preserve the fault value, which supplies the actual post-writeback guard. HalfWrite.start_source binds the complete composed entry to the exported statement. No semantic boundary was changed.

Application-named proof inventory (modules/declarations), before -> after: Cilium 568/4725 -> 568/4727; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. These are inventory counts, not whole-application refinement closure counts.

O1/O2/O4 retained scoped witnesses 4/1/1 -> 4/1/1. All six witness hashes match; new complete obligations 0/0/0. M5 closure remains open. M6: 662/662 retired paths absent, 1240/1240 frozen hashes match, 140 canonical C headers retained; additional removals 0. Existing pushed kprog/docs/cleanup-log.md:393 retirement entries apply.

The focused diff changes 14 proof files, +134/-105 lines. Two frame/source-binding theorems were added; existing statements now follow the exported source order and actual control conditions. Full lake build exited 1 and make check exited 2; eight downstream modules remain to migrate.

Commits:
c1d003cae192526102c4818f0f5e24bf1309d17b Count the current MOVK zero-register call steps
dd434a008277ffd04cb1f07a664b2007ccf50dff Count the current MOVZ native correspondence steps
bfafb96b0e4b81749b60fac265d4ae69b551d15e Bind CNT path frames to the exported temporaries
b606efc692b56c3809d7cfc0bda9c6283c3c4335 Derive source classification inside the actual read dispatch
42bd949b35188e26a0953a34d237d8ab427f2ceb Compose the read dispatch from its tag premise
2bced32b32d7c893abbe76cd709b8a6bac5c4d9e Compose the exported halfword read in source order
53820e11e38bd74e21ec2255cf192fcda429b909 Bind the ADD branch to its current exported source
e85cb7a10e8ee1a32c0b768a842753adc7aadfe0 Bind writer guard steps to the current exported temporaries
8a3d56a786e51dbe77313f46d614894056a8cc5f Bind UADDLV vector writes to current exported temporaries
540e3cfb8b79a29da5189ee9ac470032c15d401a Follow the exported halfword writer continuation
6af2acb99a02a32320c4f8af8d993c04bc4a309e Bind the complete exported halfword write tail
ce8b597c31a49caced64fce504e2b01e0bc53112 Preserve the fault value through the exported result tag loop
791b801595d8d9cd99f217d28234d892b7d24746 Preserve the fault value through the exported halfword read
021d64b45a4115c8f53b2442e2289922cfd26dd5 Thread the outer write continuation through result tagging
48b34cb438ec3e925020a9704d275855ed182444 Compose the halfword pair through its outer write continuation
3097f2daec38c659db7bb58a67336ed49f02e556 Compose the exported halfword load and outer scalar write

Background package driver PID 712021, started 2026-12-05T10:00:33Z, estimated finish 2026-12-05T11:00:33+00:00. Source snapshot: /workspaces/kprog-raw/formal111/check-source.txt. It runs lake build then make check with LEAN_NUM_THREADS=2 under taskset -c 16-19. Logs: /workspaces/kprog-raw/formal111/full-close.log and check-close.log. Completion files: full-close.rc, check-close.rc, build-end.txt. Observed status at handoff: {'full-close': '1', 'check-close': '2'}. The estimate is for handoff; completion files carry the actual result.

Exact next step: read the completed package diagnostics, then migrate Arm64MovImmediateWide.lean, Arm64MovKeepRead.lean, Arm64MovKeepZr.lean, Arm64UaddlvPath.lean, Arm64CiliumCallerConfigNextTag.lean, Arm64CiliumCallerConfigNextImmediate.lean, Arm64CiliumCallerConfigNextRead.lean and Arm64CiliumCallerTables.lean in dependency order. Start from the first-error contexts retained in next-diagnostics.json and the current checked Arm64MovImmediateNative.lean, Arm64MovKeepCall.lean, Arm64CntPath.lean and Arm64UaddlvVectorWrite.lean. The current build has exposed old step-count and temporary references in those downstream modules. Inspect any later build errors before continuing. Preserve all recorded verdicts and unrelated shared-tree edits, including the existing packaging.json edit.

Current downstream diagnostics:
error: KProgFormal/ClightRefinement/Arm64MovImmediateWide.lean:158:16: Application type mismatch: The argument
error: KProgFormal/ClightRefinement/Arm64MovKeepRead.lean:26:2: Type mismatch
error: KProgFormal/ClightRefinement/Arm64MovKeepRead.lean:45:2: Type mismatch
error: KProgFormal/ClightRefinement/Arm64MovKeepZr.lean:80:16: Application type mismatch: The argument
error: KProgFormal/ClightRefinement/Arm64UaddlvPath.lean:26:4: Application type mismatch: The argument
error: KProgFormal/ClightRefinement/Arm64UaddlvPath.lean:36:4: Tactic `rewrite` failed: Did not find an occurrence of the pattern
error: KProgFormal/ClightRefinement/Arm64UaddlvPath.lean:126:46: Application type mismatch: The argument
error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigNextTag.lean:33:99: Application type mismatch: The argument
error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigNextImmediate.lean:36:48: Application type mismatch: The argument
error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigNextImmediate.lean:117:66: Tactic `rfl` failed: The left-hand side
error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigNextImmediate.lean:117:66: Tactic `rfl` failed: The left-hand side
error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigNextRead.lean:33:77: Application type mismatch: The argument
error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigNextRead.lean:86:2: Type mismatch: After simplification, term
error: KProgFormal/ClightRefinement/Arm64CiliumCallerTables.lean:40:4: original cell-address initializer absent
error: KProgFormal/ClightRefinement/Arm64CiliumCallerTables.lean:44:4: original cell-address initializer absent
error: KProgFormal/ClightRefinement/Arm64CiliumCallerTables.lean:56:17: Tactic `rfl` failed: The left-hand side
error: KProgFormal/ClightRefinement/Arm64CiliumCallerTables.lean:56:17: Tactic `rfl` failed: The left-hand side
error: build failed

No independent infrastructure blocker. M5 and whole-package closure remain open; M6 audit is complete.

Package checks finished at 2026-12-05T10:01:37Z. No package-check process remains running. Full lake build exit 1; make check exit 2.
