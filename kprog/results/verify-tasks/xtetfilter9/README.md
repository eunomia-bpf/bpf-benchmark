# Tetragon counted-loop branch-ordering continuation

The fourteen named x86 Tetragon generic_kprobe_process_filter requests have 0/14 accepted and 14/14 refused before and after this step. These are task-cohort counts; application-wide counts remain with the census.

The resumed worktree contained three committed candidates:
- `d0bffe2721` Preserve counted-loop bounds and materialize equality values arithmetically.
- `8f6ea60a0a` Preserve decrement carry and expose its counted backedge.
- `f3e71934b2` Order counted-loop exits before continuing paths.

The final candidate uses branch likelihood hints to arrange existing exits before continuing paths. The native predicates and successors remain represented. Candidate production growth is 240 lines in kprog/verifier_shaping.py plus one freeze-opening record. Production lines landed: 0. Test-code lines landed: 0.

This session generated all fourteen requests at `f3e71934b2de3df78fb38719cfdb683fa9255777`. Fourteen comparisons against the earlier B at `8f6ea60a0a` returned different. All fourteen shared-index claims reused an indexed verdict from the predecessor's completed layout run. Fourteen final bsame comparisons against that most recent retained B returned same. This session performed zero actual loads; the shared key records one retained load. Every previous verdict remains attached to its own B.

B at `f3e71934b2` is refused at B28112 by the sequence-of-65,537-jumps limit. The retained log records 13,887,480 processed instructions, a 496-byte stack frame, max_states_per_insn 102, total_states 478712 and peak_states 62144. The ending instruction compares two execve_map value aliases. The earlier B at `8f6ea60a0a` keeps its refusal at B28098 with 13,683,032 processed instructions and a 496-byte stack frame.

The current-source semantic check passed 100,003 carry/successor cases and six rejected mutations. Its log is round-f3e71934b2/semantic-check.log. Verification-tool source commit: `42fcceacadeccb063f960d8a1beeaca6b036c403`; source.json records source and loader hashes.

The candidate produced no named-request acceptance gain and was saved through wt.sh drop at `/workspaces/kprog-raw/worktrees-saved/kprog-xtetfilter8-20261205T062322Z`. The task worktree was removed. No background jobs from this session remain.

Evidence: `/workspaces/kprog-raw/xtetfilter8/round-f3e71934b2/` contains generation, comparisons, index lookups, source metadata and semantic checks. The retained load is `/workspaces/kprog-raw/xtetfilter8/layout/verdicts-0/x86_kvm_corpus_20261201_164031_677736-post-13aOPX.log.gz`. verdicts.tsv binds every request to that indexed verdict.

Next step: resume the saved three-commit candidate in a new task worktree. Start at kprog/verifier_shaping.py:x86_countdown_branches, the native loop P0x1875..P0x1889 in `/workspaces/kprog-raw/xtetfilter8/native-loop-map.txt`, and B28110..B28112 in the retained layout log. Map that equality back to generated C and reduce loop-carried branch-state duplication while preserving register widths, carry, predicates and successors. Generate only these fourteen still-refused requests, compare against the layout B, and load each distinct changed B/context once. Branch likelihood alone has a recorded refusal.
