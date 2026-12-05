# Constant-region spill reconstruction

Candidate ea69159e6a restores the six saved changes and adds per-read constant rematerialization before frame reuse. No production change has landed.

The recovered diagnostic confirms slot362 has two separate live regions. Block 21696 reaches only the constant arena-address definition in block 21528 (925 visited blocks). Block 195091 reaches definitions in blocks 194163 and 195090 (929 visited blocks), so that read retains its storage. The earlier indexed B at 425841821f remains refused at B128628, processed 212189, on an 8-byte stack write at -520.

The new diagnostic reconstructs 19 constant reads, including slot362 in block 21696 as @__x86_sim_stack_arena + 296. LLVM machine verification exits 0. Diagnostic frame: 520 B before, 504 B after. Executable identity between this diagnostic and either generated request has not been compared. Six focused cases pass: disjoint definitions, unknown reaching definition, entry path without store, loop redefinition, partial access, register clobber.

Both requests are generating from ea69159e6a in separate processes, each under 6 GB. The pipeline compares with retained copyhelper75 B using bsame.py, stops on same, then claims each changed B through vindex. Reserved permits one load; retained and busy stop before loading. Guest loads run outside the generation memory limits. No new verdict is reported in this receipt.

Inherited accepted/total counts before -> current, with no new census:
- copy/fill: 33/43 -> 33/43
- x86 Tracee: 7/8 -> 7/8
- x86 Tetragon: 0/2 -> 0/2
- arm64 Tracee: 26/31 -> 26/31
- arm64 Tetragon: 0/2 -> 0/2

Background: pipeline PID 213752, generation PIDs 213753 and 213754. Outputs: /workspaces/kprog-raw/copyhelper79/{pipeline.log,gen0.log,gen1.log,gen-x86/,loads-post-*/}. Estimated completion 2026-12-05T21:05Z. Worktree /var/tmp/kprog-worktrees/kprog-copyhelper79 was created at 20:48:21Z; its deadline is 23:48:21Z. It remains in use by the pipeline. Raw diagnostic logs and evidence are retained under /workspaces/kprog-raw/copyhelper79/.

Exact next step: consume the pipeline outputs when ready. Summarize only each verdict, processed count and first refusal instruction with coordinator/tools/vlog.py; inspect generation source identities, bsame decisions and index receipts. If either named request gains, land copyhelper79 through wt.sh land and record the landed source hash. If the new B remains refused, retain its verdict and instruction evidence, then wt.sh drop copyhelper79. If a guest failed before a verdict, resume its existing reserved claim outside a generation memory limit. Do not regenerate or reload completed outputs. Remove remaining compiler scratch when generation finishes; retain raw results. The only outstanding dependency is the running generation/load pipeline.
