862b2f4a0e — Migrate memset gate proofs to the extracted tag counter.
8eec788057 — Migrate caller SP alignment proofs to the extracted temporary.
906a6289ac — Carry separate tag and byte address bindings through stack-write proofs.
1525f62a64 — Migrate stack physical, setup and caller MOV-prefix proof bindings.
38ba6a089f — Propagate caller alignment and memset setup proof bindings.
Production changes: 0 lines. Proof changes: 8 modules, 27 added/24 removed lines; all 114 theorem names preserved; added proof placeholders: 0.
Focused builds passed for all eight changed modules.
Tag-reader and gate hypotheses use ___a64_stw_tag_index; byte-address hypotheses retain ___a64_stw_index.
Caller alignment uses _t'14502. Caller MOV width/path/pointer temporaries use _t'620/_t'624/_t'621.
Setup prefix: 176 + 86 = 262; tag-read prefix: 262 + 20 = 282.
Predecessor make-check.exit = 2 was read without rerunning its source.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Make check finished at 2026-12-06T13:16:11Z with exit 2; completed wrapper PID 246370; source commit 38ba6a089f580fa641018731d714e0f51497d9d0.
No background jobs remain. Environment: RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo PATH starts /usr/local/cargo/bin, taskset CPUs 16-19, LEAN_NUM_THREADS=2.
Live outputs: /workspaces/kprog-raw/formal211/make-check.{log,exit,started,finished,commit}; first-obligation.txt is written on exit.
First failing obligation: Arm64MemsetArmSelect.lean:60:17, actual prefix 282 + 0 versus declared 278.
Next caller obligations: Arm64CiliumCallerSPPreindex.lean:54:14, :48:8, :94:70 and :100:82; locate the current temporary bindings from the extracted source (old _t'14577).
Additional caller obligations: Arm64CiliumCallerMOVReaders.lean:136:56, :133:16, :160:2 and :205:4, dependent temporary bindings.
Exact next step: keep this make-check.exit = 2 without repeating this run; migrate Arm64MemsetArmSelect's 278 -> 282 prefix, then its direct count dependents; migrate the SP-preindex bindings from the actual extracted source; focused-build and commit each group, then launch make check on the changed proofs.
Completion blocker: make check has recorded the first failing obligation above; the full run finished with exit 2.
Raw evidence: /workspaces/kprog-raw/formal211/. Receipt: kprog/results/verify-tasks/formal211/.
This proof-only task has no production worktree, bytecode generation, byte comparison, checker load or timing run.
