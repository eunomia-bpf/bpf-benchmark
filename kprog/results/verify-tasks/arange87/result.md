Candidate 1e8321608b: two completed indexed refusals; saved and dropped by arange86 at 2026-12-05T23:33:03Z. No production landing.
Counts: Tetragon 0/15 -> 0/15; Tracee 0/6 -> 0/6; representatives 0/2 -> 0/2.
Both logs: processed 16777217 (limit 16777216), refusal at B193220; stack depth 408+0. Candidate rounded combined frame: 448 bytes.
Mapping: object BTF generated line 8487 identifies native P0xb64 bpf_probe_read_user expansion. B192874..B193225 has 176 unspecified-input-load/byte-store pairs for destination offsets 0..175. B193220 reads kprog_unspec; B193221 stores byte 173 into .bss.kprog_stac.
Read-only index lookups retain both refusals. This session: zero generation, claims, loads, production changes or worktrees. No background jobs.
Saved stack: /workspaces/kprog-raw/worktrees-saved/kprog-arange86-20261205T233303Z, ten candidate commits ending 1e8321608b, all hashes in instruction-evidence.json.
Exact next step: restore the saved stack in a fresh task worktree; analyze P0xb64's 176-byte initialization, prove any sharing/elimination preserves independent unspecified values and all helper/tag/memory/fault effects, then generate only the two still-refused representatives. Compare with retained arange86 B using bsame and claim/load/index only changed unrecorded B once. Generate the other nineteen after representative gain lands.
Blockers: the candidate remains refused at the instruction-processing limit; no infrastructure blocker.
Receipt: kprog/results/verify-tasks/arange87/README.md; raw /workspaces/kprog-raw/arange87/. Verification source c65d03ba6587a59916d4e33853e8757c12664b10.
