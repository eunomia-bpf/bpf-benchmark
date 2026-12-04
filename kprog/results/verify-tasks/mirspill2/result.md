# Scalar spill offload checkpoint

Recorded 2026-12-04T10:23:05.133856+00:00.

Candidate `e35c51e74983dc0048c9d1cb77c6fa19ec97138a` preserves constant rematerialization and unified frame allocation and adds scalar spill offload to a dedicated `.bss.kprog_stack` symbol. The complete production diff is +372/-17 lines; Layer 3 adds 193 lines to the inherited +179/-17 candidate. The candidate is committed in `/var/tmp/kprog-worktrees/kprog-mirspill` and awaits a named acceptance gain before landing. `production.patch` and source SHA-256 are retained in `/workspaces/kprog-raw/mirspill2/`.

## Per-request observations

The Layer 1/2 B for x86 post-MtIuQx differs from its prior B by bsame.py, was claimed, loaded once, and indexed refused: B1 writes at stack offset -632 B. The Layer 1/2 B for arm64 post-TNNfTY differs from its prior B, was claimed, loaded once, and indexed refused: B19294 writes at stack offset -520 B. Logs, request context and verification source commit are in checkpoint.json. These observations remain attached to their original B and Layer 1/2 source digest. No retained acceptance was regenerated or reloaded.

Pilot acceptance counts, across the named requests only: Tetragon 1/3 -> 1/3; Tracee 0/2 -> 0/2. The retained post-Gx6qG2 acceptance accounts for Tetragon's one acceptance. This is a pilot count, not a census.

## Layer 3 and validation

The pass uses CFG scalar facts and backward address/guard dependencies, excludes address-taken and partial-access cells, and saves/restores a temporary register when necessary. It runs only for functions still exceeding 512 B after the earlier frame transformations. Normal-size functions retain their legacy machine representation. No loader, checker, kernel, source P or performance setting changed.

Scalar, pointer, unknown-value, guard, memory-address, helper-argument, alias, partial-write, initialization, address-taking, KILL alias, flagged arithmetic and 512-B identity checks pass in check.log. The inherited constant-propagation checks pass in layer12-check.log. Both direct and saved-register ELF fixtures compile: `.bss.kprog_stack` is SHT_NOBITS, size 4096 B, with R_BPF_64_64 relocations. Syntax and whitespace checks pass.

post-TNNfTY has 36 eligible cells, one proven scalar cell, and that cell carries a guard dependency. post-MtIuQx has 14 eligible cells, one proven scalar cell, and that cell carries a guard dependency. Both therefore select zero external cells. post-JJoagQ's completed Layer 3 shaping also selects zero cells. post-EFJCpH selects seven cells (339, 340, 342, 344, 345, 346, 347); its PEI allocated frame is 888 B. Complete classification is recorded in classification.json: post-JJoagQ has 10 eligible cells and zero proven scalar cells; post-EFJCpH has 30 eligible cells, ten pure scalar cells, three guarded scalar cells, and seven selected cells. The object compiles and its combined .bss.kprog_stack section is SHT_NOBITS, 4344 B. The same request metadata retained by xframe21 supplies artifacts.json; gen.json preserves the candidate source commit. bsame.py reports a different B. The first guest launch exited before boot with qemu_thread_create under the inherited compiler memory limit, so no checker load occurred. resume-load.py continued the existing reservation from a fresh launcher environment; guest exit was 0, the one actual checker load refused at B3 for a stack write at offset -528 B, and vindex add completed with exit 0. The claim has its indexed verdict. See resume-load.log and layer3/load-plan-x86.json.

## Exact next step

1. Read `/workspaces/kprog-raw/mirspill2/classification.json`, `layer3/load-plan-x86.json`, `resume-load.log`, and post-EFJCpH-frames.json. Layer 3 generation and the changed B first load are complete. The named requests have zero acceptance gain, so the committed candidate remains unlanded. The current pure-cell criterion selects no cell on the three completed pilots; start any further implementation at `offload_scalar_spills_to_arena` and the retained `.before.mir` files to analyze mixed pointer/scalar spill lifetimes and expose an eligible private cell without losing guard facts.
2. Collect the original Layer 1/2 generation from `/workspaces/kprog-raw/mirspill/gen-v2-*.log`, `load-plan-*.json` and `metrics.json`. Its existing load scripts will reuse the two indexed pilot observations. Keep the existing processes and use vindex.py for every new object.
3. If a named request gains acceptance, run `bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh land mirspill` for the committed candidate and update this receipt. Otherwise preserve the candidate and each refusal. The worktree's existing TTL expires around 12:06 UTC; its commit and durable patch are retained.

Active processes at this checkpoint:

```
3899477 Ss      01:07:15 bash /workspaces/kprog-raw/mirspill/generate-v2.sh
3904694 Ss      01:03:38 python3 /workspaces/kprog-raw/mirspill/load.py x86
3904695 Ss      01:03:38 python3 /workspaces/kprog-raw/mirspill/load.py arm64
3905492 Ss      01:02:58 python3 /workspaces/kprog-raw/mirspill/metrics.py
3934354 R          37:21 /usr/bin/llc-18 -O2 -march=bpf -mcpu=v4 -bpf-stack-size=4096 -basic-block-sections=labels -start-before=prologepilog -filetype=obj /var/tmp/kprog-tmp/mirspill/v2-arm64/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/cache/.build-f02c300d724810d3be714c1af64c730340edfe6c5c7cf8b458326100c0f5e8f7-cp7c8lhu/generated/trusted_arm64.bpf.packed.mir -o /var/tmp/kprog-tmp/mirspill/v2-arm64/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/cache/.build-f02c300d724810d3be714c1af64c730340edfe6c5c7cf8b458326100c0f5e8f7-cp7c8lhu/generated/trusted_arm64.bpf.o
```

Layer 3 classification, object compilation and its first load completed by 10:22 UTC. The original generation, frame metrics and dependent loads are estimated around 10:45 UTC; actual completion remains in their logs. These are scheduling estimates. No performance run occurred.
