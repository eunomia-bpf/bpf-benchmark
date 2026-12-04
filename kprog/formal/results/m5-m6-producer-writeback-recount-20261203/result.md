# formal76 result

553f22ec8e3c2a40236ed1081cbca656d85c5ecd Bind producer and flag proofs to the current Clight export
b138e55566210e3a6cae151444d3a23aa026833e Migrate shift writeback proofs to current source bindings
10be8c0309c74c4ca3343df7da19b8a0f662b71a Migrate downstream producer and register-read proof bindings
6533727ab8d4c12d51db2231d589072f20cc8f05 Migrate register-read tag and full-width storage source bindings
2f467317528b4101a3e40bbf14a5ac3e7a0af377 Migrate result-tag and RSP release proofs to current source bindings

Production code delta: 0. Proof modules migrated: 17. Preserved theorem declarations: 244.
Committed proof modules: 17; pending draft modules: 0.
Uncommitted proof paths: none.
Focused current-source module checks: 17 passed; 0 pending.
Application-named proof modules/declarations before -> after:
Cilium 568/4717 -> 568/4717.
BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
O1/O2/O4 retained scoped witnesses 4/1/1 -> 4/1/1; new complete obligations 0/0/0.
M6: all 662 manifest paths absent; additional removals 0; all 1240 frozen source hashes match.

Completed command exits: dependents=0, witnesses=1, link=0, consumers=0, x86b=0, x86=1, witnesses2=1, bindings=1.
Whole-package lake build and make check closure remains open.
The combined witness query reached stale downstream objects before full dependency rebuild; retained source scope counts remain 4/1/1.
Exact next step: repair KProgFormal/ClightRefinement/Arm64CiliumCallerWriterPrefix.lean:31, rest_source, which reached a kernel deterministic timeout; line 44 cannot resolve that declaration. Keep its statement and existing resource limits. Consume the continuing lake.json/lake.log before starting a fresh full build, then make check.
Start from kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerWriterPrefix.lean:31 and /workspaces/kprog-raw/formal76/lake.log. The continuing build completed LinkSeen00..12 and LinkTemps0..3.
After the complete build, run build.sh witnesses-final lake env lean -j1 /workspaces/kprog-raw/formal76/Query.lean and rerun recount.py/package.py for the terminal receipt.
Active commands: lake PID 3178920.
Expected finish: 2026-12-04 01:00Z for the continuing full-build pipeline (estimate; further reached proof failures can extend it).
Blocker: Arm64CiliumCallerWriterPrefix.rest_source:31 kernel deterministic timeout; full build and make check closure remains open.
Process identities and exact commands: processes.json. The next7.sh queued parent was stopped before lake2 began after the new proof failure; the active full build continues. continuation.txt records the boundary.
No verifier load or timing run was performed.
Snapshot UTC: 2026-12-04T00:41:58.648149+00:00
