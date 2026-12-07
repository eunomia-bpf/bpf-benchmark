Landed e21b92f772 — Preserve guarded byte lanes and entry-relative REP writeback.
Production: 39 additions / 9 deletions; tests: 81 additions / 1 deletion; freeze evidence: 2 additions.
Generation source: 9851b768f74ae542335b375e5732b47ba93fdc21; landed production/test hashes match that source.
post-l8qdMM: bsame different; lookup miss; claim reserved; one first load accepted and indexed.
B at formal259 keeps its recorded refusal. B at 9851b768f7 accepted: 37715 processed, 272-byte frame.
Canonical accepted digest: 74c28ee309ffdcb59545993205e7be66b05917b45d7c1a02b8acde6b4f3e8e5e.
Native high-byte equality is retained; its fixed bits now reconstruct the shifted byte with the guarded low bits.
Focused checks PASS: MOVS 665600 (332800 overlap/alias); STOS 650; handler 67; specialization 566.
Lowering checks PASS: 640 matches, 163840 byte cases, six fallbacks. Native CPU checks PASS: 512 cases, 256 reconstruction cases.
Candidate cohort before -> after: OTel 1/1 -> 1/1; Tracee 3/4 -> 4/4. Four retained accepted requests had zero generations and zero loads.
Retained accepted cohort before -> after: OTel 1/1 -> 1/1; Tracee 4/4 -> 4/4.
Proof modules/theorems before -> after: Cilium 571/4798 -> 571/4798; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0. Scoped O1/O2/O4 4/1/1 -> 4/1/1.
Verification-tool commit: c65d03ba6587a59916d4e33853e8757c12664b10; verify-b SHA256 recorded in verification-identity.json.
Task worktree landed, pushed and removed. Source changes follow kprog/docs/design.md:106-108.
make check started 2026-12-07T02:47:51Z, PID 965392; lake build PID 965432. CPUs 16-19, LEAN_NUM_THREADS=2, requested Rust environment.
Raw log: /workspaces/kprog-raw/formal263/check-build.log; status: /workspaces/kprog-raw/formal263/check-status.json.
Expected check finish around 02:57Z, estimated from preceding check durations; the status file records completion.
Exact next step: read check-status.json after completion, summarize check-build.log and commit the completion receipt. If it fails, record the first failing obligation with its source location for the next bounded task.
Blockers: none to the assigned landing and launch step. Full make check remains running.
Raw output: /workspaces/kprog-raw/formal263/. No generation or load jobs remain.
