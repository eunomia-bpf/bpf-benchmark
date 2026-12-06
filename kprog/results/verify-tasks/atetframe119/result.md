Arm64 Tetragon post-JJoagQ tag-shift spill identity, 2026-12-06

Candidate b9e5a73978: Preserve full-width tag dependencies during arm64 frame packing. Restores the retained 0641e38aac chain. Production follows design.md's faithful per-ISA simulator requirement and retains native instructions and memory effects.

Measured cause in retained B at 0641e38aac: B31562 stores shift 8 at fp-412. B31842 writes a u32 at fp-416. B33744 reloads fp-412 as an unconstrained u32, while B33742 retains exact tag word 0xbbbbba0b00196666. The unknown shift allows tag STACK=4; B33811 then uses the zero-initialized ghost stack payload for x20. The checker later refuses at B1247/P0x138 after 6,134 processed instructions, with a 440-byte frame. Native save/restore are P0x1404/P0x14b0, stp/ldp x20,x19,[sp,#32]. This is loss of abstract-state precision; no concrete pointer or tag overwrite is asserted.

The frame packer called narrow_scalar_storage after preserve_scalar_spill_identity had widened tag dependencies. The candidate retains those promoted cells as full-width spills while packing other scalars. Nine spill tests pass, including a regression that keeps a promoted tag selector separate from a neighboring u32; nineteen map-value tests pass. Four storage tests also pass (included in the spill count).

State: complete; pipeline {"detail": "one indexed stock-checker load", "state": "complete", "verdict": "refused"}. Worktree: saved and dropped. saved /workspaces/kprog-raw/worktrees-saved/kprog-atetframe119-20261206T063156Z
removed /var/tmp/kprog-worktrees/kprog-atetframe119

Named landed-source counts by application: Tetragon post-JJoagQ 0/1 -> 0/1; BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0. Full-application counts remain with the coordinator census. Existing retained verdicts remain recorded.

Raw evidence: /workspaces/kprog-raw/atetframe119/. Verification source and generated-object identity are in the phase identity manifest. No performance run. Findings shared in coordinator/cx/atetframe118/atetframe119-handoff.md.

Exact next step: Read the new indexed refusal and map its first instruction to the candidate native source; continue with the saved b9e5a73978 chain. If the pipeline reports an error, correct that exact failed step without reloading an indexed B.
Background PIDs: {}. Expected generation completion within about four minutes of its start; a guest load follows within about two minutes, then finalization. Blockers: refused.
