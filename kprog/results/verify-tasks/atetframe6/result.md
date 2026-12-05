# atetframe6 result

Completed the frame-cause alternative. Tetragon named cohort accepted 0/16 before and 0/16 after; sixteen earlier refused observations retained. Zero checker loads and zero claims.

Saved, unlanded commits: bd5069dd69 (prerequisite, +45/-2 production), 63fa188a2d (+16/-6 production, one freeze-opening record). Cumulative production +61/-8 across three files. Saved at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe6-20261205T053045Z; worktree removed.

Both representative frames: 688 B at retained 3ba0bd7e91 -> 640 B at candidate 63fa188a2d. Final B differs from the retained predecessor for each request. An automatic generation second attempt followed the task commit; attempt 1 and attempt 2 are the same executable B for each request. No new checker verdict was obtained.

Deepest slots: JJoagQ 509 / post-frame 77, BZEDvA 514 / post-frame 77, both four bytes at -640. Each has 21 references and 13 stores. Provenance-tag definitions include scalar 0, ABI 1, map-pointer 5 and AND-15 tag-nibble extractions. Native paired load/store sites: JJoagQ 0x6a8 / 0x6b0; BZEDvA 0x6f8 / 0x700. Exact reaching definitions, B positions and source operations are in tag-values.json and frame-origins.json.

Exact next step: restore saved 63fa188a2d with prerequisite bd5069dd69. Trace the remaining masked tag merges through the paired source load/store sites and reduce their carried provenance state while preserving source bytes and pointer semantics. Start in kprog/arm64/arm64_sim_local_bpf.h and kprog/arm64/micro-prog/generate_micro_sim_proofs.py, with this receipt's tag-values.json, frame-origins.json and /var/tmp/kprog-tmp/atetframe6/local-captured/. Compare future candidates with /workspaces/kprog-raw/atetframe6/local/gen/*/trusted_arm64.bpf.o. Rebase/reapply scripts' worktree import path before reusing tag-values.py. Load only changed fitting B through claim/load/add, then the other fourteen after representative gains.

Blocker: both frames remain above 512 B, by 128 B. No candidate landed. Background jobs: none; no pending PID or expected finish time.
