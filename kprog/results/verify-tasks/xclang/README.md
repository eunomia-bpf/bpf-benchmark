# Compiler stack capacity for large generated programs

Production commit: `2aab85ff5c19d78ddfc0833805acf4a79e206e49`. Candidate generation commit: `c9064c10973f1ea99ff7e106994bea0c7059e910` (clean throughout both generations).

The compiler wrapper gives LLVM a 65536 KiB process stack. The production path is `kprog/trusted_service.py` -> `kprog/x86/trusted_specializer.py` -> `kprog/stock-path/bin/clang`; `kprog/verify/gen.py` uses the same specializer. This implements design.md compilation step 2: compile the faithful specialized interpreter into B for the stock checker.

The retained default-stack reproductions of post-6o79DM and post-Sx01ES ended with signal 11. The retained pass isolation reaches LLVM loop induction-variable range analysis; the same compiler and input complete with 65536 KiB (`/workspaces/kprog-raw/xclang/backend-pass.log`, `backend-stack-large.log`, and `backend-second-stack.log`). Generated IR includes 59413 phi instructions and 93164 comparisons (`/workspaces/kprog-raw/xclang2/ir-constructs.json`). No localized semantics-preserving C simplification was established by the retained reduction, so this step uses the compiler resource adjustment. The wrapper syntax, whitespace and 8192 -> 65536 KiB argument-preserving resource probe passed. A retained control comparison is `same` in `control-bsame.log`.

Both B were generated in the task worktree by its `kprog/verify/gen.py`, with two workers and a 6 GiB virtual-memory limit per process. Generation completed in 3455.1 s (post-6o79DM) and 3083.1 s (post-Sx01ES). Both comparisons against the retained B were `different`. Each shared-index claim returned 1; each B received one stock-checker load and an `add` record. `artifacts.json`, contexts, index records and compressed logs preserve identities and verdicts. Earlier refused verdicts remain recorded alongside these new B.

| Application / scope | Generated before -> after | Accepted before -> after | New refused | Generation errors before -> after |
| --- | --- | --- | --- | --- |
| Tracee, two named requests | 0 -> 2 | 0 -> 0 | 2 | 2 -> 0 |

The fixed census `20261204T0137Z-fixed-master` at `252f7ed9822c22cf9d1bf84ffff1127d948164e3` counted Tracee 165 total: 88 accepted, 75 refused, 2 generation errors. Applying only these two task transitions gives 88 accepted, 77 refused, 0 generation errors; the next coordinator census supplies the counts at its own master commit.

At candidate B, post-6o79DM is refused at B2541 for an 8-byte stack write at -584; post-Sx01ES is refused at B383 for an 8-byte stack write at -592. `verdicts.tsv` records the processed-instruction counts. The verifier scripts used by the load are from candidate commit c9064c1097; their contents match load-time shared commit `5e0d13e90038e321bac0073fbf617beca21f0a18` (gen.py, run_guest.sh, verify_guest.py). Contexts record the loader binary digest.

The freeze-ledger append conflict was resolved by retaining all current rows and adding the task row. `wt.sh land xclang` pushed the production commit and removed the task worktree. Raw artifacts remain in `/workspaces/kprog-raw/xclang/` and `/workspaces/kprog-raw/xclang2/`.
