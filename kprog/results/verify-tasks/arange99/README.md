Candidate cc438c7d68 — Carry the selected arm64 copy origin through stores. This continuation collected the completed arange98 first verdicts and mapped the processing limit. No production change landed and no new worktree was created.

Both representative objects differ from their arange95 objects under bsame.py. Pipeline generation, comparison and submission each exited 0. Each candidate object has 177,920 entry instructions, a 432-byte entry frame and a 24-byte helper frame; the rounded call chain is 480 bytes. The existing index claims permitted one first load per B and context. Both first verdicts were durably added by the original collectors. No generation or load was repeated.

| Application | Accepted before | Accepted after |
| --- | --- | --- |
| Tetragon | 0/15 | 0/15 |
| Tracee | 0/6 | 0/6 |

Requests 3JT6pR and 7d0EC6 at cc438c7d68 were both refused at B153750 after 16,777,217 processed instructions. Their retained arange95 B at 44acc5696b remain refused at B152602 with their own records. Nineteen other cohort requests remain ungenerated because the representative candidate did not gain.

The new first-refusal mapping is native P0xbb0, the LS edge back to P0xb9c in the eight-byte copy loop. Retained BTF maps B153747 to generated line 8717, `if (!ARM64_SIM_L_EVAL_COND(ARM64_COND_LS)) goto arm64_l_bb4;`; B153750 lies in that condition. Nearby BTF maps B153746 to X12=X11+16 and B153751 to `bpf_for(__a64_path_iter, 0, 31)`. The native proof object's unique matching sequence is P0xb9c load, P0xba0 store, P0xba4 end=X11+16, P0xba8 cursor+=8, P0xbac comparison against X8, then P0xbb0 LS. Candidate verifier_shaping.py lines 4749–4760 retain this condition inside the numeric iterator. instruction-evidence.json records the B encoding, native mapping and indexed context keys. The checker reached its processing limit in this loop; these verdicts do not establish a semantic rejection.

The finalizer saved all fourteen candidate commits and dropped the arange98 worktree successfully at 2026-12-06T01:32:00Z. Saved stack: /workspaces/kprog-raw/worktrees-saved/kprog-arange98-20261206T013159Z/. Candidate cc438c7d68 remains in the repository object store. The transfer server was stopped by the finalizer; no task job remains. Raw generation and checker logs stay under /workspaces/kprog-raw/arange98/. completion.json, final-records.json and candidate-comparison.json retain the original completion and verdict records.

Exact next step: restore the saved arange98 candidate stack in a fresh task worktree through wt.sh, without regenerating either retained B. Run the permitted one diagnostic state histogram for retained B at cc438c7d68, centered on B153746–B153751 / P0xb9c–P0xbb0, using agenerr21's arm64 diagnostic path. Identify which loop cursor, comparison flag or metadata states multiply before making a semantics-preserving lowering change. Generate the nineteen remaining requests only after a representative gain lands. Blocker: the candidate still reaches the standard checker's processing limit; no infrastructure blocker remains.
