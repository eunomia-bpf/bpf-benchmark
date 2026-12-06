# aframe192: constant register-write capture storage

aframe192: constant destination and non-SP capture storage reduced; candidates committed, not landed.
61d7e25379 — Reduce tag-update frontend temporary storage (restored 5932bbc7e0).
8de4c5fcc5 — Avoid temporary storage for constant decoded register reads (restored dc31e43e99).
1e89d8530f — Reduce arm64 entry-input frontend temporary storage (restored 8a4e85509d).
9dbf706c48 — Reduce constant destination and non-SP write capture storage (initial expanded candidate).
fee79ceb0f — Fold constant write captures without duplicating value expansions (current candidate).
Predecessor promotion: exit 134, peak 6186064 KiB; last pass PromotePass on entry (4326581 instructions); LLVM out of memory.
Constant destination paths use decoded indices directly and retain old SP only for SP writes; dynamic paths preserve index and value evaluation order, widths, tags and stack release.
Focused O0/O2: 3456 cases agree in each build; scalar-simplified allocations 293 -> 151; raw frontend instructions 3554 -> 3364.
Initial expanded candidate: preprocessed bytes 336136292 -> 531743369; production frontend exited 134 at 5437124 KiB after 68.9 s; diagnostic frontend exited 1. Logs are retained in expanded-candidate/.
Focused BPF instructions and 1035-byte BTF contents agree.
Production post-5VMIVk at fee79ceb0f: frontend exit 134 after 75.9 s; peak 6115056 KiB; generated line 117952, header line 3026. Zero B.
Diagnostic driver PID 186549 starts from the completed generation; its source-preparation directory was replaced after FileExistsError. Generation was not repeated.
Diagnostic allocations: pending; phases: not started.
Promotion: rc None; timing None; last pass None.
Counts before -> after (retained census, no refresh): bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 137/169 -> 137/169; total 261/349 -> 261/349.
Named cohort: 20 (Tracee 13, OTel 7); two distinct candidate generations attempted; zero B comparisons, claims, loads, new verdicts or landings.
The driver saves and drops the task worktree after its last frontend use; /workspaces/kprog-raw/aframe192/worktree-drop.log records removal.
Background processes: 186549       1 Ss         00:12 bash /workspaces/kprog-raw/aframe192/diagnostic-start.sh; 186609  186549 S          00:03 bash /workspaces/kprog-raw/aframe192/measure-candidate.sh; 186610  186609 S          00:03 python3 /workspaces/kprog-raw/aframe192/measure-candidate.py.
Expected finish if still running: 2026-12-06T12:28:00Z; outputs /workspaces/kprog-raw/aframe192/{measurement.rc,promotion.log,promotion.time,phases.tsv,candidate-instructions.json}.
Exact next step: read the completed measurements once. If the bounded frontend or promotion still fails, trace the remaining allocation families at the recorded source locus and last pass, then restore the five saved commits in a fresh task worktree for the next source simplification. Once bounded, generate only the named requests still lacking retained acceptance; compare the prescribed retained refused B with bsame.py; claim each changed B and load each reserved B once, then land named gains.
Blocker: production frontend/promotion address-space bound; see measurement-summary.json for the current phase.

Design sentence: 用一个目标 ISA 的忠实解释器 I. This change removes frontend storage while preserving the simulator operations.
