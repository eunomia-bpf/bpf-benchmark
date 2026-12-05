# Handoff for atrframe8

Tracee named cohort post-r9Lp3W: before 0 accepted / 1 refused; after retained verdicts 0 accepted / 1 refused. Zero claims, guest loads and new checker verdicts. Application-wide totals belong to the coordinator census.

## Completed step

The inherited 4cd282178d candidate generated a rounded frame chain of 544 bytes (entry 480 + helper 64). Candidate 9900fbe2576df5ede06592a5a6b4a7db019dceb2 moved result encoding before iterator cleanup and removed the unused copy output-slot store. All 67,190,768 terminal-result and empty-loop arithmetic comparisons passed. Its generation completed with exit status 0, but its rounded frame chain is 576 bytes (entry depth 472 rounded to 480 + helper depth 72 rounded to 96). The helper's deepest stack slot is stored at section B30 and loaded at B129, offset -72. The entry's deepest stack slot is -472; its indices start at B3074 and B3223. Section-relative indices and exact instructions are retained in stack-preflight.json.

bsame compared the new B to the retained atrframe1 B and reported different executable material. vindex lookup returned no matching verdict. The 512-byte rounded call-chain precondition did not hold, so no claim or load was started. Acceptance and convergence remain unmeasured for these candidates.

## Saved state and exact next step

The inherited task worktree was saved and dropped with wt.sh drop atrframe6 at 2026-12-05T18:10Z. Saved series: /workspaces/kprog-raw/worktrees-saved/kprog-atrframe6-20261205T181015Z. Candidate commits remain in the repository object store, including 4cd282178ddfed3d06faae21f2ede70042de813b and 9900fbe2576df5ede06592a5a6b4a7db019dceb2. No production changes landed. No background jobs remain from this continuation.

Start the next compiler step from kprog/arm64/arm64_sim_local_bpf.h: arm64_sim_bpf_probe_load_into and kprog/formal/c/VerifierLoopShaping.h: ARM64_SIM_L_COPY_SCALAR8_INTO. First resolve the measured call-chain frame excess while preserving the existing byte-copy semantics. The 4cd282178d helper rounds to 64 bytes; 9900fbe257 rounds to 96. Use the saved series in a new wt.sh task worktree as needed; the dropped directory no longer exists. Then generate the named request, compare with the retained B, and use the standard claim/load/add protocol only for a different B within the frame bound. The prior interval-representation question at B16278 remains a later checker-convergence step.

Raw evidence is /workspaces/kprog-raw/atrframe7/: gen-stack8/, generate-stack8.{log,rc,sh,pid}, stack8-record.json, stack8-frame-instructions.json, stack-equivalence.{c,txt}, drop8.log. inspect-stack8.py provides the completed preflight logic; its source B remains retained at gen-stack8/arm64_qemu_corpus_19700101_000002_713901-post-r9Lp3W/trusted_arm64.bpf.o. The old prepare.py/load.py describe the arm64 Spark route; generation and phase paths require adaptation before reuse.
