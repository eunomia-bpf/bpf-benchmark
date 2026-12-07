atetframe296: retain native word-copy induction and its invariant bound.

Production candidate chain:
8a02f96a8e753fc0b142d655f9cb76c7c938a0ee — Retain native word-copy counter and invariant bound through lowering.
56f81a11b87add68a6ee33b93cd0d1fb600598ca — Dispatch native copy lowering through the arm64 ISA module.
2dd8bc3f028f8affcc7f849010e90a53a7b0dc05 — Use native W induction for recognized word-copy loops.
Final generation source: 2dd8bc3f028f8affcc7f849010e90a53a7b0dc05.
The chain restores saved 9c027358b2 onto the task's master base. The production dispatch now takes the ISA module and recognizes the single-entry word-copy sequence. Lowering captures the unmodified W bound once, derives the two addresses from their bases and the native counter, computes the original modulo-32-bit lookahead and keeps the bound across the loop latch through tied register operands. Native ordered accesses, final W8/W9 values and NZCV are retained. No source guard or iteration cap is added.
Design basis: kprog/docs/design.md specifies a faithful ISA interpreter specialized to P and checked by the standard static checker.
Validation: the production-dispatch regression and exhaustive 32776 ordered-overlap cases check memory, registers and comparison operands. Focused restored-chain tests are in focused-tests-final.log. The 19 existing x86-specific shaping definitions are unchanged from the task base. Earlier test import failures and two generations stopped before B are preserved with their logs; neither generation was claimed or loaded.
Retained predecessor: B at 9c027358b2 refused at the processing limit after 16777217 processed instructions; frame 472 B; most-visited observed loop B13429-B13443 / P0x1984-P0x1994, 180 visits. It was not loaded again.

State: generation-in-progress; error: None.
New B frame: {"instructions": null, "deepest_direct_access": null, "first_beyond_512": null, "native_counter_sites": null}.
Comparisons and claims: [].
New verdicts: [].
First refusal and loop mappings are retained in candidate-instruction-evidence.json and candidate-loop-evidence.json after collection. Verification-tool commit is named in candidate-comparisons.json.

Named counts before -> after:
BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0.
Application totals remain with the coordinator census. Candidate acceptance counts after landing.

Exact next step: Read complete.json and the completion receipt after the detached generation/comparison/load pipeline finishes. It compares with retained B at 9c027358b2, claims the context, loads only a changed reserved B once in a 16 GiB Spark guest, indexes the verdict and records loop instruction evidence. It lands on named acceptance or saves and drops the worktree.
Background PIDs: {"completion": "1369057", "generate": "1368351"}.
Expected finish: generation normally completes within ten minutes of launch; a reserved Spark load follows within 5–15 minutes. Detached completion has a 25-minute deadline and writes /workspaces/kprog-raw/atetframe296/complete.json and updates this result.md.
Raw output: /workspaces/kprog-raw/atetframe296.
Worktree: /var/tmp/kprog-worktrees/kprog-atetframe296; completion lands or saves and drops it within its three-hour TTL.
Blockers: named request has no landed acceptance.
