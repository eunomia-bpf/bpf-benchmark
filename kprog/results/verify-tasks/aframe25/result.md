# Continuation checkpoint

Production candidate: ceea4aa9c5baf37fa9f22b8bc4a642dfc8cdaba8 in /var/tmp/kprog-worktrees/kprog-aframe22. Its creation was 2026-12-03T13:27:03Z and its expiry is about 16:27Z. The candidate has two named acceptance gains with control post-NseALb accepted.

Next step: finish the running generation and one-load-per-distinct-B Spark transfer, refresh summarize25.py and prepare-receipt25.py, then land with coordinator/wt.sh land aframe22 and record the resulting production commits. Start from /workspaces/kprog-raw/aframe22/generation-unique24.log, gen-entry/, verdicts-entry/, packed-entry.json, and aframe25-summary.json. The laptop finish-transfer25.py retains the aframe24 sync-entry24.py transfer state.

Workspace generation manager PID 2469743 (serial gen.py); its parent continuation PID is 2448084. Spark guest process PID 1095293 belongs to kprog-arm64-verify-aframe22-entry. Estimated completion 16:20Z depends on the remaining compiler and verifier work.

No P-side defect is established for the remaining range and instruction-limit refusals.
