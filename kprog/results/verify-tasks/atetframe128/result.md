Candidates saved, none landed:
63c0538b4c Restore arm64 frame provenance candidate on current source.
bcec82d7e2 Preserve word-copy recursion option through counted-region wrapper.
39 focused tests passed. First generation stopped before B emission; wrapper fixed; second generation succeeded.
Frame comparison: 7f38dc1d02 deepest direct access -472; bbdd27ddde -576; new bcec82d7e2 -672. Full frame accesses and direct byte liveness recorded. bbdd27ddde -536 has no single reusable direct full word inside 512 B; -568 has six direct-only candidates requiring address-taken checks.
bsame.py: different from bbdd27ddde B. Claim 1 reserved; one 16 GiB guest load: refused B33 after 32 processed. Eight-byte immediate-zero store at R10-520; BTF ARM64_SIM_ENTRY_RAW(ctx), line 276. Verify source c65d03ba6587a59916d4e33853e8757c12664b10. Indexed verdict retained.
Landed counts: Tetragon post-BZEDvA 0/1 -> 0/1. BCC/Cilium/Katran/OTel/Tracee zero named requests. Conditional fifteen unchanged.
Saved/dropped worktree: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe128-20261206T071331Z. No pending jobs.
Exact next step: restore saved candidates, reconstruct diagnostic MIR from retained proof or capture component rows before gen.py deletes intermediates, map B33 entry zero cell and retained tag components to definitions, split reaching-value lifetimes or rematerialize with native arithmetic/provenance intact to fit 512 B. Then generate only post-BZEDvA, compare against bcec82d7e2 B, claim and load changed unindexed B once; land on gain, then conditional fifteen.
Blocker: recorded frame refusal. Receipt kprog/results/verify-tasks/atetframe128/README.md. Raw /workspaces/kprog-raw/atetframe128/.
