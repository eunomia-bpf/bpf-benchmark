Proof commits; production lines changed: 0.
4624262554 — Align modified-call transition counts with current reader proofs.
1cb662a327 — Migrate CNEG condition and Cilium ABI proofs to current exports.
9e0805ebd7 — Align FMOV read-entry proof temporaries with exported Clight.
561e312ec3 — Propagate the modified LSL1 call count through ORN RHS.
ff823f24e5 — Migrate tag-3 modified-read materialization and caller counts.
21857bd083 — Propagate current FMOV, ORN and Cilium ABI proof interfaces; focused build running.
Focused builds passed for ModifiedLslOneCall, ModifiedNoneCall, CnegCondition, CiliumCallerABIBase, FmovReadEntry, OrnRhsCall, ModifiedEndRead and ModifiedEndCall.
All 103 theorem names across 17 changed modules are preserved relative to 8bb3c2a087. Added proof placeholders: 0.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
LSL1 call 120 -> 122; unmodified prefix 75 -> 77; ORN RHS 127 -> 129. Tag-3 materialization 17 -> 19, complete read 70 -> 72, prefix 75 -> 77; pair temporary is 7.
Full make check at ff823f24e5301f7df68ed7be935c3c7fbc40fb89 exited 2 at 2026-12-06T10:54:52Z.
First observed obligation: Arm64FmovReadOperands.lean:19:60, stale FMOV temporaries in temps_source. Further obligations: Arm64OrnPath.lean:42:2, Arm64CiliumCallerMOVABIBase.lean:51:6, Arm64CiliumCallerHeaderSource.lean:61:86.
21857bd083 propagates those interfaces. Its focused build has no exit or recorded error as of this receipt; full-check success is pending.
Active wrapper PID 90589, lake PID 90591. Outputs: /workspaces/kprog-raw/formal205/propagation.{log,exit}; estimated finish 2026-12-06T11:03Z.
Exact next step: read propagation.exit and propagation.log without rerunning it; resolve its first obligation if present. Then run /workspaces/kprog-raw/formal205/header.sh once, followed by the next full make check, preserving this completed run under its existing names.
Use CPUs 16-19, LEAN_NUM_THREADS=2, RUSTUP_HOME=/usr/local/rustup, CARGO_HOME=/usr/local/cargo and cargo bin first on PATH.
Blocker to completion: the dependent focused build and header build have not finished; the completed full check records the obligation above.
Generated B: 0; comparisons: 0; stock-checker loads: 0; timing runs: 0. Proof-only task; no production worktree created.
Raw evidence: /workspaces/kprog-raw/formal205/. Receipt check-evidence.tar.gz contains completed logs and a snapshot of the running focused log.
