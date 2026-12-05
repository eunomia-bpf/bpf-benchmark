# Earlier arm64 copy-tail count representation

Candidate ac770445f014da60c78ac4fdb606ef88033d219a changes P0xbb4..0xc0c to carry one local remaining count through the 4/2/1-byte transfers. It retains the encoded loads and register updates, certified stores, and their order. The count is local to the tail and ends before the P0xbe0 -> P0x95c continuation. Source-shape, predecessor and equivalent-exit checks guard activation. The restored four-commit stack is included in candidate-commits.txt.

The change follows design.md's faithful ISA interpreter and ordinary abstract-interpretation analysis. The standard checker and native source remain as recorded. The first generation attempt recorded two generation errors for a missing covered-tail label across the numeric-loop fallback boundary. Commit ac770445f0 removes covered entries explicitly across that boundary. Those attempts are retained in gen/*/attempt-1/.

The emitted block passes 61,455 differential cases comparing complete memory, architectural registers, tags, flags, and ordered load/store traces across all N=0..4096, three valid remaining counts, and five overlapping/disjoint source positions. A separate 32,768-case trace enumeration covers the low-byte combinations and high register bits. The harness models the original operation semantics; these checks are not stock-checker verdicts. Full-state diagnostic evidence remains in the arange72 receipt.

| Application cohort | Before accepted / total | Current accepted / total |
| --- | --- | --- |
| Tetragon | 0 / 15 | 0 / 15 |
| Tracee | 0 / 6 | 0 / 6 |

No candidate acceptance, ordinary load, or production landing is recorded at this receipt. Generation of only post-3JT6pR and post-7d0EC6 is running at ac770445f0. Production changes are candidate commits, rather than master changes. The verification scripts come from the task checkout; their latest source change is c65d03ba6587a59916d4e33853e8757c12664b10. No timing run was started.

Raw evidence and jobs: /workspaces/kprog-raw/arange73/. Generation/comparison pipeline PID 248338, completion/submission/cleanup PID 252122. Expected generation completion near 2026-12-05T21:26Z, based on the previous approximately 380-second generations; current job completion is recorded by pipeline.done. The completion job writes after-generation.json, prepares only eligible first loads using bsame.py, vindex lookup and claim, and writes Spark relay requests arange73-1 and arange73-2. Claim reserved permits one load; retained or busy skips it. Guest loads use 16 GiB outside the generation limit. That job saves and drops the task worktree after packaging, recording its saved directory in worktree-drop.log. Spark process IDs then appear in the relay response and per-host worker/guest pid files. Generation errors and frame limits are retained without loading.

Exact next step: read after-generation.json and submission.log. For each resulting arange73-00N-result.tar.gz, run collect.py once, summarize its checker log using vlog.py, and retain the indexed verdict with ac770445f0. If the representatives gain, restore the six commits in candidate-commits.txt into a fresh coordinator-managed worktree, land with wt.sh land, then generate the nineteen remaining cohort requests. Otherwise record the first refusal instruction and processed count for each changed B and use its source mapping for the next lowering step. No candidate B has yet been compared or loaded at the time this receipt was written.

The current blocker is completion of the running generation job. The acceptance cause previously measured is the P0xbb4/P0xbb8/P0xbbc branch-state growth in arange72; candidate outcomes remain to be measured.
