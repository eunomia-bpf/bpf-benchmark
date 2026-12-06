51914f9774 — Propagate the extracted memset arm-selection prefix count
407b7f4ad4 — Migrate caller SP preindex and writer proof bindings
e72ba08d0f — Migrate caller MOV reader result bindings
29dd1b733d — Propagate memset prefix counts and current stack-arm labels
eed7c278ce — Migrate the extracted memset stack-action proof path
Production changes: 0 lines. Proof changes: 12 modules, 40 added/38 removed lines; all 130 theorem names preserved; added proof placeholders: 0.
Focused builds passed for Arm64MemsetArmSelect, the complete SP writer and linked-call group, MOVReaders, the cumulative memset loss route and StackAction.
Memset counts: 278 -> 282; ABI 298 -> 302; stack 311 -> 315; pointer 341 -> 345; loss setup 352 -> 356.
Current stack-arm statements: 111/112; stack-action traversal includes the additional sequence and unfolds statements 31/32/33.
Caller SP preindex/result uses _t'14501; alignment frame uses _t'14502; MOV pointer/tag results use _t'621/_t'622.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Make check: running; wrapper PID 50438; started 2026-12-06T13:54:01Z; source commit 09b36e49de40c4e311abc9bda7b50306cd7dda3d.
Environment: RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo PATH starts /usr/local/cargo/bin; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
Live outputs: /workspaces/kprog-raw/formal212/make-check.{log,exit,started,finished,commit}; first-obligation.txt is written on exit.
First failing obligation: No new failing obligation recorded while make check is running.
Expected finish: allow 5–15 minutes from launch for dependent proof rebuilds; actual finish is recorded in make-check.finished.
Exact next step: read make-check.exit and first-obligation.txt without repeating this source. If exit 0, record full success with inventory.json; otherwise migrate the first failing obligation in dependency order.
Completion blocker: the full make check is running; its final exit is pending.
Raw evidence: /workspaces/kprog-raw/formal212/. Receipt: kprog/results/verify-tasks/formal212/.
This proof-only task uses the shared tree as its brief directs; it has no production worktree, bytecode generation, byte comparison, checker load or timing run.
