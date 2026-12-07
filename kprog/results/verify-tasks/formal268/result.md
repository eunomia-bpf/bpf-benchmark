Recorded the completed formal267 make check: exit 2 at 7f82f2fbfac6b81592c380bdb5abf12767053a45, which contains 32ce72cb86.
Run: 2026-12-07T12:25:40.043117Z to 12:27:07.886240Z; completed stage PID 1527410.
First failure: kprog/x86/x86_sim_inline.h:512:5488, X86_SIM_L_FAMILIES(X86_SIM_INLINE_FAMILY): syntax error after '(' and before '{'; ill-formed expression.
Failed export: KProgFormal/Clight/X86ContextSkb.lean, from build/x86_context_skb.bpf.c; rule kprog/formal/Makefile:405; check-build.log:271.
This is a Clight parser failure during lake build; no Lean obligation was reached for this export.
The two source-tag additions are inside the __bpf__/__BPF__ branch; the recorded failing export command has no BPF-target define. No tag-related model extension was identified.
Raw evidence: /workspaces/kprog-raw/formal267/check-build.log; compressed copy and completed status retained in kprog/results/verify-tasks/formal268/.
Inventory before -> after: Cilium proof modules/theorems 571/4798 -> 571/4798; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1. Retained accepted cohort: OTel 1/1 -> 1/1; Tracee 4/4 -> 4/4.
Compared 571 application proof source hashes and six scoped witness hashes against formal267: 0 and 0 differences.
Production changes: 0. Proof changes: 0. New bytecode generations and loads: 0. New make check runs: 0.
Exact next step: Inspect the X86_SIM_L_FAMILIES expansion reported at x86_sim_inline.h:512:5488 in the X86ContextSkb Clight export. If a formal C adapter is needed, preserve production semantics and every theorem name, build that export and its dependents with at most two Lean jobs on CPUs 16-19, commit the proof-only group, and launch one new make check. Keep the landed MAP_VALUE/RODATA macro unchanged.
Running jobs: none. Blocker to full check success: the named Clight parser failure. Assigned first-failure recording step is complete.
