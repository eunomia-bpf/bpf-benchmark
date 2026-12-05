Candidate eaf526ff58: both changed representatives generated, compared with arange86 B, claimed once and loaded once per context; both indexed refused.
Tetragon cohort 0/15 -> 0/15; Tracee cohort 0/6 -> 0/6; representatives 0/2 -> 0/2. Nineteen others not generated.
Both logs: processed 16777217 (limit 16777216), first refusal B149798; stack depth 408+0. Rounded combined candidate frame 448 bytes.
B149798 belongs to native P0xb64 bpf_probe_read_user expansion, within the bounded 176-byte independent-input initialization loop (load B149801, byte store B149802, back edge B149804).
Existing differential evidence: 66732 interval cases; isolated release shape 383 -> 37 instructions. No additional generation, load or production edit in arange89; inherited pipeline completed during this continuation.
No production landing. Saved and dropped arange88 worktree: /workspaces/kprog-raw/worktrees-saved/kprog-arange88-20261205T235020Z; eleven commits ending eaf526ff58727eeb7e8abb8d35c2873a2c442f69.
Exact next step: restore saved stack, collect one arm64 rotating state histogram for the indexed candidate, and measure the state split at the P0xb64 release loop; then change only the measured representation while preserving independent byte inputs, tags, helper, memory and fault effects. Compare later B against retained arange88 objects and claim/load only changed unrecorded contexts once.
Blocker: processing limit at B149798. Both Spark workers completed; task HTTP transfer server PID 126692 stopped. No task background jobs remain.
Receipt: kprog/results/verify-tasks/arange88/README.md; raw /workspaces/kprog-raw/arange88/. Generation and verification commit eaf526ff58727eeb7e8abb8d35c2873a2c442f69.
