# Landed auxiliary-stack correction

Production landed and pushed at 12709b2088e6ff368612aff8789231424e74fb35. production-commits.txt names each production commit; the final production diff is +39/-10 across two files. The two new accepted requests are post-Rs1pDZ and post-nTe0IC; control post-NseALb stays accepted. Named cohort counts are in counts.tsv and programs.tsv. The load tool remains c6db3ef927932077af2c9cbe7b9507c483d222f9 (verify_guest.py 8991e944c9c63730bac0b60e84d43ad8ffc7a415).

Generation continues in /var/tmp/kprog-worktrees/kprog-aframe25, created 2026-12-03T16:22Z with expiry about 19:22Z. Generation PID 2645200; log /workspaces/kprog-raw/aframe22/generation-resume25.log. Estimated generation and transfer completion is about 16:40Z. Pending verdicts at this checkpoint: post-dAr0f5, post-j1Jnx6, post-zL9Ezm.

Exact next step: finish the three-request resume25-requests.tsv generation and transfer via the laptop finish-transfer25.py, which reuses aframe24/sync-entry24.py and aframe23/entry-transfer-state.json. Then refresh summarize25.py, prepare-receipt25.py and this receipt. Close the fresh worktree with wt.sh land aframe25 once generation is finished; it currently has no production edits.

Next compiler correction: post-TNNfTY still refuses at B0, fp-520 size 8, processed 1; post-X3O2c5 still refuses at B226, fp-592 size 8, processed 197. Start from their refusal text and gen-entry B, kprog/arm64/micro-prog/arm64_abi.py (collect_layout read sets and lifetime definitions), and kprog/verifier_range_shaping.h (representative declarations). A P-side defect is not established. post-3JT6pR has separately moved to the map range refusal recorded in post-3JT6pR-refusal.txt and pilot24-btf-context.json.

Raw output stays in /workspaces/kprog-raw/aframe22/. The Spark guest is process 1095293 in /home/yunwei37/kprog-verify/aframe22-entry; it remains available to load the outstanding B once.
