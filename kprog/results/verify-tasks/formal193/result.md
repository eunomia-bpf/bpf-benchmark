Proof commits:
897e4f5021 — align caller halfword and width proofs with exported identifiers (14 insertions, 14 deletions).
1fbd76abc8 — migrate register-read execution proofs to arithmetic tag selection (82 insertions, 45 deletions).
39a1218022 — bind link proofs to current statement and stack composite (9 insertions, 9 deletions).
2d98c08063 — propagate transition counts into direct dependents (13 insertions, 13 deletions).
Production lines changed: 0. Proof modules changed: 12. Receipt files are listed by the receipt commit.
All 180 existing theorem names preserved; one private lemma added.
The 26 diagnostics in predecessor make check (exit 2) cover six modules; all six modules now pass focused builds.
Direct-dependent six-module focused build: running under PID 712758, log /workspaces/kprog-raw/formal193/dependents.log, completion /workspaces/kprog-raw/formal193/dependents.exit.
Full make check: queued under driver PID 715089; it starts automatically after dependents.exit is written, including when that focused check reports a failing obligation.
Full check log /workspaces/kprog-raw/formal193/make-check.log; completion /workspaces/kprog-raw/formal193/make-check.exit. Source commit recorded at check start.
Process inventory: /workspaces/kprog-raw/formal193/processes.txt.
Expected finish: dependent build and full-check durations are not estimated; stages.json records the current stage.
CPUs 16-19; LEAN_NUM_THREADS=2; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; cargo bin first on PATH.
Application modules/theorems before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4 before -> after: 4/1/1 -> 4/1/1.
Raw logs: /workspaces/kprog-raw/formal193/. check-evidence.tar.gz contains the receipt-time snapshot; running logs continue at their raw paths.
Exact next step: Read dependents.exit/dependents.log, then make-check.exit/make-check.log. Migrate the first reported dependency obligation in module order, preserving every theorem name; if full make check passes, record its completed status with the inventory.
Blockers: no new diagnostic reported at receipt time; dependent focused check and full check remain unfinished.
Generated B: 0; comparisons: 0; stock-checker loads: 0; timing runs: 0.
