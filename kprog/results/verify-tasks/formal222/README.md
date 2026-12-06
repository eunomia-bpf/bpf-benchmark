02f5ed8deb — Align memcpy tag setup and flag entry with exported observations
80bc8e8d05 — Carry exported tag-index observations through memcpy loop and guards
018d158645 — Propagate memcpy tag-index observation through store suffix callers
Production code changes: 0 lines. Proof changes: 8 modules, 41 added/15 removed lines; all 41 existing theorem names retained; one additional tag-index observation theorem; added proof placeholders: 0.
Focused builds: setup=0, tagprefix2=0, suffix=0; builds reach physical-store, iteration, sequential and copy-program proofs.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4793 -> 571/4793; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check: running, PID 60095, source commit 018d158645d6871131c67ae9b231e80ba3e3afa2. Expected completion within several minutes; log /workspaces/kprog-raw/formal222/make-check.log; exit marker /workspaces/kprog-raw/formal222/make-check.exit.
Exact next step: Read make-check.exit and make-check.log when the stage ends; if successful, commit the success with this inventory; otherwise continue the first failing obligation in dependency order.
Background jobs: full make check PID 60095.
Blockers: no focused proof obligation remains; full check is running.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal222/. Receipt: kprog/results/verify-tasks/formal222/.
This task changes proofs and records only; per-program generation, comparison and loads are outside its assigned step.
