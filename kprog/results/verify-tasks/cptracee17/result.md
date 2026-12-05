# Result and exact next step

Tracee, x86 post-3EJcuD: accepted 0/1 before and 0/1 after. Production commits: none. Generations: zero. Loads: zero. The read-only index lookup retained the earlier refusal; no new verdict was claimed.

Cause identified in retained B: B125061 packs the captured request before B125062 tests its low word for zero. B125097..125098 reload the upper half of that packed cell; B125099 subtracts one without the nonzero refinement and can produce `0xffffffff`. The retained loop state has captured fp-400 in 1..4,095, packed fp-256's upper half in 0..4,095, and count fp-408 equal to `0xffffffff`. B127107 uses that count as the loop limit; B127453 is refused. The setup mapping is ELF instruction evidence; the differing intervals are recorded checker states. Full evidence and reproduction script are in this receipt.

Exact next step: preserve the native mask/nonzero-derived count at each use in x86_countdown_branches, across packed-state and register/tag materialization. Carry a proved masked-value identity through the LEA/count lowering while keeping the original zero-count edge and flags. Use the saved frame/context candidates f3bc92ad05, ecfd38c48c and 558638fe48 in the authorized single checkout. Generate post-3EJcuD, compare against cptracee14/gen-active with bsame.py, and use one claim/load/add cycle only for different unindexed B. Stop at a retained or busy claim. Land upon the named request gaining acceptance.

Procedure blocker: the highest-priority workspace rule and repository AGENTS.md prohibit another worktree; COMMON.md requires one for production changes and forbids production edits in the shared checkout. This session completed the measured-cause alternative without creating a checkout or editing production.

Raw evidence: /workspaces/kprog-raw/cptracee17/evidence.json. No background PID or expected finish time remains.
