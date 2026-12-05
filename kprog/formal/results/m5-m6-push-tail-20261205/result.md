# formal103 result

Proof commits: 9f02506661 (ReadIndex), a3098d22ff (ReadByte), 1b557a50c6 (ReadPointer), cf8a545caa (PUSH tail composition), 8d2bb03fa3 (ReadWidthGuards), 05d682942b (ReadByteSetup). All six touched modules compile with exit0. Production delta0; proof delta+101/-27; changed-module theorem declarations94->95; added admissions0.

Application proof inventory, modules/declarations before->after: Cilium568/4725->568/4725; BCC0/0->0/0; Katran0/0->0/0; OTel0/0->0/0; Tetragon0/0->0/0; Tracee0/0->0/0. No generation, per-program loads or timing runs.
O1/O2/O4 scoped witnesses4/1/1->4/1/1, witness source hashes6/6; new complete obligations0/0/0. M6 retired paths absent662, frozen hashes matching1240/1240, canonical C headers140, additional removals0. Existing cleanup-log.md entries are retained.

Checks: full-before: exit1, full-close: pending, check-close: pending.
Final driver PID51183 remains running; expected finish approximately2026-12-05T06:05Z (estimate). Check source e885c7445dc647aa67fc686378afc7780fc49169. Raw final logs continue at /workspaces/kprog-raw/formal103. Receipt log archives are snapshots while checks are pending. Next session first reads full-close.rc/check-close.rc and terminal errors, reruns receipt.py after completion, then follows the exact proof step below.

Six proof modules compiled; source-level production delta 0. The PUSH source theorem `X86ProducerPushExitSource.tail_scalar_finish` composes the original scalar tail, pointer store, shared tag-word store and all tail exits on their reached heap, with unchanged access and frontier. It is kernel-checked and pushed. The three predecessor memcpy modules plus ReadWidthGuards and ReadByteSetup are migrated and pushed.

Continue at `kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushExit.lean:40`: replace its old `bodies`/`finish` composition by `leave_storage`, stack `finish_loop`, then `X86ProducerPushExitSource.tail_scalar_finish` (new theorem near line1019). Derive current scalar/tag loads using `result.gprs`, `metadata.gprs`, `rsp.rows` rows6/7 and `(X86ProducerPushBody.entry_frame ready.after).2.load`, followed by `ready.gpr_reads 3 (by decide)`. Header and RSP are `result.cells_read`, `result.rsp_read`. Layout is `X86ProducerPushReadValue.layout`.

The starting temp environment is `X86ProducerPushLossCheck.temps (X86ProducerPushCachePrefix.temps metadata) ready.gprs.block`. Its source, binding and width should reduce through current certificates and setters; these reductions still need kernel checking. The current exported helper row is170 for `_x86_sim_inline_reg_tag`; kernel-check the lookup using the original global environment and the equality-proof pattern in PushBody.handler_binding. Prove the helper is unshadowed via `CC.allocVariables_env_other (X86ProducerPushBody.allocation_valid ready.after)` and its absence from `handler.fn_vars`.

Supply actual slot-five header pointers and permissions from `result.ghost_view`, the zero tag-word from `result.tag_read`, and source-local separation. Carry the existential reached heap and temporaries from `tail_scalar_finish` into `X86ProducerPushDeallocate.execute_at result reachedHeap sameAccess`; then update X86ProducerPushReturn.from_cache, X86ProducerPushComplete and downstream preservation facts for the two actual stores. Current `from_cache` still asserts the unchanged-cache heap and has not been replaced.

Then continue the dependency-first memcpy modules named by terminal-module-summary.json, run full lake build and make check, and recount O1/O2/O4. M5/M6 package closure remains open until both checks pass. M6 prior retirement entries are retained; no new removal was needed this session.

Environment: PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH; RUSTUP_HOME=/usr/local/rustup; RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu; LEAN_NUM_THREADS=2; taskset-c16-19. Proof-only task uses the formal prompt shared-tree commit exception; generator worktree landing does not apply. Unrelated dirty files are preserved.
