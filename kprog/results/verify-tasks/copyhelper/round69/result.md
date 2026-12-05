# Callback-aware spill interval generation

Restored the saved round68 callback-aware spill interval candidate in task worktree /var/tmp/kprog-worktrees/kprog-copyhelper69 at master base d48a95b158. Production candidate d8101a38936dfa24da4a854062e86186c94bd11e (Preserve source-guarded spill intervals across callback writes) is committed in that worktree and remains unlanded. Production Python changes are +882/-7; current freeze evidence adds two rows. The recovery patch is /workspaces/kprog-raw/copyhelper69/candidate.patch.

The implementation follows design.md's sentence about a once-verified, faithful ISA interpreter specialized to the target program. It transfers source-guarded full-width spill intervals through modeled callback writes and emits the three source-bounded comparison operands. Native P and the standard checker retain their implementations.

Eight saved source checks pass: source guard, overlapping store, partial overlapping store, disjoint store, unresolved callback, mutable context-root overwrite, changed generated C, and unknown callback effects. The source guard yields mask 4095 at P4762 from upper bound 4094; the generated-C check finds three masked comparisons. checks.json and unknown-effects.json retain the measured checks. Drivers here reference the retained snapshots under copyhelper66 and native inputs under copyhelper62. Python compilation and git diff whitespace checks pass.

Only post-fg2gAp and post-vGBOlO are in requests.tsv. Generation uses this worktree's gen.py, one worker on CPUs 8-19, with 6 GB virtual memory applied only to the generation subprocess. Generation began successfully after compiler-environment restoration. At 2026-12-05 17:23:20 UTC it was still running with no completed gen.json. The source-check process finished with checks_exit=0. No comparison, claim or load has started in this session.

Generation shell PID 29666; active process tree:
- 29666       1 Ss         03:41 bash
- 29670   29666 Sl         03:41 python3
- 29706   29670 S          03:40 python3
- 33135   29706 R          00:41 clang

Estimated finish: 2026-12-05 17:43 UTC, an estimate from the active generation, not a completion observation. Persistent raw output is /workspaces/kprog-raw/copyhelper69/gen-x86/; generation driver/log/PID are generate.sh, generation.log and generation.pid in that raw directory. Compiler intermediates are under /var/tmp/kprog-tmp/copyhelper69/. The worktree must remain while this generation reads it. Its three-hour TTL began near this session's restore.

Both requests retain B generated at 623444934f81fd2b310be130a1d2bbe54a08143c, refused at B568094 after 1,351,483 processed instructions, frame 512 B. Retained cohort counts before -> after: copy/fill 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8; x86 Tetragon 0/2 -> 0/2; arm64 Tracee 26/31 -> 26/31; arm64 Tetragon 0/2 -> 0/2. These are inherited cohort counts; this session ran no global census.

Exact next step: once generation has exited, inspect each gen.json and generation log. For completed B, run python3 /workspaces/kprog-raw/copyhelper69/load_ready.py in the Workspace outside any generation memory limit. The prepared driver creates actual inner shapes, compares each request against copyhelper62/gen-x86 using bsame.py, stops a same result, constructs context with the packaged verify-b hash, and stops on retained claim exit 0 or reservation exit 3. Only claim exit 1 runs a first load using this worktree's run_guest.sh in a fresh directory, then adds each accepted/refused result to vindex. The driver records the shared source HEAD actually used by verify_guest.py in verify-source.txt. When a shared key was reserved for the other named request, use vindex lookup after the first result is added and retain it without a second load.

Summarize new logs with coordinator/tools/vlog.py. If the requests gain, land d8101a3893 with wt.sh land copyhelper69 and commit the final verdict receipt. Otherwise continue from the first recorded instruction with x86_stack_reload_bounds in kprog/verifier_shaping.py and its call in kprog/x86/micro-prog/generate_micro_sim_proofs.py. If generation reports an error, start with that request's generation.log. Preserve all existing verdicts. Current dependency is unfinished generation; no new refusal has been measured. No timing or paper work ran.
