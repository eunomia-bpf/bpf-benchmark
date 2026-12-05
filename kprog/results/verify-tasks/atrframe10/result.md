# atrframe10 result

Completed: the named B has an indexed refusal and its measured cause is recorded at B4471 / native P 0xf88. Tracee named cohort before 0 accepted / 1 refused; after 0 accepted / 1 refused. Zero new B, claims or loads. No production change landed. The atrframe9 worktree was saved and dropped.

Next step: examine the existing P-level source-value invariant for proc_info_map +280 before proposing another lowering change. Start with instruction-evidence.json, native-loop-disassembly.txt, source-map.json and refusal.txt in this receipt, then /workspaces/kprog-raw/atrframe10/copy-generated.txt and /workspaces/kprog-raw/atrframe9/context-final.json. The generating code is kprog/verifier_shaping.py:2836 at candidate 8b8645ad9e. Recover candidate patches from /workspaces/kprog-raw/worktrees-saved/kprog-atrframe9-20261205T184307Z/ in a fresh task worktree only if needed.

The missing evidence is a P-level guarantee that a zero byte is reached within the 88 remaining bytes, or another original bound that lowering failed to preserve. The native loop itself supplies bound 4095. Without such a guarantee the recorded semantic refusal remains the result. A later semantics-preserving change, if supported by that evidence, generates only this still-refused request, compares with its latest retained B and claims/loads a different B once. The indexed B is not loaded again.

Blocker to acceptance: the source read interval is not proven within its map object. No infrastructure blocker and no background job remains. Whole-application counts belong to the coordinator census.
