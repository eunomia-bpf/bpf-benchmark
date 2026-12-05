# Next step

Start with handoff.json, records-v2.json and instruction-evidence-v2.json.

Create the continuation worktree and restore the two patches in /workspaces/kprog-raw/worktrees-saved/kprog-ajump8-20261205T155116Z/. Refresh the freeze-opening rows. The prior source-bound copy candidate remains in /workspaces/kprog-raw/worktrees-saved/kprog-ajump7-20261205T143231Z/uncommitted.patch: its source-state argument and append_bounded_copy changes were excluded from this fill-only candidate and are relevant to the newly reached post-djjiwy helper address interval.

For post-djjiwy, begin at B14327 (dest->byte[cursor] = value;): the map-value variable upper bound is 0x80003ffe after adding a cursor bounded by 0x7fffffff. Inspect kprog/verifier_shaping.py append_bounded_copy and the source-state call in kprog/arm64/micro-prog/generate_micro_sim_proofs.py against the saved ajump7 candidate.

For post-zxoS6w, begin at B4749, the generated ARM64_SIM_L_NONSTACK_BOUNDED_MEMSET(4095) call (generated source line 11013). Inspect kprog/verifier_range_shaping.h and its selection in kprog/verifier_shaping.py with the retained per-instruction log to reduce remaining count/width distinctions while preserving filled bytes and exits.

Generate only the two still-refused requests from /workspaces/kprog-raw/ajump2/requests.tsv. Compare against the candidate objects under /workspaces/kprog-raw/ajump8/gen-affine/, preserve identical verdicts, and follow vindex claim/add for changed objects. Generation takes the 6 GB process limit; guest loads do not. Land a named-request gain and record its source commit.

No background jobs remain. Tracee named cohort: accepted 0/2 -> 0/2; refused 2/2 -> 2/2. Neither candidate was landed.
