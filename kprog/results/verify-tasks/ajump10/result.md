# Next step

Start from records-v4.json and instruction-evidence-v4.json. Restore the two patches in /workspaces/kprog-raw/worktrees-saved/kprog-ajump10-20261205T164151Z/ into the next task worktree and refresh freeze-opening evidence.

Run one allowed state capture of each byte-variant B at the jump limit, using the arm64 agenerr21 diagnose.py and analyze.py and the indexed objects in records-v4.json. Keep these diagnostics beside their existing indexed verdicts. Inspect the state expansion at post-djjiwy B4494 (ARM64_OP_LOAD X11 from X8, generated source line 8693) and post-zxoS6w B3657 (ARM64_SIM_L_NONSTACK_BOUNDED_MEMSET(4095), generated source line 10842). Change the measured state distinction in kprog/verifier_range_shaping.h or kprog/verifier_shaping.py while preserving native byte effects and exits.

The remaining-count variant reached the 16,777,216 processing limit at B4808/B3839. The byte variant reached 65,537 jumps at B4494/B3657. The earlier post-djjiwy copy-helper address at B14327 remains unassessed; the present results do not claim that it is accepted.

Regenerate only post-djjiwy and post-zxoS6w from /workspaces/kprog-raw/ajump2/requests.tsv, compare with the latest indexed retained objects, claim each different B and load each once. The production candidates are 9641475f5c005306961c8b4ab5a37b189cb00800 and b78677d4ca6000b6e5e56cb26f1b979e02511e79; handoff.json records their exact hashes.

Tracee named requests: accepted 0/2 -> 0/2, refused 2/2 -> 2/2. No production change landed. No generation, guest load or collection remains running. The task worktree was saved and removed.
