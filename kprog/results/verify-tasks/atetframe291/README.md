atetframe291: restore paired-tag lowering and repair spill-component generation.

Production candidate: 9c027358b213fbf87ec1c2ef1c3db47a677b5ec9 — Restore arm64 paired-tag lowering and import spill component counter.
Restored candidate 62a911480b on current master. Previous generation and completion errors were read and recorded in error-evidence.json: split_physical_spill_components reached Counter() without importing Counter; completion then reported generation failed. The previous attempt produced no B and had no comparison or load.
Change: import collections.Counter; add a regression exercising two reaching spill definitions. The restored paired-tag shifts and allocation changes retain native values, pointer tags, flags and stack bytes.
Design basis: kprog/docs/design.md specifies a faithful ISA interpreter specialized to P, checked by the stock static verifier.
Validation: 42 focused tests pass, including the new spill-component regression. All 19 existing x86 shaping definitions remain byte-for-byte unchanged. The first combined test invocation lacked the arm64 test import path; the corrected invocation and both logs are retained.
Retained predecessor: B at 7658dfaf67 refused after 16777217 processed instructions at B14783 / P0x1968; frame 480 B. Its retained log maps the 328-visit word-copy loop to native P0x19b8. That B was not loaded again.

State: saved-and-dropped; error: None.
New B frame: {"instructions": 223914, "deepest_direct_access": -472, "first_beyond_512": null}.
Comparisons and context claims: [{"comparison": "different: btf rel .relkprobe/trusted sec kprobe/trusted", "claim_exit": 1, "source_commit": "9c027358b213fbf87ec1c2ef1c3db47a677b5ec9", "verify_commit": "f55068655d978551b0ed876817f976d2fa2e3992"}].
New verdicts: [{"status": "refused", "log": "/workspaces/kprog-raw/atetframe291/results/atetframe291-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz"}].
First refusal evidence is in candidate-instruction-evidence.json when a load completes; loop visits and native source mapping are in candidate-loop-evidence.json.

Named counts before -> after:
BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0.
Application totals remain with the coordinator census. Candidate acceptances count after landing.

Exact next step: Read candidate-loop-evidence.json and the indexed verdict. If the processing limit remains, use its most-visited native loop to retain one compared counter and derive its pointers from that counter, preserving native flags, registers and memory. Generate the changed B, compare it, and load it once. Do not reload this recorded B.
Background PIDs: {"load-server": "1355631", "completion": "1353201"}.
Expected output: /workspaces/kprog-raw/atetframe291/complete.json and updated result.md. Generation normally completes within ten minutes of launch; a reserved Spark load normally follows within 5–15 minutes. Completion has a 35-minute deadline.
Raw output: /workspaces/kprog-raw/atetframe291.
Worktree: /var/tmp/kprog-worktrees/kprog-atetframe291; completion lands or saves and drops it, within the three-hour TTL.
Blockers: no landed acceptance for the named request.
