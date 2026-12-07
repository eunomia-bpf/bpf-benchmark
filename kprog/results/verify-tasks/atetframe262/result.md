atetframe262: measured return-selector spill cause complete

Production changes: none; task worktree saved/dropped.
Predecessor candidate 2363678f05a739a1aac41f40005264396dceec46 generated the same B
as 50d248947fc8a9738370408cb9b022fee2fff61b; retained refusal reused, zero loads.
Retained result: refused at B47011/P0x2980; 10,010,225 processed; stack 408 B.

Native X30 targets: 0x948, 0xaac, 0xb2c. P0x28e8 saves and P0x2978 restores.
B8652 stores 0x948 to map offset 0, the __kprog_scalar_spills representative.
B46615 reads that map cell as scalar(), despite CODE tag 9 and slot index 2.
B46060/B46626 carry it through fp-192; B46711..46713 cannot exclude the
unsupported-return arm B47011. Instruction evidence and retained verdict kept.

Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran,
OTel and Tracee each 0/0 -> 0/0. New generations/claims/loads: 0/0/0.
Receipt: kprog/results/verify-tasks/atetframe262/README.md and instruction-evidence.json.
Raw: /workspaces/kprog-raw/atetframe262/. No running jobs or external blockers.

Exact next step: retain the return-selector dependency component locally before
externalize_scalar_spill_components, derived from return dispatch dataflow,
with native semantics and the unsupported-return arm preserved and frame <=512 B.
Generate post-JJoagQ, bsame against the retained B, claim/load a different B once,
and land only after the named request gains. Read hostname -I for transfers.
